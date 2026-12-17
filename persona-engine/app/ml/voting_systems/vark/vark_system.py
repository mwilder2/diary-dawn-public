from __future__ import annotations
from typing import List, Tuple
import torch
from app.ml.voting_systems.common import run_ensemble

VARK_LABELS: List[str] = ["auditory", "kinesthetic", "readingwriting", "visual"]


def return_vark_predictions(
    text: str, model_paths: List[str]
) -> Tuple[torch.Tensor, List[str], str, float]:
    return run_ensemble(text, VARK_LABELS, model_paths)
