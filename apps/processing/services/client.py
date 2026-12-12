"""Thin wrapper around PyODM — the ONLY module that talks to NodeODM.

Views and models must not import pyodm directly; they go through this client
(or orchestration.py) so the integration stays swappable and testable
(mock this class in tests).
"""
import logging

from django.conf import settings

from .exceptions import (
    NodeODMConnectionError,
    NodeODMNotFoundError,
    NodeODMTaskError,
)

logger = logging.getLogger(__name__)

# Map PyODM TaskStatus codes to ProcessingJob.Status strings.
# PyODM: QUEUED=10, RUNNING=20, FAILED=30, COMPLETED=40, CANCELED=50
PYODM_STATUS_MAP = {
    10: "queued",
    20: "processing",
    30: "failed",
    40: "completed",
    50: "cancelled",
}


class NodeODMClient:
    def __init__(self, host=None, port=None, token=None):
        cfg = settings.NODEODM
        self.host = host or cfg["HOST"]
        self.port = port or cfg["PORT"]
        self.token = token if token is not None else cfg["TOKEN"]
        self._node = None

    @property
    def node(self):
        if self._node is None:
            # Lazy import so importing this module needs no pyodm install.
            from pyodm import Node

            self._node = Node(self.host, self.port, token=self.token or "")
        return self._node

    # ---- Server ----

    def is_available(self):
        try:
            self.node.info()
            return True
        except Exception as exc:
            logger.warning("NodeODM unavailable: %s", exc)
            return False

    def info(self):
        try:
            return self.node.info()
        except Exception as exc:
            raise NodeODMConnectionError(str(exc)) from exc

    def options(self):
        try:
            return self.node.options()
        except Exception as exc:
            raise NodeODMConnectionError(str(exc)) from exc

    # ---- Tasks ----

    def create_task(self, image_paths, name=None, options=None):
        """Upload images and create a task. Returns the NodeODM task UUID.

        Non-idempotent step: a crash between the server accepting the task and
        us persisting the UUID may require manual reconciliation (see
        docs/processing-pipeline.md).
        """
        if not image_paths:
            raise NodeODMTaskError("No images supplied for processing.")
        try:
            task = self.node.create_task(
                files=list(image_paths), options=options or {}, name=name
            )
            return task.uuid
        except Exception as exc:
            raise NodeODMTaskError(
                f"Failed to create NodeODM task: {exc}"
            ) from exc

    def _task(self, uuid):
        try:
            return self.node.get_task(uuid)
        except Exception as exc:
            msg = str(exc).lower()
            if "not found" in msg or "404" in msg:
                raise NodeODMNotFoundError(uuid) from exc
            raise NodeODMConnectionError(str(exc)) from exc

    def get_status(self, uuid):
        """Normalized dict: {status, progress, nodeodm_code}."""
        task = self._task(uuid)
        info = task.info()
        code = getattr(info.status, "value", info.status)
        return {
            "status": PYODM_STATUS_MAP.get(code, "processing"),
            "progress": float(getattr(info, "progress", 0.0) or 0.0),
            "nodeodm_code": code,
        }

    def get_logs(self, uuid):
        task = self._task(uuid)
        try:
            return "\n".join(task.output())
        except Exception as exc:
            logger.warning("Could not fetch logs for %s: %s", uuid, exc)
            return ""

    def download_results(self, uuid, dest_dir):
        """Download and extract all assets into dest_dir. Returns dest_dir."""
        task = self._task(uuid)
        try:
            task.download_assets(dest_dir)
            return dest_dir
        except Exception as exc:
            raise NodeODMTaskError(
                f"Failed to download results for {uuid}: {exc}"
            ) from exc

    def cancel(self, uuid):
        task = self._task(uuid)
        try:
            task.cancel()
        except Exception as exc:
            raise NodeODMTaskError(f"Failed to cancel {uuid}: {exc}") from exc
