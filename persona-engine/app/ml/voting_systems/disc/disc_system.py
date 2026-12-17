from __future__ import annotations
from typing import List, Tuple
import torch
from app.ml.voting_systems.common import run_ensemble

DISC_LABELS: List[str] = ["dominance", "influence", "steadiness", "compliance"]


def return_disc_predictions(
    text: str, model_paths: List[str]
) -> Tuple[torch.Tensor, List[str], str, float]:
    return run_ensemble(text, DISC_LABELS, model_paths)
