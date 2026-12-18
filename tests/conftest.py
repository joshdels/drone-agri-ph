import pytest
from django.contrib.auth import get_user_model


@pytest.fixture
def user(db):
    return get_user_model().objects.create_user(
        username="farmer", password="pw12345!"
    )


@pytest.fixture
def other_user(db):
    return get_user_model().objects.create_user(
        username="intruder", password="pw12345!"
    )


@pytest.fixture
def farm(db, user):
    from apps.farms.models import Farm

    return Farm.objects.create(owner=user, name="Test Farm")


@pytest.fixture
def operation(db, farm):
    from apps.operations.models import Operation

    return Operation.objects.create(farm=farm, name="Survey 1")


@pytest.fixture
def flight(db, farm, user):
    from apps.flights.models import Flight

    f = Flight.objects.create(owner=user, name="Flight A")
    f.farms.add(farm)
    return f
