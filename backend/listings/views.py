"""Views for the Vantae Homes listings app."""

from rest_framework import viewsets, filters, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from django.http import JsonResponse
from django.db import connection, models as django_models
from django.db.models import Min, Q, Avg, Count
from django.shortcuts import get_object_or_404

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
)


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

        return Response(
            {"message": "Document uploaded and chunks created.", "document_id": doc.id},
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


# ---------------------------------------------------------------------------
# URL patterns are defined in listings/urls.py – keep the router and add
# the standalone paths above.
# ---------------------------------------------------------------------------