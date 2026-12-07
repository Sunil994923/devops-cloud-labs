"""Sample job-board application used to exercise the Azure VM platform.

web    -> Flask API + UI (gunicorn), accepts uploads, enqueues jobs, answers polls
worker -> background consumer that processes queued jobs (no listening port)

Both run from the same container image with different commands.
"""

__all__ = ["__version__"]

__version__ = "0.1.0"
