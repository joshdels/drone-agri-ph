"""Database relationship and cascade tests."""
import pytest


@pytest.mark.django_db
def test_farm_operation_structure(operation, farm):
    assert operation.farm == farm
    assert farm.operations.count() == 1


@pytest.mark.django_db
def test_flight_covers_farms(flight, farm):
    # A flight is top-level and linked to one or more farms (M2M).
    assert farm in flight.farms.all()
    assert farm.flights.count() == 1


@pytest.mark.django_db
def test_delete_farm_cascades_operations_but_keeps_flight(farm, operation, flight):
    from apps.flights.models import Flight
    from apps.operations.models import Operation

    farm.delete()
    # Operations hang off the farm and cascade away.
    assert Operation.objects.count() == 0
    # A flight can cover several farms, so it survives; it just loses the link.
    assert Flight.objects.count() == 1
    assert flight.farms.count() == 0


@pytest.mark.django_db
def test_product_belongs_to_operation(operation):
    from django.core.files.uploadedfile import SimpleUploadedFile
    from apps.products.models import Product

    product = Product.objects.create(
        operation=operation,
        name="Orthomosaic",
        product_type=Product.Type.ORTHOMOSAIC,
        output_file=SimpleUploadedFile("ortho.tif", b"test"),
    )

    assert product.operation == operation
    assert operation.products.get() == product


@pytest.mark.django_db
def test_uuid_primary_keys(farm):
    import uuid

    assert isinstance(farm.pk, uuid.UUID)
