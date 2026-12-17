from __future__ import annotations

from contextlib import contextmanager
from datetime import date as _date
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sqlalchemy import select
from sqlalchemy.orm import joinedload, Session

from app.db.session import SessionLocal
from app.common.database.models.affirmation import Affirmation
from app.common.database.models.book import Book
from app.common.database.models.dream import Dream
from app.common.database.models.emotion import Emotion
from app.common.database.models.gratitude import Gratitude
from app.common.database.models.journey import Journey
from app.common.database.models.lesson import Lesson
from app.common.database.models.limitless import Limitless
from app.common.database.models.page import Page
from app.common.database.models.result import Result


@contextmanager
def _scoped_session(provided: Session | None = None):
    """
    Use an existing Session if provided; otherwise create/close a local one.
    This lets callers later inject a session (e.g., for batch ops or tests).
    """
    if provided is not None:
        yield provided
        return
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_pages_and_entry_types_by_book_and_user(
    user_id: int, book_id: int, session: Session | None = None
) -> List[Dict[str, Any]]:
    """
    Fetch a user's Book with its Pages, plus the 1:1 entry-type row for each Page.
    Mirrors the Flask behavior but uses plain SQLAlchemy sessions.
    """
    with _scoped_session(session) as db:
        stmt = (
            select(Book)
            .options(joinedload(Book.pages))
            .where(Book.id == book_id, Book.userId == user_id)
            .limit(1)
        )
        book: Optional[Book] = db.execute(stmt).scalars().first()

        if not book:
            # Keep old behavior: just return [] (and you logged/printed before)
            print(
                f"Book #{book_id} not found or does not belong to the user #{user_id}"
            )
            return []

        pages_data: List[Dict[str, Any]] = []
        for page in book.pages or []:
            page_data: Dict[str, Any] = {
                "id": page.id,
                "entry_type": page.entry_type,
                "page_number": page.page_number,
                "date": (
                    page.date.isoformat()
                    if isinstance(page.date, _date)
                    else str(page.date)
                ),
                "title": page.title,
                "emotion_name": getattr(page, "emotion_name", None),
                "emotion_value": getattr(page, "emotion_value", None),
            }

            entry_type_model = determine_entry_type_model(page.entry_type)
            if entry_type_model:
                entry_stmt = (
                    select(entry_type_model)
                    .where(entry_type_model.pageId == page.id)
                    .limit(1)
                )
                entry_type_instance = db.execute(entry_stmt).scalars().first()
                if entry_type_instance:
                    # Assumes your models implement .serialize()
                    page_data["entry_type_data"] = entry_type_instance.serialize()

            pages_data.append(page_data)

        return pages_data


def determine_entry_type_model(entry_type: str):
    """Map entry_type -> SQLAlchemy model class (unchanged)."""
    entry_type_map = {
        "limitless": Limitless,
        "gratitude": Gratitude,
        "emotion": Emotion,
        "affirmation": Affirmation,
        "dream": Dream,
        "journey": Journey,
        "lesson": Lesson,
    }
    return entry_type_map.get(entry_type)


def save_ml_results(
    user_id: int,
    book_id: int,
    predictions,
    labels: Sequence[str],
    model_name: str = "OCEAN",
    session: Session | None = None,
) -> None:
    """
    Save (or upsert) the winning trait + all scores for a given model on a book.

    `predictions` is expected to be shape [1, N] (e.g., numpy/torch). We coerce to a Python list of floats.
    """
    # Coerce predictions[0] to a Python list of floats
    # Supports torch.Tensor, numpy.ndarray, or list-like.
    vec = predictions[0]
    try:
        # torch/numpy both support .tolist()
        scores: List[float] = [float(x) for x in vec.tolist()]  # type: ignore[attr-defined]
    except Exception:
        # Fallback for generic sequences
        scores = [float(x) for x in vec]

    # Find the winning trait
    max_index = max(range(len(scores)), key=lambda i: scores[i])
    winning_trait = labels[max_index]
    winning_score = scores[max_index]

    # Additional info: full label->score mapping
    additional_info = {labels[i]: scores[i] for i in range(len(labels))}

    with _scoped_session(session) as db:
        existing_result: Optional[Result] = (
            db.execute(
                select(Result)
                .where(Result.bookId == book_id, Result.modelName == model_name)
                .limit(1)
            )
            .scalars()
            .first()
        )

        if existing_result:
            existing_result.modelName = model_name
            existing_result.traitName = winning_trait
            existing_result.traitValue = str(winning_score)
            existing_result.additionalInfo = additional_info
        else:
            new_result = Result(
                bookId=book_id,
                modelName=model_name,
                traitName=winning_trait,
                traitValue=str(winning_score),
                additionalInfo=additional_info,
            )
            db.add(new_result)

        db.commit()
