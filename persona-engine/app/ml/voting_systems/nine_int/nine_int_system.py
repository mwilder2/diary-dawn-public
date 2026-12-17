from __future__ import annotations
from typing import List, Tuple
import torch
from app.ml.voting_systems.common import run_ensemble

NINE_INT_LABELS: List[str] = [
    "bodily",
    "existential",
    "interpersonal",
    "intrapersonal",
    "linguistic",
    "logical",
    "musical",
    "naturalist",
    "spatial",
]


def return_nine_int_predictions(
    text: str, model_paths: List[str]
) -> Tuple[torch.Tensor, List[str], str, float]:
    return run_ensemble(text, NINE_INT_LABELS, model_paths)
