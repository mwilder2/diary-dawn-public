# Thin orchestration layer so your FastAPI code calls one place,
# and this calls your existing ML commands. We'll update this as we port ML files.

from app.ml.commands import process_ml_for_book as _process_ml_for_book
from app.ml.commands import process_text_for_public as _process_text_for_public


def process_ml_for_book(user_id: int, book_id: int) -> None:
    _process_ml_for_book(user_id, book_id)


def process_text_for_public(text: str, session_id: str) -> None:
    _process_text_for_public(text, session_id)
