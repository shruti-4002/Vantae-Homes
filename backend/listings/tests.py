"""Tests for the Vantae Homes listings app."""

from unittest.mock import patch

from django.test import TestCase
from rest_framework.test import APIClient


class BasicTests(TestCase):
    """Basic sanity tests."""

    def test_true(self):
        self.assertTrue(True)


class MockedAIMixin:
    """Mixin that patches the Gemini AI service helpers."""

    def setUp(self):
        super().setUp()
        patchers = [
            patch("listings.ai_service._structured_call", return_value=None),
            patch("listings.ai_service._get_client", return_value=None),
            patch("listings.ai_service.embed_text", return_value=None),
        ]
        for p in patchers:
            p.start()
            self.addCleanup(p.stop)


class AITestCase(MockedAIMixin, TestCase):
    """Tests for /api/ai/search/ and /api/ai/compare/ with mocked Gemini."""

    def test_ai_search_missing_query(self):
        client = APIClient()
        response = client.post("/api/ai/search/", {}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("query required", response.data)

    def test_ai_compare_invalid_property_ids(self):
        client = APIClient()
        response = client.post("/api/ai/compare/", {"property_ids": [1]}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("property_ids must contain 2-3 items", response.data)


class DocQATest(MockedAIMixin, TestCase):
    """Tests for /api/properties/<slug>/doc-qa/ with mocked Gemini."""

    def test_doc_qa_not_found(self):
        client = APIClient()
        response = client.post(
            "/api/properties/fake-slug/doc-qa/",
            {"question": "What is the price?"},
            format="json",
        )
        # Property does not exist, so 404.
        self.assertEqual(response.status_code, 404)
