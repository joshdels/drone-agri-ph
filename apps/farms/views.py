from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.core.access import admin_required, get_farm, visible_farms
from apps.core.geospatial.vector import BoundaryParseError

from .forms import FarmForm
from .services import apply_boundary_file, portfolio_dashboard_data


@login_required
def farm_list(request):
    farms = visible_farms(request.user)
    return render(request, "farms/list.html", {
        "data": portfolio_dashboard_data(request.user, farms),
        "nav_active": "overview",
    })


@login_required
@admin_required
def farm_create(request):
    if request.method == "POST":
        form = FarmForm(request.POST, request.FILES)
        if form.is_valid():
            farm = form.save(commit=False)
            farm.owner = request.user
            farm.save()
            form.save_m2m()
            _handle_boundary(request, form, farm)
            messages.success(request, "Farm created.")
            return redirect(farm)
    else:
        form = FarmForm()
    return render(request, "farms/form.html", {"form": form, "mode": "create"})


@login_required
def farm_detail(request, pk):
    farm = get_farm(request.user, pk)
    return render(request, "farms/detail.html", {
        "farm": farm,
        "operations": farm.operations.all(),
    })


@login_required
@admin_required
def farm_edit(request, pk):
    farm = get_farm(request.user, pk)
    if request.method == "POST":
        form = FarmForm(request.POST, request.FILES, instance=farm)
        if form.is_valid():
            farm = form.save()
            _handle_boundary(request, form, farm)
            messages.success(request, "Farm updated.")
            return redirect(farm)
    else:
        form = FarmForm(instance=farm)
    return render(request, "farms/form.html", {
        "form": form, "mode": "edit", "farm": farm,
    })


@login_required
@admin_required
def farm_delete(request, pk):
    farm = get_farm(request.user, pk)
    if request.method == "POST":
        farm.delete()
        messages.success(request, "Farm deleted.")
        return redirect("farms:list")
    return render(request, "farms/confirm_delete.html", {"farm": farm})


def _handle_boundary(request, form, farm):
    boundary_file = form.cleaned_data.get("boundary_file")
    if not boundary_file:
        return
    try:
        apply_boundary_file(farm, boundary_file)
        messages.success(request, "Boundary processed.")
    except BoundaryParseError as exc:
        messages.error(request, f"Boundary ignored: {exc}")
