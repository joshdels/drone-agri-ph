from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .services import overview_dashboard_data


@login_required
def overview(request):
    return render(request, "overview/index.html", {
        "data": overview_dashboard_data(request.user),
        "nav_active": "overview",
    })
