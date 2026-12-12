"""Access-control tests: users can only reach their own resources."""
import pytest
from django.test import Client


@pytest.mark.django_db
def test_login_required(client, farm):
    resp = client.get(f"/farms/{farm.pk}/")
    assert resp.status_code == 302  # redirected to login


@pytest.mark.django_db
def test_owner_can_view_farm(client, user, farm):
    client.force_login(user)
    resp = client.get(f"/farms/{farm.pk}/")
    assert resp.status_code == 200


@pytest.mark.django_db
def test_other_user_cannot_view_farm(client, other_user, farm):
    client.force_login(other_user)
    resp = client.get(f"/farms/{farm.pk}/")
    assert resp.status_code == 404


@pytest.mark.django_db
def test_other_user_cannot_view_operation(client, other_user, operation):
    client.force_login(other_user)
    resp = client.get(f"/operations/{operation.pk}/")
    assert resp.status_code == 404
