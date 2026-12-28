"""Management command to seed sample property data and related records."""

import os

from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth import get_user_model
from listings.models import Property, Unit, PropertyDocument, DocumentChunk, VisitBooking
from listings.utils import chunk_text


User = get_user_model()


class Command(BaseCommand):
    help = "Seeds the database with sample property listings and related records."

    @transaction.atomic
    def handle(self, *args, **options):
        # --- Create demo agent user ---
        demo_email = os.getenv("DEMO_AGENT_EMAIL", "demo@vantaehomes.in")
        demo_password = os.getenv("DEMO_AGENT_PASSWORD")
        demo_user, created = User.objects.get_or_create(
            username="demo_agent",
            defaults={
                "email": demo_email,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            self.stdout.write(f"Created demo user: {demo_user.username}")
        if demo_password:
            demo_user.set_password(demo_password)
            demo_user.save()
        else:
            self.stdout.write(
                "DEMO_AGENT_PASSWORD not set; printing DEMO ONLY\n"
                f"DEMO_AGENT_PASSWORD=fallback_demo_password_must_change"
            )

        # --- 8 Properties with distinct coordinates and 5 image URLs each ---
        properties_data = [
            {
                "title": "Luxury Villa in Bangalore",
                "slug": "luxury-villa-bangalore",
                "city": "Bangalore",
                "locality": "Whitefield",
                "address": "Whitefield Main Road, Bangalore",
                "latitude": 12.9716,
                "longitude": 77.5946,
                "listing_type": "sale",
                "property_type": "villa",
                "description": "A luxurious villa with modern amenities and a private garden.",
                "amenities": [
                    {"label": "Garden", "icon": "Leaf"},
                    {"label": "Pool", "icon": "Pool"},
                    {"label": "Gym", "icon": "Dumbbell"},
                ],
                "images": [
                    "https://example.com/villa1.jpg",
                    "https://example.com/villa2.jpg",
                    "https://example.com/villa3.jpg",
                    "https://example.com/villa4.jpg",
                    "https://example.com/villa5.jpg",
                ],
                "demo_rera_id": "KA/RERA/12345",
                "is_verified": True,
                "is_ready_to_move": True,
                "search_text": "luxury villa Bangalore whitefield modern amenities garden pool gym",
            },
            {
                "title": "2BHK Apartment in Hyderabad",
                "slug": "2bhk-apartment-hyderabad",
                "city": "Hyderabad",
                "locality": "Madhapur",
                "address": "Madhapur, Hyderabad",
                "latitude": 17.4396,
                "longitude": 78.4478,
                "listing_type": "rent",
                "property_type": "apartment",
                "description": "Spacious 2BHK apartment in a gated community.",
                "amenities": [
                    {"label": "Security", "icon": "Shield"},
                    {"label": "Parking", "icon": "Car"},
                    {"label": "Clubhouse", "icon": "Users"},
                ],
                "images": [
                    "https://example.com/apartment1.jpg",
                    "https://example.com/apartment2.jpg",
                    "https://example.com/apartment3.jpg",
                    "https://example.com/apartment4.jpg",
                    "https://example.com/apartment5.jpg",
                ],
                "demo_rera_id": "AP/RERA/67890",
                "is_verified": False,
                "is_ready_to_move": True,
                "search_text": "2BHK apartment Hyderabad Madhapur gated community",
            },
            {
                "title": "Studio in Chennai",
                "slug": "studio-chennai",
                "city": "Chennai",
                "locality": "Adyar",
                "address": "Adyar, Chennai",
                "latitude": 13.0062,
                "longitude": 80.2536,
                "listing_type": "both",
                "property_type": "studio",
                "description": "Compact studio near the beach with sea view.",
                "amenities": [
                    {"label": "Beach Access", "icon": "Sun"},
                    {"label": "WiFi", "icon": "Wifi"},
                ],
                "images": [
                    "https://example.com/studio1.jpg",
                    "https://example.com/studio2.jpg",
                    "https://example.com/studio3.jpg",
                    "https://example.com/studio4.jpg",
                    "https://example.com/studio5.jpg",
                ],
                "demo_rera_id": "TN/RERA/11223",
                "is_verified": True,
                "is_ready_to_move": False,
                "search_text": "studio Chennai Adyar beach view sea",
            },
            {
                "title": "Penthouse in Mumbai",
                "slug": "penthouse-mumbai",
                "city": "Mumbai",
                "locality": "Bandra",
                "address": "Bandra West, Mumbai",
                "latitude": 19.076,
                "longitude": 72.8777,
                "listing_type": "sale",
                "property_type": "apartment",
                "description": "High-end penthouse with city view and balcony.",
                "amenities": [
                    {"label": "Balcony", "icon": "Sun"},
                    {"label": "Concierge", "icon": "User"},
                    {"label": "Sauna", "icon": "Sparkles"},
                ],
                "images": [
                    "https://example.com/penthouse1.jpg",
                    "https://example.com/penthouse2.jpg",
                    "https://example.com/penthouse3.jpg",
                    "https://example.com/penthouse4.jpg",
                    "https://example.com/penthouse5.jpg",
                ],
                "demo_rera_id": "MH/RERA/33445",
                "is_verified": True,
                "is_ready_to_move": True,
                "search_text": "penthouse Mumbai Bandra city view balcony",
            },
            {
                "title": "Townhouse in Pune",
                "slug": "townhouse-pune",
                "city": "Pune",
                "locality": "Hinjewadi",
                "address": "Hinjewadi, Pune",
                "latitude": 18.5796,
                "longitude": 73.8141,
                "listing_type": "rent",
                "property_type": "villa",
                "description": "Spacious townhouse in an IT hub location.",
                "amenities": [
                    {"label": "Parking", "icon": "Car"},
                    {"label": "Gym", "icon": "Dumbbell"},
                    {"label": "Rooftop", "icon": "Window"},
                ],
                "images": [
                    "https://example.com/townhouse1.jpg",
                    "https://example.com/townhouse2.jpg",
                    "https://example.com/townhouse3.jpg",
                    "https://example.com/townhouse4.jpg",
                    "https://example.com/townhouse5.jpg",
                ],
                "demo_rera_id": "PN/RERA/55667",
                "is_verified": False,
                "is_ready_to_move": False,
                "search_text": "townhouse Pune Hinjewadi IT hub parking gym rooftop",
            },
            {
                "title": "Floor Apartment in Kolkata",
                "slug": "floor-apartment-kolkata",
                "city": "Kolkata",
                "locality": "Salt Lake",
                "address": "Salt Lake, Kolkata",
                "latitude": 22.5626,
                "longitude": 88.3639,
                "listing_type": "both",
                "property_type": "apartment",
                "description": "Comfortable floor apartment with river view.",
                "amenities": [
                    {"label": "River View", "icon": "Sun"},
                    {"label": "Security", "icon": "Shield"},
                ],
                "images": [
                    "https://example.com/flat1.jpg",
                    "https://example.com/flat2.jpg",
                    "https://example.com/flat3.jpg",
                    "https://example.com/flat4.jpg",
                    "https://example.com/flat5.jpg",
                ],
                "demo_rera_id": "WB/RERA/77889",
                "is_verified": True,
                "is_ready_to_move": True,
                "search_text": "floor apartment Kolkata Salt Lake river view",
            },
            {
                "title": "Villa in Goa",
                "slug": "villa-goa",
                "city": "Goa",
                "locality": "Calangute",
                "address": "Calangute Beach, Goa",
                "latitude": 15.5728,
                "longitude": 73.9256,
                "listing_type": "sale",
                "property_type": "villa",
                "description": "Beachfront villa with direct access to the sea.",
                "amenities": [
                    {"label": "Beach Access", "icon": "Sun"},
                    {"label": "Pool", "icon": "Pool"},
                    {"label": "Barbecue", "icon": "Fire"},
                ],
                "images": [
                    "https://example.com/goa1.jpg",
                    "https://example.com/goa2.jpg",
                    "https://example.com/goa3.jpg",
                    "https://example.com/goa4.jpg",
                    "https://example.com/goa5.jpg",
                ],
                "demo_rera_id": "GA/RERA/99001",
                "is_verified": True,
                "is_ready_to_move": False,
                "search_text": "villa Goa Calangute beachfront sea",
            },
        ]

        created_properties = []
        for data in properties_data:
            prop, created = Property.objects.get_or_create(
                slug=data["slug"],
                defaults=data,
            )
            if created:
                self.stdout.write(f"Created property: {prop.title}")
            else:
                self.stdout.write(f"Property already exists: {prop.title}")
            created_properties.append(prop)

            # --- Create 2 Units per property ---
            for i in range(2):
                Unit.objects.get_or_create(
                    property=prop,
                    defaults={
                        "name": f"{prop.title} Unit {i+1}",
                        "bhk": "2BHK" if i == 0 else "3BHK",
                        "max_occupancy": 4 + i * 2,
                        "carpet_area_sqft": 1200 + i * 200,
                        "floor_label": f"Floor {i+1}",
                        "facing": ["East", "West"][i],
                        "price_inr": 5_000_000 + i * 1_000_000,
                        "price_unit": "total" if i == 0 else "monthly",
                        "maintenance_inr": 2000 + i * 500,
                        "has_kitchen": True,
                        "has_ac": i % 2 == 0,
                        "has_wifi": True,
                        "is_available": True,
                        "image_url": data["images"][0],
                    },
                )

            # --- Create PropertyDocument with extracted text and chunks ---
            doc_title = f"Brochure for {prop.title}"
            doc, _ = PropertyDocument.objects.get_or_create(
                property=prop,
                title=doc_title,
                defaults={
                    "file": None,  # no actual file; we'll set extracted_text manually
                    "extracted_text": "",
                },
            )
            # Write some sample extracted text and create chunks
            sample_text = (
                f"This is the property description for {prop.title}. "
                f"It is located in {prop.city}, {prop.locality}. "
                f"The property features modern amenities and is ready for occupancy. "
                f"Interested buyers can contact the agent for more details."
            )
            # If extracted_text is empty, populate with sample text
            if not doc.extracted_text:
                doc.extracted_text = sample_text
                doc.save(update_fields=["extracted_text"])

            # Create chunks using utility function
            chunks = chunk_text(doc.extracted_text, chunk_size=200, overlap=30)
            for idx, chunk_content in enumerate(chunks):
                DocumentChunk.objects.get_or_create(
                    document=doc,
                    property=prop,
                    chunk_index=idx,
                    defaults={"content": chunk_content},
                )

            # --- Create VisitBookings (total 6 across properties) ---
            # Distribute 6 visits: first property gets 2, second gets 2, third gets 2
            visit_count = 0
            visit_index = 0
            # We'll create visits after loop, but here we just note.

        # --- Create 10 Lead rows (mix of hot/warm/cold) ---
        lead_names = [
            "Alice Reynolds", "Bob Patel", "Carla Mendes", "David Kim", "Eve Singh",
            "Frank O'Connor", "Grace Liu", "Hank Sharma", "Irene Yang", "Jack Nguyen",
        ]
        lead_statuses = ["hot"] * 3 + ["warm"] * 4 + ["cold"] * 3
        cities = ["Bangalore", "Hyderabad", "Pune", "Mumbai", "Delhi"]
        for i, (name, status) in enumerate(zip(lead_names, lead_statuses)):
            Lead.objects.get_or_create(
                email=f"{name.lower().replace(' ', '.')}@example.com",
                defaults={
                    "name": name,
                    "phone": f"+91-98{12345678 + i:08d}",
                    "preferred_city": cities[i % 5],
                    "budget_max_inr": 5_000_000 + i * 1_000_000,
                    "preferred_bhk": ["1BHK", "2BHK", "3BHK"][i % 3],
                    "intent": ["sale", "rent", "both"][i % 3],
                    "timeline": ["immediate", "1-3 months", "3-6 months"][i % 3],
                    "source": ["website", "referral", "social"][i % 3],
                    "status": status,
                },
            )

        # --- Create 6 VisitBookings (leads) ---
        # Assign visits to properties cyclically
        visit_properties = [created_properties[0], created_properties[1], created_properties[2]] * 2  # 6 visits
        for idx, prop in enumerate(visit_properties):
            unit_obj = prop.units.first()  # get first unit created
            VisitBooking.objects.get_or_create(
                property=prop,
                unit=unit_obj,
                defaults={"created_by": demo_user},
            )
            visit_idx = idx + 1
            self.stdout.write(f"Created visit {visit_idx} for {prop.title}")

        self.stdout.write(self.style.SUCCESS("Successfully seeded sample properties and related records."))