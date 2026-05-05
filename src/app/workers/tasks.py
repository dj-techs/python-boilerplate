"""Background task definitions.

Tasks are async functions that take serializable arguments and return
serializable results. The queue runtime (Arq/Celery/RQ) wraps them.

Convention:
    - Idempotent. Re-running a task with the same arguments is safe.
    - Bounded retries. Use tenacity or the queue's native retry config —
      never an infinite retry loop.
    - Observable. Emit a structlog event at start and end.
"""

from __future__ import annotations

from typing import Any

from app.core.logging import get_logger

logger = get_logger(__name__)


async def example_send_welcome_email(user_id: int, email: str) -> dict[str, Any]:
    """Send a welcome email to a newly created user.

    This is a placeholder — wire it to your email provider (SES, SendGrid).
    """
    logger.info("task.welcome_email.start", user_id=user_id)
    # ... call email provider here ...
    logger.info("task.welcome_email.done", user_id=user_id, email=email)
    return {"sent": True, "user_id": user_id}
