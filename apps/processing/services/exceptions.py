"""Exceptions for the NodeODM integration.

Distinct types let callers react differently to a transient connection
problem versus a genuine processing failure.
"""


class NodeODMError(Exception):
    """Base class for all NodeODM service errors."""


class NodeODMConnectionError(NodeODMError):
    """Could not reach the NodeODM server (transient; safe to retry)."""


class NodeODMTaskError(NodeODMError):
    """A task failed on the server or returned an unexpected state."""


class NodeODMNotFoundError(NodeODMError):
    """A referenced task no longer exists on the server."""
