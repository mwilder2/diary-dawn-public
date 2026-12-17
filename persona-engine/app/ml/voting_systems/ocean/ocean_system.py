from __future__ import annotations
from typing import List, Tuple
import torch
from app.ml.voting_systems.common import run_ensemble

OCEAN_LABELS: List[str] = [
    "agreeableness",
    "conscientiousness",
    "extraversion",
    "neuroticism",
    "openness",
]


def return_ocean_predictions(
    text: str, model_paths: List[str]
) -> Tuple[torch.Tensor, List[str], str, float]:
    return run_ensemble(text, OCEAN_LABELS, model_paths)
