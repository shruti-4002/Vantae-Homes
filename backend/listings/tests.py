"""Tests for the Vantae Homes listings app."""

from django.test import TestCase
from django.urls import reverse


class BasicTests(TestCase):
    """Basic sanity tests."""

    def test_true(self):
        self.assertTrue(True)