from django.urls import path

from . import views

app_name = "flights"

urlpatterns = [
    path("operation/<uuid:operation_pk>/create/", views.flight_create,
         name="create"),
    path("<uuid:pk>/", views.flight_detail, name="detail"),
    path("<uuid:pk>/upload/", views.flight_upload, name="upload"),
    path("<uuid:pk>/delete/", views.flight_delete, name="delete"),
]
