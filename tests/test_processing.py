"""Processing orchestration tests with a mocked NodeODM client."""
from unittest.mock import MagicMock

import pytest


class FakeClient:
    """Stands in for NodeODMClient. No network, deterministic responses."""

    def __init__(self):
        self.created = False

    def create_task(self, image_paths, name=None, options=None):
        self.created = True
        return "fake-uuid-123"

    def get_status(self, uuid):
        return {"status": "completed", "progress": 100.0, "nodeodm_code": 40}

    def get_logs(self, uuid):
        return "log line"


@pytest.mark.django_db
def test_submit_sets_uuid_and_is_idempotent(operation, flight):
    from apps.processing.models import ProcessingJob
    from apps.processing.services import orchestration

    # Give the job an image path by faking collect_image_paths.
    job = ProcessingJob.objects.create(operation=operation, name="J")
    job.flights.add(flight)

    orchestration.collect_image_paths = lambda j: ["/tmp/fake.jpg"]
    client = FakeClient()

    uuid = orchestration.submit_job(job, client=client)
    assert uuid == "fake-uuid-123"
    job.refresh_from_db()
    assert job.nodeodm_uuid == "fake-uuid-123"
    assert job.status == ProcessingJob.Status.QUEUED

    # Second call must NOT create another task.
    client.created = False
    orchestration.submit_job(job, client=client)
    assert client.created is False


@pytest.mark.django_db
def test_poll_marks_completed_as_downloading(operation, flight):
    from apps.processing.models import ProcessingJob
    from apps.processing.services import orchestration

    job = ProcessingJob.objects.create(
        operation=operation, name="J", nodeodm_uuid="fake-uuid-123"
    )
    status = orchestration.poll_job(job, client=FakeClient())
    assert status == ProcessingJob.Status.DOWNLOADING


@pytest.mark.django_db
def test_claim_next_pending(operation):
    from apps.processing.models import ProcessingJob
    from apps.processing.services import orchestration

    ProcessingJob.objects.create(operation=operation, name="A")
    claimed = orchestration.claim_next_pending()
    assert claimed is not None
    assert claimed.status == ProcessingJob.Status.UPLOADING
    # Nothing left to claim.
    assert orchestration.claim_next_pending() is None
