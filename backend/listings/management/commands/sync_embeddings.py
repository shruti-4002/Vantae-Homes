"""Management command: sync missing Gemini embeddings for Properties and DocumentChunks.

Usage:
    python manage.py sync_embeddings
    python manage.py sync_embeddings --force
"""
from django.core.management.base import BaseCommand
from listings.ai_service import sync_missing_embeddings


class Command(BaseCommand):
    help = "Sync missing Gemini embeddings for Property.search_text and DocumentChunk.content"

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            default=False,
            help="Re‑embed already‑embedded rows",
        )

    def handle(self, *args, **options):
        force = options["force"]
        result = sync_missing_embeddings(force=force)
        self.stdout.write(
            self.style.SUCCESS(
                f"Embedding sync complete: "
                f"{result['property_embeddings']} properties, "
                f"{result['chunk_embeddings']} chunks"
            )
        )