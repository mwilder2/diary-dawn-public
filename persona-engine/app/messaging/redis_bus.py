# app/messaging/redis_bus.py
import json
import logging
from threading import Event, Thread
from redis import Redis

from app.config import settings
from app.services.classify import process_ml_for_book, process_text_for_public
from app.messaging.publisher import publish_response_to_nest
from app.messaging import topics

logger = logging.getLogger("aurora")


class RedisListener:
    def __init__(self) -> None:
        self.client = Redis(host=settings.REDIS_HOST, port=settings.REDIS_PORT)
        self._stop = Event()
        self._thread: Thread | None = None

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._thread = Thread(target=self._run, name="redis-listener", daemon=True)
        self._thread.start()
        logger.info("Redis listener thread started.")

    def stop(self) -> None:
        self._stop.set()
        logger.info("Redis listener stop signal set.")

    def _run(self) -> None:
        try:
            pubsub = self.client.pubsub()
            pubsub.subscribe([topics.GENERATE_CHANNEL])
            logger.info(f"Subscribed to Redis channel(s): {topics.GENERATE_CHANNEL}")

            for message in pubsub.listen():
                if self._stop.is_set():
                    break
                if message.get("type") != "message":
                    continue

                try:
                    raw = message.get("data", None)
                    if raw is None:
                        continue
                    if isinstance(raw, (bytes, bytearray)):
                        text = raw.decode("utf-8", errors="replace")
                    elif isinstance(raw, str):
                        text = raw
                    else:
                        text = str(raw)

                    data = json.loads(text)

                    if "userId" in data and "bookId" in data:
                        process_ml_for_book(data["userId"], data["bookId"])
                    elif "text" in data and "sessionId" in data:
                        process_text_for_public(data["text"], data["sessionId"])
                    else:
                        error_response = {
                            "error": "Unexpected message format",
                            "detail": "The message did not contain the expected keys.",
                        }
                        publish_response_to_nest(
                            topics.ERROR_CHANNEL, error_response
                        )

                except Exception as inner_ex:
                    logger.exception(f"Error handling message: {inner_ex}")

        except Exception as ex:
            logger.exception(f"Error in Redis listener: {ex}")
