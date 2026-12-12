from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.core.access import get_flight, get_operation

from .forms import FlightForm
from .services import add_images


@login_required
def flight_create(request, operation_pk):
    operation = get_operation(request.user, operation_pk)
    if request.method == "POST":
        form = FlightForm(request.POST)
        if form.is_valid():
            flight = form.save(commit=False)
            flight.operation = operation
            flight.save()
            messages.success(request, "Flight created.")
            return redirect(flight)
    else:
        form = FlightForm()
    return render(request, "flights/form.html", {
        "form": form, "operation": operation, "mode": "create",
    })


@login_required
def flight_detail(request, pk):
    flight = get_flight(request.user, pk)
    return render(request, "flights/detail.html", {
        "flight": flight,
        "images": flight.images.all(),
    })


@login_required
def flight_upload(request, pk):
    flight = get_flight(request.user, pk)
    if request.method == "POST":
        files = request.FILES.getlist("images")
        if not files:
            messages.warning(request, "No files selected.")
            return redirect("flights:upload", pk=flight.pk)
        created, errors = add_images(flight, files)
        if created:
            messages.success(request, f"Uploaded {len(created)} image(s).")
        for err in errors:
            messages.error(request, err)
        return redirect(flight)
    return render(request, "flights/upload.html", {"flight": flight})


@login_required
def flight_delete(request, pk):
    flight = get_flight(request.user, pk)
    operation = flight.operation
    if request.method == "POST":
        flight.delete()
        messages.success(request, "Flight deleted.")
        return redirect(operation)
    return render(request, "flights/confirm_delete.html", {"flight": flight})
