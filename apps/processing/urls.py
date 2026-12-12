from django.urls import path

from . import views

app_name = "processing"

urlpatterns = [
    path("operation/<uuid:operation_pk>/create/", views.job_create,
         name="create"),
    path("<uuid:pk>/", views.job_detail, name="detail"),
    path("<uuid:pk>/status/", views.job_status, name="status"),
    path("<uuid:pk>/cancel/", views.job_cancel, name="cancel"),
    path("<uuid:pk>/retry/", views.job_retry, name="retry"),
]
