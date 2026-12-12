"""Lightweight background processing worker.

    python manage.py run_processing_worker

Not Celery — a simple poll loop that drives services.orchestration. It:
  1. Recovers active jobs interrupted by a restart.
  2. Claims pending jobs atomically (SKIP LOCKED) so duplicate workers are safe.
  3. Submits imagery, persisting the NodeODM UUID before anything else.
  4. Polls progress and advances status.
  5. Downloads results and registers products on completion.

Known limitation: a crash between NodeODM accepting a task and us persisting
its UUID can orphan a remote task (manual reconciliation). See
docs/processing-pipeline.md.
"""
import logging
import signal
import time

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.processing.models import ProcessingJob
from apps.processing.services import orchestration
from apps.processing.services.client import NodeODMClient
from apps.processing.services.exceptions import (
    NodeODMConnectionError,
    NodeODMError,
)

logger = logging.getLogger("apps.processing.worker")


class Command(BaseCommand):
    help = "Run the NodeODM processing worker loop."

    def add_arguments(self, parser):
        parser.add_argument(
            "--once", action="store_true",
            help="Process a single cycle and exit (useful for testing/cron).",
        )
        parser.add_argument(
            "--interval", type=int, default=settings.WORKER_POLL_INTERVAL,
            help="Seconds between cycles.",
        )

    def handle(self, *args, **options):
        self._running = True
        signal.signal(signal.SIGTERM, self._stop)
        signal.signal(signal.SIGINT, self._stop)

        interval = options["interval"]
        self.stdout.write(self.style.SUCCESS("Processing worker started."))

        while self._running:
            try:
                self._cycle()
            except Exception:  # never let one bad cycle kill the worker
                logger.exception("Worker cycle error")
            if options["once"]:
                break
            time.sleep(interval)

        self.stdout.write("Processing worker stopped.")

    def _stop(self, *args):
        logger.info("Shutdown signal received; finishing current cycle.")
        self._running = False

    def _cycle(self):
        client = NodeODMClient()

        # 1. Advance jobs already in flight (also recovers after a restart).
        active = ProcessingJob.objects.filter(
            status__in=ProcessingJob.ACTIVE_STATUSES
        )
        for job in active:
            self._advance(job, client)

        # 2. Claim and submit one new pending job per cycle.
        job = orchestration.claim_next_pending()
        if job:
            self._submit(job, client)

    def _submit(self, job, client):
        try:
            orchestration.submit_job(job, client=client)
        except NodeODMConnectionError as exc:
            # Transient: put it back to pending to retry next cycle.
            logger.warning("NodeODM unreachable; requeueing job %s: %s",
                           job.pk, exc)
            job.status = ProcessingJob.Status.PENDING
            job.claimed_at = None
            job.save(update_fields=["status", "claimed_at", "updated_at"])
        except NodeODMError as exc:
            orchestration._fail(job, f"Submission failed: {exc}")

    def _advance(self, job, client):
        try:
            if job.status == ProcessingJob.Status.DOWNLOADING:
                orchestration.finalize_job(job, settings.MEDIA_ROOT, client)
                return
            status = orchestration.poll_job(job, client=client)
            if status == ProcessingJob.Status.DOWNLOADING:
                orchestration.finalize_job(job, settings.MEDIA_ROOT, client)
        except NodeODMConnectionError as exc:
            logger.warning("Transient error polling job %s: %s", job.pk, exc)
        except NodeODMError as exc:
            orchestration._fail(job, str(exc))
