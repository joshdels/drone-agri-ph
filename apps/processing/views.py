from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from apps.core.access import get_job, get_operation

from .forms import ProcessingJobForm
from .models import ProcessingJob
from .services import orchestration


@login_required
def job_create(request, operation_pk):
    operation = get_operation(request.user, operation_pk)
    if request.method == "POST":
        form = ProcessingJobForm(request.POST, operation=operation)
        if form.is_valid():
            job = form.save(commit=False)
            job.operation = operation
            job.parameters = form.build_parameters()
            job.save()
            form.save_m2m()
            messages.success(
                request,
                "Processing job queued. The worker will submit it to NodeODM.",
            )
            return redirect(job)
    else:
        form = ProcessingJobForm(operation=operation)
    return render(request, "processing/form.html", {
        "form": form, "operation": operation,
    })


@login_required
def job_detail(request, pk):
    job = get_job(request.user, pk)
    return render(request, "processing/detail.html", {
        "job": job, "products": job.products.all(),
    })


@login_required
def job_status(request, pk):
    """HTMX partial: status + progress, polled by the detail page."""
    job = get_job(request.user, pk)
    return render(request, "processing/_status.html", {"job": job})


@login_required
def job_cancel(request, pk):
    job = get_job(request.user, pk)
    if request.method == "POST" and not job.is_terminal:
        orchestration.cancel_job(job)
        messages.success(request, "Cancellation requested.")
    return redirect(job)


@login_required
def job_retry(request, pk):
    job = get_job(request.user, pk)
    if request.method == "POST" and job.status in {
        ProcessingJob.Status.FAILED, ProcessingJob.Status.CANCELLED
    }:
        # Controlled retry: only resubmit if nothing was produced, so previous
        # results are never overwritten.
        if job.products.exists():
            messages.error(
                request, "This job already has products; create a new job "
                         "instead of retrying."
            )
        else:
            job.status = ProcessingJob.Status.PENDING
            job.nodeodm_uuid = ""
            job.error_message = ""
            job.progress = 0.0
            job.claimed_at = None
            job.save()
            messages.success(request, "Job requeued.")
    return redirect(job)
