"""Serializers for the Vantae Homes listings app."""

from rest_framework import serializers
from .models import Property, Unit, PropertyDocument, DocumentChunk, VisitBooking, Lead, ChatMessage


class PropertySerializer(serializers.ModelSerializer):
    """Serializer for Property model."""

    class Meta:
        model = Property
        fields = [
            "id",
            "title",
            "slug",
            "city",
            "locality",
            "address",
            "latitude",
            "longitude",
            "listing_type",
            "property_type",
            "description",
            "amenities",
            "images",
            "demo_rera_id",
            "is_verified",
            "is_ready_to_move",
            "search_text",
            "embedding",
            "created_at",
        ]
        read_only_fields = ["created_at"]


class UnitSerializer(serializers.ModelSerializer):
    """Serializer for Unit model."""

    class Meta:
        model = Unit
        fields = [
            "id",
            "property",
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
        ]


class PropertyDocumentSerializer(serializers.ModelSerializer):
    """Serializer for PropertyDocument model."""

    class Meta:
        model = PropertyDocument
        fields = [
            "id",
            "property",
            "title",
            "file",
            "extracted_text",
            "created_at",
        ]
        read_only_fields = ["created_at", "extracted_text"]


class DocumentChunkSerializer(serializers.ModelSerializer):
    """Serializer for DocumentChunk model."""

    class Meta:
        model = DocumentChunk
        fields = [
            "id",
            "document",
            "property",
            "chunk_index",
            "content",
            "embedding",
        ]


class VisitBookingSerializer(serializers.ModelSerializer):
    """Serializer for VisitBooking model."""

    class Meta:
        model = VisitBooking
        fields = [
            "id",
            "property",
            "unit",
            "created_at",
        ]
        read_only_fields = ["created_at"]


class LeadSerializer(serializers.ModelSerializer):
    """Serializer for Lead model."""

    class Meta:
        model = Lead
        fields = [
            "id",
            "name",
            "email",
            "preferred_city",
            "budget_max_inr",
            "preferred_bhk",
            "intent",
            "timeline",
            "source",
            "score",
            "score_reason",
            "status",
            "created_at",
        ]


class ChatMessageSerializer(serializers.ModelSerializer):
    """Serializer for ChatMessage model."""

    class Meta:
        model = ChatMessage
        fields = [
            "id",
            "session_id",
            "role",
            "content",
            "metadata",
            "created_at",
        ]