import json
import logging
from typing import Any, Dict
from redis import Redis

from app.config import settings
from app.messaging import topics

logger = logging.getLogger("aurora")

# Single Redis publisher client for this process
_redis_pub = Redis(host=settings.REDIS_HOST, port=settings.REDIS_PORT)


def _publish_json(channel: str, payload: Dict[str, Any]) -> bool:
    """Publish a JSON payload to a Redis channel."""
    try:
        _redis_pub.publish(channel, json.dumps(payload))
        logger.info(f"Published to {channel}: keys={list(payload.keys())}")
        return True
    except Exception as e:  # pragma: no cover
        logger.exception(f"Error publishing to {channel}: {e}")
        return False


# Legacy completion contracts


def publish_complete_message(user_id: int, book_id: int) -> bool:
    """Publish completion for a specific user/book to the legacy completion channel."""
    message = {"userId": user_id, "bookId": book_id}
    return _publish_json(topics.COMPLETION_CHANNEL, message)


def publish_response_to_nest(channel: str, message: Dict[str, Any]) -> bool:
    """Publish an arbitrary response back to NestJS on the given channel."""
    # Ensure message is JSON-serializable; if not, coerce to strings defensively.
    coerced: Dict[str, Any] = {}
    for k, v in message.items():
        try:
            json.dumps(v)
            coerced[k] = v
        except TypeError:
            coerced[k] = str(v)
    return _publish_json(channel, coerced)


def publish_public_results_complete_message(
    results: Dict[str, Any], sessionId: str
) -> bool:
    """Publish public (non-registered) classification results."""
    # The public subscriber expects an array of records.
    try:
        results_list = list(results.values())
    except Exception:
        # If results isn't a dict, fall back to wrapping it
        results_list = [results]
    message = {"results": results_list, "sessionId": sessionId}
    return _publish_json(topics.PUBLIC_COMPLETION_CHANNEL, message)


# === Optional convenience used elsewhere (kept for parity / future use) ===


def publish_error(detail: str, extra: Dict[str, Any] | None = None) -> bool:
    payload = {"error": "Unexpected message format", "detail": detail}
    if extra:
        payload.update(extra)
    return _publish_json(topics.ERROR_CHANNEL, payload)
