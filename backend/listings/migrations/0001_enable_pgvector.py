"""Migration to enable pgvector extension."""

from django.db import migrations


class Migration(migrations.Migration):
    """Enable the pgvector extension for PostgreSQL."""

    dependencies = []

    operations = [
        migrations.RunSQL("CREATE EXTENSION IF NOT EXISTS vector;"),
    ]