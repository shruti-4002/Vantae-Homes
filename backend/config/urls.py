"""Vantae Homes URL Configuration.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/stable/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL pattern: path("", views.home, name="home")
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL pattern: path("", Home.as_view(), name="home")
Including another URLconf
    1. Import function:  from django.urls import include, path
    2. Add a URL pattern: path("api/", include("listings.urls"))
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Admin site
    path("admin/", admin.site.urls),
    # API routes
    path("api/", include("listings.urls")),
]