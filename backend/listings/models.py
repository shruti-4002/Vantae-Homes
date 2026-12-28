"""Models for the Vantae Homes listings app."""

from django.db import models
from pgvector.django import VectorField

from django.core.validators import validate_slug
from django.db.models import Q


def property_upload_path(instance, filename):
    """Generate upload path for property images."""
    return f"properties/{instance.property.id}/"


class Property(models.Model):
    """Model representing a property listing."""

    # Listing type choices
    LISTING_TYPE_CHOICES = [
        ("sale", "For Sale"),
        ("rent", "For Rent"),
        ("both", "Sale or Rent"),
    ]

    # Property type choices
    PROPERTY_TYPE_CHOICES = [
        ("villa", "Villa"),
        ("apartment", "Apartment"),
        ("studio", "Studio"),
    ]

    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, max_length=255, validators=[validate_slug])
    city = models.CharField(max_length=100)
    locality = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    listing_type = models.CharField(max_length=10, choices=LISTING_TYPE_CHOICES, default="sale")
    property_type = models.CharField(max_length=20, choices=PROPERTY_TYPE_CHOICES, default="apartment")
    description = models.TextField()
    # amenities: JSON list of {label, icon} matching lucide-react
    amenities = models.JSONField(default=list)
    # images: JSON list of 5 distinct high-res home/interior URLs
    images = models.JSONField(default=list)
    demo_rera_id = models.CharField(max_length=50, blank=True)
    is_verified = models.BooleanField(default=False)
    is_ready_to_move = models.BooleanField(default=False)
    search_text = models.TextField(blank=True)
    # pgvector embedding dimension 768
    embedding = VectorField(dimensions=768, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Property"
        verbose_name_plural = "Properties"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class Unit(models.Model):
    """Model representing a unit/apartment within a property."""

    # Price unit choices
    PRICE_UNIT_CHOICES = [
        ("total", "Total Price"),
        ("monthly", "Monthly Rent"),
    ]

    property_fk = models.ForeignKey(
        "Property",
        on_delete=models.CASCADE,
        related_name="units",
    )
    name = models.CharField(max_length=100, blank=True)
    bhk = models.CharField(max_length=10, blank=True)  # e.g., "2BHK", "3BHK"
    max_occupancy = models.PositiveIntegerField()
    carpet_area_sqft = models.PositiveIntegerField()
    floor_label = models.CharField(max_length=50, blank=True)
    facing = models.CharField(max_length=50, blank=True)
    price_inr = models.BigIntegerField()
    price_unit = models.CharField(max_length=10, choices=PRICE_UNIT_CHOICES, default="total")
    maintenance_inr = models.BigIntegerField(default=0)
    has_kitchen = models.BooleanField(default=True)
    has_ac = models.BooleanField(default=False)
    has_wifi = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    image_url = models.URLField(blank=True)

    class Meta:
        verbose_name = "Unit"
        verbose_name_plural = "Units"

    def __str__(self):
        return f"{self.property_fk.title} - {self.name or 'Unit'}"


class PropertyDocument(models.Model):
    """Model representing a document associated with a property."""

    property_fk = models.ForeignKey(
        "Property",
        on_delete=models.CASCADE,
        related_name="documents",
    )
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to="documents/", blank=True, null=True)
    extracted_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Property Document"
        verbose_name_plural = "Property Documents"

    def __str__(self):
        return f"{self.title} ({self.property_fk.title})"

    def save(self, *args, **kwargs):
        """Auto-extract text from PDF on save if not already extracted."""
        if self.file and not self.extracted_text:
            import pypdf
            reader = pypdf.PdfReader(self.file)
            text_parts = []
            for page in reader.pages:
                text_parts.append(page.extract_text() or "")
            self.extracted_text = "\n".join(text_parts)
        super().save(*args, **kwargs)


class DocumentChunk(models.Model):
    """Model representing a chunk of text from a property document with embedding."""

    document = models.ForeignKey(
        PropertyDocument,
        on_delete=models.CASCADE,
        related_name="chunks",
    )
    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name="chunks",
    )
    chunk_index = models.PositiveIntegerField()
    content = models.TextField()
    # pgvector embedding dimension 768
    embedding = VectorField(dimensions=768, null=True, blank=True)

    class Meta:
        verbose_name = "Document Chunk"
        verbose_name_plural = "Document Chunks"
        ordering = ["chunk_index"]

    def __str__(self):
        return f"Chunk {self.chunk_index} - {self.property_id}"


class VisitBooking(models.Model):
    """Model representing a booking for a property visit."""

    STATUS_CHOICES = [
        ("confirmed", "Confirmed"),
        ("cancelled", "Cancelled"),
    ]

    SLOT_CHOICES = [
        ("morning", "Morning"),
        ("afternoon", "Afternoon"),
        ("evening", "Evening"),
    ]

    property = models.ForeignKey(
        Property,
        on_delete=models.CASCADE,
        related_name="visit_bookings",
    )
    unit = models.ForeignKey(
        Unit,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="visit_bookings",
    )
    date = models.DateField()
    time_slot = models.CharField(max_length=20, choices=SLOT_CHOICES, default="afternoon")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="confirmed")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Visit Booking"
        verbose_name_plural = "Visit Bookings"
        constraints = [
            models.UniqueConstraint(
                fields=["property", "unit", "date", "time_slot"],
                condition=~Q(status="cancelled"),
                name="unique_active_booking",
            )
        ]

    def __str__(self):
        return f"Visit to {self.property.title} (Unit: {self.unit.name if self.unit else 'N/A'})"


class Lead(models.Model):
    """Model representing a sales lead / inquiry."""

    INTENT_CHOICES = [
        ("sale", "Looking to buy"),
        ("rent", "Looking to rent"),
        ("both", "Open to sale or rent"),
    ]

    SOURCE_CHOICES = [
        ("website", "Website form"),
        ("referral", "Referral"),
        ("social", "Social media"),
        ("walk_in", "Walk-in"),
    ]

    STATUS_CHOICES = [
        ("hot", "Hot"),
        ("warm", "Warm"),
        ("cold", "Cold"),
    ]

    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    preferred_city = models.CharField(max_length=100, blank=True)
    budget_max_inr = models.BigIntegerField(null=True, blank=True)
    preferred_bhk = models.CharField(max_length=10, blank=True)
    intent = models.CharField(max_length=10, choices=INTENT_CHOICES, default="sale")
    timeline = models.CharField(max_length=50, blank=True)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default="website")
    score = models.FloatField(null=True, blank=True)
    score_reason = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="cold")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Lead: {self.name} ({self.email})"


class ChatMessage(models.Model):
    """Model representing a chat message in a support session."""

    ROLE_CHOICES = [
        ("user", "User"),
        ("assistant", "Assistant"),
    ]

    session_id = models.UUIDField(unique=True, db_index=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    content = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Chat {self.session_id} - {self.role}"