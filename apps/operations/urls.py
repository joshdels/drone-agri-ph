from django.urls import path

from . import views

app_name = "operations"

urlpatterns = [
    path("farm/<uuid:farm_pk>/create/", views.operation_create, name="create"),
    path("<uuid:pk>/", views.operation_detail, name="detail"),
    path("<uuid:pk>/edit/", views.operation_edit, name="edit"),
    path("<uuid:pk>/delete/", views.operation_delete, name="delete"),
]
