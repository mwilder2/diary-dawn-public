# app/ml/voting_systems/common.py

import os
import logging
from functools import lru_cache
from typing import List, Tuple

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from transformers.tokenization_utils_base import PreTrainedTokenizerBase
from transformers.modeling_utils import PreTrainedModel

logger = logging.getLogger("aurora")

def device() -> torch.device:
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")

# single global device used by predict()
_DEV = device()

@lru_cache(maxsize=32)
def load_model_cached(model_path: str) -> Tuple[PreTrainedModel, PreTrainedTokenizerBase]:
    logger.info(f"Loading local model from: {model_path}")
    tok = AutoTokenizer.from_pretrained(model_path, local_files_only=True)
    mdl = AutoModelForSequenceClassification.from_pretrained(model_path, local_files_only=True)
    mdl.eval()
    mdl.to(_DEV)
    return mdl, tok

@torch.inference_mode()
def predict(
    text: str, tokenizer: PreTrainedTokenizerBase, model: PreTrainedModel
) -> torch.Tensor:
    inputs = tokenizer(
        text, padding=True, truncation=True, max_length=512, return_tensors="pt"
    )
    inputs = {k: v.to(_DEV) for k, v in inputs.items()}
    outputs = model(**inputs)
    logits = outputs.logits  # type: ignore[attr-defined]
    return torch.softmax(logits, dim=-1)

def aggregate(preds: List[torch.Tensor]) -> torch.Tensor:
    return torch.mean(torch.stack(preds, dim=0), dim=0)

def run_ensemble(
    text: str, labels: List[str], model_paths: List[str]
) -> Tuple[torch.Tensor, List[str], str, float]:
    preds_list: List[torch.Tensor] = []
    for path in model_paths:
        model, tok = load_model_cached(path)
        preds = predict(text, tok, model)
        preds_list.append(preds)

        m = int(preds.argmax().item())
        logger.info(f"{path} → {labels[m]} ({float(preds[0][m]):.6f})")

    avg = aggregate(preds_list)
    m = int(avg.argmax().item())
    return avg, labels, labels[m], float(avg[0][m])
