"""Database relationship and cascade tests."""
import pytest


@pytest.mark.django_db
def test_farm_operation_flight_hierarchy(flight, operation, farm):
    assert flight.operation == operation
    assert operation.farm == farm
    assert farm.operations.count() == 1
    assert operation.flights.count() == 1


@pytest.mark.django_db
def test_cascade_delete_farm(farm, operation, flight):
    from apps.flights.models import Flight
    from apps.operations.models import Operation

    farm.delete()
    assert Operation.objects.count() == 0
    assert Flight.objects.count() == 0


@pytest.mark.django_db
def test_processing_job_requires_same_operation(operation, flight):
    from apps.operations.models import Operation
    from apps.processing.models import ProcessingJob

    other_op = Operation.objects.create(farm=operation.farm, name="Other")
    from apps.flights.models import Flight

    foreign_flight = Flight.objects.create(operation=other_op, name="X")

    job = ProcessingJob.objects.create(operation=operation, name="J")
    job.flights.add(flight, foreign_flight)

    from django.core.exceptions import ValidationError

    with pytest.raises(ValidationError):
        job.clean()


@pytest.mark.django_db
def test_uuid_primary_keys(farm):
    import uuid

    assert isinstance(farm.pk, uuid.UUID)
