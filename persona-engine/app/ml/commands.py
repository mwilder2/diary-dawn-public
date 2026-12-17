from __future__ import annotations

import logging
from typing import Dict, List, Tuple

from app.common.database.db_interactions import (
    get_pages_and_entry_types_by_book_and_user,
    save_ml_results,
)
from app.ml.voting_systems.disc.disc_system import return_disc_predictions
from app.ml.voting_systems.ocean.ocean_system import return_ocean_predictions
from app.ml.data_preprocessing.preprocessors import (
    concatenate_and_refine_data,
    preprocess_text,
)
from app.ml.voting_systems.vark.vark_system import return_vark_predictions
from app.messaging.publisher import (
    publish_complete_message,
    publish_public_results_complete_message,
)
from app.ml.voting_systems.nine_int.nine_int_system import return_nine_int_predictions
from app.config import settings

import torch

logger = logging.getLogger("aurora")

# ---- Public API (called by Redis listener / services) ------------------------


def process_ml_for_book(user_id: int, book_id: int):
    """End-to-end: fetch pages, preprocess, run all models, save results, publish completion."""
    try:
        data = get_pages_and_entry_types_by_book_and_user(user_id, book_id)
        preprocessed_data = concatenate_and_refine_data(data)

        models_to_process = ["OCEAN", "DISC", "VARK", "NINE_INT"]
        for model in models_to_process:
            predictions, labels, winning_trait, winning_score = _run_model(
                model, preprocessed_data
            )
            save_ml_results(user_id, book_id, predictions, labels, model_name=model)
            logger.info(
                f"{model} results: {winning_trait} with a score of {winning_score}"
            )

        publish_complete_message(user_id, book_id)
        logger.info("ML processing completed for all models")
        return "ML processing completed for all models"

    except Exception as e:
        logger.exception(f"ML processing failed for user {user_id} book {book_id}: {e}")
        return {"error": "Failed to process ML for book"}


def process_text_for_public(text: str, sessionId: str):
    """Process ad-hoc text (no user/book), publish results to public completion channel."""
    try:
        preprocessed_text = preprocess_text(text)
        results: Dict[str, Dict[str, str]] = {}

        models_to_process = ["OCEAN", "DISC", "VARK", "NINE_INT"]
        last_trait, last_score, last_model = None, None, None

        for model in models_to_process:
            predictions, labels, winning_trait, winning_score = _run_model(
                model, preprocessed_text
            )
            last_trait, last_score, last_model = winning_trait, winning_score, model
            results[model] = {
                "modelName": model,
                "traitName": winning_trait,
                "traitValue": f"{winning_score:.4f}",
            }

        # log final model outcome for visibility
        if last_model is not None:
            logger.info(
                f"{last_model} results: {last_trait} with a score of {last_score}"
            )

        publish_public_results_complete_message(results, sessionId)
        return {"status": "ok"}

    except Exception as e:
        logger.exception(f"Error processing public text: {e}")
        return {"error": "Failed to process text"}


# ---- Internal helpers --------------------------------------------------------


def _run_model(
    model: str, preprocessed_text: str
) -> Tuple[torch.Tensor, List[str], str, float]:
    """Dispatch to the correct model system and return a common tuple:
    (predictions [Tensor shape (1, N)], labels, winning_trait, winning_score)
    """
    if model == "OCEAN":
        paths = get_ocean_model_paths()
        return return_ocean_predictions(preprocessed_text, paths)
    if model == "DISC":
        paths = get_disc_model_paths()
        return return_disc_predictions(preprocessed_text, paths)
    if model == "VARK":
        paths = get_vark_model_paths()
        return return_vark_predictions(preprocessed_text, paths)
    if model == "NINE_INT":
        paths = get_nine_int_model_paths()
        return return_nine_int_predictions(preprocessed_text, paths)

    raise ValueError(f"Unknown model: {model}")


# ---- Model path helpers (kept identical, with optional base override) --------


def _base(p: str) -> str:
    # Let callers override model base via env if they want; default matches your original.
    base = getattr(settings, "MODEL_BASE_DIR", "/codebase/app/ml/classifiers")
    # If absolute path already, keep it; else join to base.
    return p if p.startswith("/") else f"{base}/{p}"


def get_ocean_model_paths() -> List[str]:
    return [
        _base("ocean/distilbert_sst_fine_tuned_ocean_semantic_april_2024_v1"),
        _base("ocean/distilbert_sst_fine_tuned_ocean_tfidf_april_2024_v2"),
        _base("ocean/distilbert_sst_fine_tuned_ocean_pos_april_2024_v2"),
        _base("ocean/distilbert_sst_fine_tuned_ocean_fasttext_april_2024_v1"),
    ]


def get_disc_model_paths() -> List[str]:
    return [
        _base("disc/distilbert-sst-2-finetuned_disc_semantic_v1_april_2024"),
        _base("disc/distilbert-sst-2-finetuned_disc_tfidf_april_2024_v2"),
        _base("disc/distilbert-sst-2-finetuned_disc_pos_april_2024_v2"),
        _base("disc/distilbert-sst-2-finetuned_disc_fasttext_april_2024_v1"),
    ]


def get_vark_model_paths() -> List[str]:
    return [
        _base("vark/distilbert_sst_fine_tuned_vark_semantic_april_2024_v1"),
        _base("vark/distilbert_sst_fine_tuned_vark_tfidf_april_2024_v2"),
        _base("vark/distilbert_sst_fine_tuned_vark_pos_april_2024_v1"),
        _base("vark/distilbert_sst_fine_tuned_vark_fasttext_april_2024_v1"),
    ]


def get_nine_int_model_paths() -> List[str]:
    return [
        _base(
            "nine_int/distilbert-base-uncased-finetuned-sst_9_int_semantic_april_2024_v2"
        ),
        _base(
            "nine_int/distilbert-base-uncased-finetuned-sst_9_int_tfidf_may_2024_v1.1"
        ),
        _base("nine_int/distilbert-base-uncased-finetuned-sst_9_int_pos_may_2024_v1"),
        _base(
            "nine_int/distilbert-base-uncased-finetuned-sst_9_int_fasttext_may_2024_v1"
        ),
    ]
