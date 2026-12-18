import os

from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404

from apps.analysis.services import default_analyses_for_product
from apps.core.access import admin_required, get_product
from django.shortcuts import redirect, render


@login_required
def product_detail(request, pk):
    product = get_product(request.user, pk)
    return render(request, "products/detail.html", {
        "product": product,
        "analyses": product.analyses.all(),
    })


@login_required
def product_download(request, pk):
    """Protected download. Ownership is enforced by get_product; the file is
    streamed from its stored path (never a client-supplied path)."""
    product = get_product(request.user, pk)
    if not product.output_file or not os.path.exists(product.output_file.path):
        raise Http404("File not found.")
    return FileResponse(
        open(product.output_file.path, "rb"),
        as_attachment=True,
        filename=os.path.basename(product.output_file.name),
    )


@login_required
@admin_required
def product_analyze(request, pk):
    """Queue the default analyses for this product."""
    product = get_product(request.user, pk)
    if request.method == "POST":
        from apps.analysis.services import run_analysis

        analyses = default_analyses_for_product(product)
        for analysis in analyses:
            run_analysis(analysis)
    return redirect(product)
