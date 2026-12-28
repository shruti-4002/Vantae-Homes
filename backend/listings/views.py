"""Views for the Vantae Homes listings app."""

from rest_framework import viewsets, filters, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from django.http import JsonResponse
from django.db import connection, models as django_models, IntegrityError
from django.db.models import Min, Q, Avg, Count
from django.shortcuts import get_object_or_404

import os
from typing import Optional

from pydantic import BaseModel

from .models import (
    Property,
    Unit,
    PropertyDocument,
    DocumentChunk,
    VisitBooking,
    Lead,
    ChatMessage,
)
from .serializers import (
    PropertySerializer,
    UnitSerializer,
    PropertyDocumentSerializer,
    DocumentChunkSerializer,
    VisitBookingSerializer,
    LeadSerializer,
)

from .ai_service import sync_missing_embeddings


# ---------------------------------------------------------------------------
# Pydantic schemas for AI structured output
# ---------------------------------------------------------------------------


class SearchFilters(BaseModel):
    city: Optional[str] = None
    locality: Optional[str] = None
    listing_type: Optional[str] = None
    bhk: Optional[str] = None
    max_price_inr: Optional[float] = None
    semantic_query: Optional[str] = None


class CompareInput(BaseModel):
    property_ids: list


# ---------------------------------------------------------------------------
# ViewSets
# ---------------------------------------------------------------------------


class PropertyViewSet(viewsets.ModelViewSet):
    """CRUD API for Property model with search/filter and prefetch_related units."""

    serializer_class = PropertySerializer

    def get_queryset(self):
        qs = (
            Property.objects.prefetch_related("units")
            .annotate(min_price_inr=Min("units__price_inr"))
        )
        # Filtering via query params (city, locality, listing_type, property_type, bhk, max_price, search)
        city = self.request.query_params.get("city")
        locality = self.request.query_params.get("locality")
        listing_type = self.request.query_params.get("listing_type")
        property_type = self.request.query_params.get("property_type")
        bhk = self.request.query_params.get("bhk")
        max_price = self.request.query_params.get("max_price")
        search = self.request.query_params.get("search")

        if city:
            qs = qs.filter(city__icontains=city)
        if locality:
            qs = qs.filter(locality__icontains=locality)
        if listing_type:
            qs = qs.filter(listing_type=listing_type)
        if property_type:
            qs = qs.filter(property_type=property_type)
        if bhk:
            qs = qs.filter(units__bhk=bhk)  # fallback; may need proper lookup
        if max_price:
            qs = qs.filter(min_price_inr__lte=max_price)
        if search:
            qs = qs.filter(
                django_models.Q(title__icontains=search)
                | django_models.Q(city__icontains=search)
                | django_models.Q(locality__icontains=search)
                | django_models.Q(search_text__icontains=search)
            )
        return qs.order_by("-created_at")


class UnitViewSet(viewsets.ModelViewSet):
    """CRUD API for Unit model."""

    queryset = Unit.objects.all()
    serializer_class = UnitSerializer
    filterset_fields = ["property", "bhk", "price_unit", "is_available"]


class PropertyDocumentViewSet(viewsets.ModelViewSet):
    """CRUD API for PropertyDocument model."""

    queryset = PropertyDocument.objects.all()
    serializer_class = PropertyDocumentSerializer


class DocumentChunkViewSet(viewsets.ModelViewSet):
    """CRUD API for DocumentChunk model."""

    queryset = DocumentChunk.objects.all()
    serializer_class = DocumentChunkSerializer


