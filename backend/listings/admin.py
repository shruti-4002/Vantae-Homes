"""Admin configuration for the Vantae Homes listings app."""

from django.contrib import admin

from .models import Property, Unit, PropertyDocument, DocumentChunk, VisitBooking, Lead, ChatMessage

# Branding the admin site directly (Django reads these attributes)
admin.site.site_header = "Vantae Homes Admin"
admin.site.site_title = "Vantae Homes"


# ---------------------------------------------------------------------------
# Inlines
# ---------------------------------------------------------------------------


class UnitInline(admin.TabularInline):
    """Inline for Unit model within Property admin."""

    model = Unit
    extra = 1
    fields = (
        "name",
        "bhk",
        "max_occupancy",
        "carpet_area_sqft",
        "floor_label",
        "facing",
        "price_inr",
        "price_unit",
        "maintenance_inr",
        "has_kitchen",
        "has_ac",
        "has_wifi",
        "is_available",
        "image_url",
    )


class PropertyDocumentInline(admin.TabularInline):
    """Inline for PropertyDocument model within Property admin."""

    model = PropertyDocument
    extra = 1
    fields = ("title", "file", "extracted_text")
    readonly_fields = ("extracted_text",)


# ---------------------------------------------------------------------------
# Bulk actions for VisitBooking
# ---------------------------------------------------------------------------


def confirm_visits(modeladmin, request, queryset):
    """Mark selected visits as confirmed."""
    queryset.update(status="confirmed")


def cancel_visits(modeladmin, request, queryset):
    """Cancel selected visits."""
    queryset.update(status="cancelled")


confirm_visits.short_description = "Mark selected visits as confirmed"
cancel_visits.short_description = "Cancel selected visits"


# ---------------------------------------------------------------------------
# Admin classes
# ---------------------------------------------------------------------------


@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    """Admin for Property model."""

    list_display = (
        "title",
        "city",
        "listing_type",
        "property_type",
        "is_verified",
        "is_ready_to_move",
        "created_at",
    )
    list_filter = ("listing_type", "property_type", "is_verified", "is_ready_to_move")
    search_fields = ("title", "city", "locality", "search_text")
    inlines = [UnitInline, PropertyDocumentInline]
    readonly_fields = ("created_at",)


@admin.register(Unit)
class UnitAdmin(admin.ModelAdmin):
    """Admin for Unit model."""

    list_display = (
        "property_fk",
        "name",
        "bhk",
        "max_occupancy",
        "carpet_area_sqft",
        "price_inr",
        "price_unit",
        "is_available",
    )
    list_filter = ("bhk", "price_unit", "is_available")
    search_fields = ("name", "property_fk__title")


@admin.register(PropertyDocument)
class PropertyDocumentAdmin(admin.ModelAdmin):
    """Admin for PropertyDocument model."""

    list_display = ("title", "property_fk", "created_at")
    list_filter = ("created_at",)
    search_fields = ("title", "property_fk__title")
    readonly_fields = ("extracted_text", "created_at")


@admin.register(DocumentChunk)
class DocumentChunkAdmin(admin.ModelAdmin):
    """Admin for DocumentChunk model."""

    list_display = ("chunk_index", "property", "document")
    list_filter = ("chunk_index",)
    search_fields = ("content",)


@admin.register(VisitBooking)
class VisitBookingAdmin(admin.ModelAdmin):
    """Admin for VisitBooking model."""

    list_display = ("property", "unit", "date", "time_slot", "status", "created_at")
    list_filter = ("status", "date", "time_slot")
    search_fields = ("property__title",)
    actions = [confirm_visits, cancel_visits]

    # Ensure unit can be None; handle duplicate bookings
    def get_queryset(self, request):
        return super().get_queryset(request).select_related("property", "unit")


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    """Admin for Lead model."""

    list_display = ("name", "email", "preferred_city", "budget_max_inr", "intent", "status", "created_at")
    list_filter = ("status", "intent", "source", "created_at")
    search_fields = ("name", "email", "preferred_city")
    list_editable = ("status",)


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    """Admin for ChatMessage model."""

    list_display = ("session_id", "role", "created_at")
    list_filter = ("role", "created_at")
    search_fields = ("content",)