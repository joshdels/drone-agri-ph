"""Ownership/authorization helpers (repeatable across apps).

Every resource ultimately belongs to a Farm owned by a User. These helpers
centralize the owner filter so views stay small and consistent.
"""
from django.shortcuts import get_object_or_404


def owned_farms(user):
    from apps.farms.models import Farm

    return Farm.objects.filter(owner=user)


def get_farm(user, pk):
    return get_object_or_404(owned_farms(user), pk=pk)


def get_operation(user, pk):
    from apps.operations.models import Operation

    return get_object_or_404(
        Operation.objects.filter(farm__owner=user), pk=pk
    )


def get_flight(user, pk):
    from apps.flights.models import Flight

    return get_object_or_404(
        Flight.objects.filter(operation__farm__owner=user), pk=pk
    )


def get_job(user, pk):
    from apps.processing.models import ProcessingJob

    return get_object_or_404(
        ProcessingJob.objects.filter(operation__farm__owner=user), pk=pk
    )


def get_product(user, pk):
    from apps.products.models import Product

    return get_object_or_404(
        Product.objects.filter(
            processing_job__operation__farm__owner=user
        ),
        pk=pk,
    )


def get_analysis(user, pk):
    from apps.analysis.models import Analysis

    return get_object_or_404(
        Analysis.objects.filter(
            product__processing_job__operation__farm__owner=user
        ),
        pk=pk,
    )