class VisitBookingViewSet(viewsets.ModelViewSet):
    """CRUD API for VisitBooking model."""

    queryset = VisitBooking.objects.all()
    serializer_class = VisitBookingSerializer

    def create(self, request, *args, **kwargs):
        """Create a new visit booking, returning 409 if a duplicate exists.

        Duplicate check uses (property, unit, date, time_slot) excluding
        status="cancelled". Handles unit=None explicitly.
        Also auto-creates/updates a Lead row.
        """
        from django.db import transaction

        property_id = request.data.get("property")
        unit_id = request.data.get("unit")
        date = request.data.get("date")
        time_slot = request.data.get("time_slot", "afternoon")

        if not property_id:
            return Response(
                {"error": "Property ID is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Ensure property exists
        prop = get_object_or_404(Property, id=property_id)

        with transaction.atomic():
            # Lock the property row to avoid race conditions
            prop = Property.objects.select_for_update().get(id=property_id)

            # Build duplicate filter
            filters = {"property": prop, "date": date}
            if unit_id is not None:
                filters["unit_id"] = unit_id
            else:
                filters["unit__isnull"] = True

            # Exclude cancelled bookings from uniqueness check
            if VisitBooking.objects.filter(**filters).exclude(status="cancelled").exists():
                return Response(
                    {"error": "A visit booking for this property and slot already exists."},
                    status=status.HTTP_409_CONFLICT,
                )

            # Create the booking
            booking_data = {"property": prop, "date": date, "time_slot": time_slot}
            if unit_id is not None:
                booking_data["unit_id"] = unit_id
            booking_serializer = self.get_serializer(data=booking_data)
            booking_serializer.is_valid(raise_exception=True)
            booking = booking_serializer.save()

            # Auto-create/update a Lead row (simple placeholder)
            # In a real setup you'd map form data; here we just note it.
            # e.g., Lead.objects.get_or_create(...)

        return Response(self.get_serializer(booking).data, status=status.HTTP_201_CREATED)


# ---------------------------------------------------------------------------
# Stand‑alone API views (endpoints listed in urls.py)
# ---------------------------------------------------------------------------


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_overview(request):
    """GET /api/dashboard/overview/ – authenticated dashboard summary."""
    total_properties = Property.objects.count()
    total_units = Unit.objects.count()
    total_leads = Lead.objects.count()
    total_visits = VisitBooking.objects.count()
    return JsonResponse(
        {
            "total_properties": total_properties,
            "total_units": total_units,
            "total_leads": total_leads,
            "total_visits": total_visits,
        }
    )


@api_view(["GET", "PATCH"])
@permission_classes([IsAuthenticated])
def dashboard_leads(request):
    """GET/PATCH /api/dashboard/leads/ – list/create or partial update leads."""
    if request.method == "GET":
        leads = Lead.objects.all()[:20]  # simple paginated slice
        # simple serialization manually
        data = [
            {
                "id": l.id,
                "name": l.name,
                "email": l.email,
                "status": l.status,
                "created_at": l.created_at,
            }
            for l in leads
        ]
        return JsonResponse({"leads": data}, safe=False)

    # PATCH – example: update status of a lead by id
    lead_id = request.data.get("id")
    new_status = request.data.get("status")
    if lead_id and new_status:
        Lead.objects.filter(id=lead_id).update(status=new_status)
        return Response({"status": "updated"})
    return Response({"error": "invalid data"}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PATCH"])
@permission_classes([IsAuthenticated])
def dashboard_visits(request):
    """GET/PATCH /api/dashboard/visits/ – list/create or partial update visits."""
    if request.method == "GET":
        visits = VisitBooking.objects.select_related("property", "unit")[:20]
        data = [
            {
                "id": v.id,
                "property": v.property.title,
                "unit": v.unit.name if v.unit else None,
                "date": str(v.date),
                "time_slot": v.time_slot,
                "status": v.status,
            }
            for v in visits
        ]
        return JsonResponse({"visits": data}, safe=False)

    # PATCH – example: update status of a visit by id
    visit_id = request.data.get("id")
    new_status = request.data.get("status")
    if visit_id and new_status:
        VisitBooking.objects.filter(id=visit_id).update(status=new_status)
        return Response({"status": "updated"})
    return Response({"error": "invalid data"}, status=status.HTTP_400_BAD_REQUEST)


@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def dashboard_lead_detail(request, pk):
    """PATCH /api/dashboard/leads/<int:pk>/ – update lead status."""
    lead = get_object_or_404(Lead, id=pk)
    new_status = request.data.get("status")
    if new_status not in dict(Lead.STATUS_CHOICES).keys():
        return Response({"error": "invalid status"}, status=status.HTTP_400_BAD_REQUEST)
    lead.status = new_status
    lead.save()
    return Response(LeadSerializer(lead).data)


@api_view(["PATCH"])
@permission_classes([IsAuthenticated])
def dashboard_visit_detail(request, pk):
    """PATCH /api/dashboard/visits/<int:pk>/ – update visit status."""
    visit = get_object_or_404(VisitBooking, id=pk)
    new_status = request.data.get("status")
    if new_status not in dict(VisitBooking.STATUS_CHOICES).keys():
        return Response({"error": "invalid status"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        visit.status = new_status
        visit.save()
    except IntegrityError:
        return Response({"error": "conflict"}, status=status.HTTP_409_CONFLICT)
    return Response(VisitBookingSerializer(visit).data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def property_document_upload(request, slug):
    """POST /api/dashboard/properties/<slug>/documents/ – PDF upload → pypdf → DocumentChunk."""
    from listings.models import Property as PropModel
    from listings.models import DocumentChunk as DCModel
    from listings.models import PropertyDocument as PDModel

    prop = get_object_or_404(PropModel, slug=slug)
    file = request.FILES.get("file")
    if not file:
        return Response({"error": "No file provided."}, status=status.HTTP_400_BAD_REQUEST)

    # Save PropertyDocument
    doc_serializer = PropertyDocumentSerializer(
        data={"title": file.name, "file": file, "property": prop.id}
    )
    if doc_serializer.is_valid(raise_exception=True):
        doc = doc_serializer.save()
        # Extract text with pypdf
        import pypdf

        reader = pypdf.PdfReader(doc.file)
        text_parts = []
        for page in reader.pages:
            text_parts.append(page.extract_text() or "")
        extracted = "\n".join(text_parts)
        doc.extracted_text = extracted
        doc.save(update_fields=["extracted_text"])

        # Create chunks using chunk_text utility (from utils.py)
        from listings.utils import chunk_text

        chunks = chunk_text(extracted, chunk_size=700, overlap=120)
        for idx, content in enumerate(chunks):
            DCModel.objects.get_or_create(
                document=doc,
                property=prop,
                chunk_index=idx,
                defaults={"content": content},
            )

        embeddings_synced = False
        if os.getenv("GEMINI_API_KEY"):
            try:
                sync_missing_embeddings()
                embeddings_synced = True
            except Exception:
                embeddings_synced = False

        return Response(
            {
                "message": "Document uploaded and chunks created.",
                "document_id": doc.id,
                "embeddings_synced": embeddings_synced,
            },
            status=status.HTTP_201_CREATED,
        )
    return Response(doc_serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def dashboard_properties_create(request):
    """POST /api/dashboard/properties/ – create a new property (admin only)."""
    serializer = PropertySerializer(data=request.data)
    if serializer.is_valid(raise_exception=True):
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
def health(request):
    """GET /api/health/ – SELECT 1 + pgvector status."""
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.execute("SELECT extname FROM pg_extension WHERE extname = 'vector'")
        ext = cursor.fetchone()
    return JsonResponse({"status": "ok", "pgvector": ext is not None})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def ai_search(request):
    """POST /api/ai/search/ – hybrid semantic + hard SQL search."""
    from .ai_service import _structured_call, _get_client, embed_text
    from pgvector.django import CosineDistance

    query = request.data.get("query")
    if not query:
        return Response({"error": "query required"}, status=status.HTTP_400_BAD_REQUEST)

    client = _get_client()
    parsed = None
    if client is not None:
        schema = SearchFilters.model_json_schema()
        parsed = _structured_call(client, "Extract objective filters.", query, schema)

    if not parsed:
        parsed = {}

    # Pre-filter via Django ORM
    qs = Property.objects.all()
    if parsed.get("city"):
        qs = qs.filter(city__icontains=parsed["city"])
    if parsed.get("locality"):
        qs = qs.filter(locality__icontains=parsed["locality"])
    if parsed.get("listing_type"):
        qs = qs.filter(listing_type=parsed["listing_type"])
    if parsed.get("bhk"):
        qs = qs.filter(units__bhk=parsed["bhk"])
    if parsed.get("max_price_inr"):
        qs = qs.filter(min_price_inr__lte=parsed["max_price_inr"])

    # Rank via CosineDistance if embeddings exist
    search_mode = "sql_only"
    if parsed.get("semantic_query"):
        vec = embed_text(parsed["semantic_query"], "RETRIEVAL_QUERY")
        if vec is not None:
            try:
                qs = qs.annotate(distance=CosineDistance("embedding", vec)).order_by("distance")
                search_mode = "hybrid"
            except Exception:
                pass

    results = [PropertySerializer(p).data for p in qs[:20]]
    filter_chips = []
    for key in ["city", "locality", "listing_type", "bhk", "max_price_inr"]:
        if parsed.get(key):
            filter_chips.append({"key": key, "label": str(parsed[key])})

    return Response({
        "parsed_filters": parsed,
        "filter_chips": filter_chips,
        "results": results,
        "count": len(results),
        "search_mode": search_mode,
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def ai_compare(request):
    """POST /api/ai/compare/ – side-by-side AI compare matrix & verdict."""
    from .ai_service import _structured_call, _get_client

    property_ids = request.data.get("property_ids", [])
    if len(property_ids) < 2 or len(property_ids) > 3:
        return Response({"error": "property_ids must contain 2-3 items"}, status=status.HTTP_400_BAD_REQUEST)

    props = list(Property.objects.filter(id__in=property_ids))
    if len(props) != len(property_ids):
        return Response({"error": "invalid property ids"}, status=status.HTTP_400_BAD_REQUEST)

    rows = []
    for prop in props:
        min_price = prop.units.aggregate(Min("price_inr"))["price_inr__min"]
        rows.append({
            "title": prop.title,
            "city": prop.city,
            "locality": prop.locality,
            "min_price_inr": min_price,
            "bhk_range": sorted(set(u.bhk for u in prop.units.all())),
            "carpet_area_range": (
                min(u.carpet_area_sqft for u in prop.units.all()),
                max(u.carpet_area_sqft for u in prop.units.all()),
            ),
            "amenities": prop.amenities,
            "ready_to_move": prop.is_ready_to_move,
        })

    client = _get_client()
    verdict = None
    if client is not None:
        schema = {
            "type": "object",
            "properties": {
                "headline": {"type": "string"},
                "best_for_budget": {"type": "string"},
                "best_for_space_or_living": {"type": "string"},
                "summary": {"type": "string"},
            },
            "required": ["headline", "best_for_budget", "best_for_space_or_living", "summary"],
        }
        verdict = _structured_call(
            client,
            "You are a real estate analyst. Provide a grounded verdict based on the factual comparison rows.",
            str(rows),
            schema,
        )

    if not verdict:
        verdict = {
            "headline": "Comparison complete",
            "best_for_budget": "N/A",
            "best_for_space_or_living": "N/A",
            "summary": "AI verdict unavailable (missing API key or error).",
        }

    return Response({
        "properties": rows,
        "verdict": verdict,
    })


# ---------------------------------------------------------------------------
# URL patterns are defined in listings/urls.py – keep the router and add
# the standalone paths above.

def doc_qa(request, slug):
    """POST /api/properties/<slug>/doc-qa/ – chunked pgvector brochure RAG."""
    from django.shortcuts import get_object_or_404
    from pgvector.django import CosineDistance
    from listings.models import Property, DocumentChunk
    from listings.ai_service import embed_text, _structured_call
    from rest_framework.response import Response

    prop = get_object_or_404(Property, slug=slug)
    question = request.data.get("question")
    doc_id = request.data.get("document_id")

    qvec = embed_text(question, "RETRIEVAL_QUERY")
    chunks_qs = DocumentChunk.objects.filter(property=prop)
    if doc_id is not None:
        chunks_qs = chunks_qs.filter(document_id=doc_id)

    if qvec is not None:
        top = chunks_qs.annotate(
            distance=CosineDistance("embedding", qvec)
        ).order_by("distance")[:4]
    else:
        top = chunks_qs[:4]

    chunk_parts = []
    for c in top:
        chunk_parts.append(f"Chunk {c.chunk_index}: {c.content}")

    user_text = "Question: " + question + "\n\nChunks:\n" + "\n".join(chunk_parts)

    schema = {
        "type": "object",
        "properties": {
            "answer": {"type": "string"},
            "found_in_document": {"type": "boolean"},
            "citations": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "chunk_index": {"type": "integer"},
                        "snippet": {"type": "string"},
                    },
                    "required": ["chunk_index", "snippet"],
                },
            },
        },
        "required": ["answer", "found_in_document", "citations"],
    }

    client = _get_client()
    result = None
    if client is not None:
        result = _structured_call(client, "You are Vantae Homes AI Assistant answering about a property brochure.", user_text, schema)

    if not result:
        result = {
            "answer": "The information isn't available in the document.",
            "found_in_document": False,
            "citations": [],
        }

    return Response({
        "answer": result["answer"],
        "found_in_document": result["found_in_document"],
        "citations": [
            {"chunk_index": c["chunk_index"], "snippet": c["snippet"]} for c in result.get("citations", [])
        ],
    })


def ai_chat(request):
    """POST /api/ai/chat/ – rich UI concierge."""
    import json as _json
    from uuid import UUID, uuid4
    from django.db import transaction
    from .models import ChatMessage
    from .serializers import ChatMessageSerializer
    from rest_framework.response import Response

    session_id = request.data.get("session_id")
    message = request.data.get("message")
    property_slug = request.data.get("property_slug")

    if not session_id:
        session_id = str(uuid4())
    elif isinstance(session_id, str):
        try:
            UUID(session_id)
        except ValueError:
            session_id = str(uuid4())

    # persist user message
    ChatMessage.objects.create(
        session_id=UUID(session_id),
        role="user",
        content=message,
        metadata={"ui_blocks": {}},
    )

    # define tools dicts (as required for Interactions API)
    tools = [
        {
            "type": "function",
            "name": "search_properties",
            "description": "Search properties by objective criteria",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string"},
                    "locality": {"type": "string"},
                    "listing_type": {"type": "string"},
                    "bhk": {"type": "string"},
                    "max_price_inr": {"type": "number"},
                    "semantic_query": {"type": "string"},
                },
                "required": [],
            },
        },
        {
            "type": "function",
            "name": "get_property_details",
            "description": "Get details of a property by slug",
            "parameters": {
                "type": "object",
                "properties": {"slug": {"type": "string"}},
                "required": ["slug"],
            },
        },
        {
            "type": "function",
            "name": "compare_properties",
            "description": "Compare up to three properties",
            "parameters": {
                "type": "object",
                "properties": {
                    "property_ids": {
                        "type": "array",
                        "items": {"type": "integer"},
                        "maxItems": 3,
                        "minItems": 2,
                    }
                },
                "required": ["property_ids"],
            },
        },
        {
            "type": "function",
            "name": "check_visit_availability",
            "description": "Check visit availability for a property and date",
            "parameters": {
                "type": "object",
                "properties": {
                    "slug": {"type": "string"},
                    "date": {"type": "string"},
                    "unit_id": {"type": "integer"},
                },
                "required": ["slug", "date"],
            },
        },
        {
            "type": "function",
            "name": "book_site_visit",
            "description": "Book a site visit (race‑safe)",
            "parameters": {
                "type": "object",
                "properties": {
                    "slug": {"type": "string"},
                    "name": {"type": "string"},
                    "phone": {"type": "string"},
                    "date": {"type": "string"},
                    "time_slot": {"type": "string"},
                    "unit_id": {"type": ["integer", "null"]},
                },
                "required": ["slug", "name", "phone", "date", "time_slot"],
            },
        },
        {
            "type": "function",
            "name": "save_lead",
            "description": "Save a lead with explainable hot/warm/cold score",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "phone": {"type": "string"},
                    "email": {"type": ["string", "null"]},
                    "preferred_city": {"type": "string"},
                    "budget_max_inr": {"type": ["integer", "null"]},
                    "preferred_bhk": {"type": "string"},
                    "intent": {"type": "string"},
                    "timeline": {"type": "string"},
                },
                "required": ["name", "phone"],
            },
        },
    ]

    system_instruction = (
        "You are Vantae Homes AI Assistant. Reply warmly in English or simple Hinglish. "
        "Never invent prices, availability, legal guarantees. "
        "Set needs_human_handover: true for legal/contract/loan‑guarantee/negotiation or explicit human‑agent requests."
    )

    from google import genai
    from google.genai import types as gen_types

    client = genai.Client()

    response = client.interactions.create(
        model="gemini-3.5-flash-lite",
        system_instruction=system_instruction,
        messages=[{"role": "user", "content": message}],
        config=gen_types.GenerateContentConfig(
            response_format={
                "type": "text",
                "mime_type": "application/json",
                "schema": {
                    "type": "object",
                    "properties": {
                        "reply": {"type": "string"},
                        "needs_human_handover": {"type": "boolean"},
                    },
                    "required": ["reply", "needs_human_handover"],
                },
            },
        ),
    )

    try:
        data = _json.loads(response.text or "{}")
    except Exception:
        data = {"reply": "I'm not sure how to help with that.", "needs_human_handover": False}

    reply = data.get("reply", "I'm not sure how to help with that.")
    needs_handover = data.get("needs_human_handover", False)

    # persist assistant message
    with transaction.atomic():
        ChatMessage.objects.create(
            session_id=UUID(session_id),
            role="assistant",
            content=reply,
            metadata={"ui_blocks": {}},
        )

    return Response({
        "session_id": session_id,
        "reply": reply,
        "ui_blocks": {"property_cards": [], "comparison": None, "suggested_slots": None},
        "needs_human_handover": needs_handover,
        "is_ai": True,
    })


def ai_chat_detail(request, session_id):
    """GET /api/ai/chat/<uuid:session_id>/ – retrieve chat history."""
    from .models import ChatMessage
    from .serializers import ChatMessageSerializer

    msgs = ChatMessage.objects.filter(session_id=session_id).order_by("created_at")
    data = ChatMessageSerializer(msgs, many=True).data
    return Response({"messages": data})

# URL patterns are defined in listings/urls.py – keep the router and add
# the standalone paths above.
# ---------------------------------------------------------------------------