# Classification methodology

[Project overview](../README.md) - [Dispatcher and checkpoint names](../persona-engine/app/ml/commands.py) - [Shared implementation](../persona-engine/app/ml/voting_systems/common.py)

## What the source implements

```mermaid
flowchart TD
    B[Book pages] --> C[Join serialized content fields]
    C --> D[Remove control characters]
    D --> N[Normalize text]
    T[Guest text] --> N
    N --> F[Repeat for each framework]
    F --> V[Four checkpoint-specific tokenizers and models]
    V --> S[Softmax per model]
    S --> M[Mean class probabilities]
    M --> W[Highest scoring label]
    W --> G[Guest winners via Redis]
    W --> P[Book winners and distributions in PostgreSQL]
```

| Framework | Classes | Configured variants |
|---|---:|---|
| [OCEAN](../persona-engine/app/ml/voting_systems/ocean/ocean_system.py) | 5 | Semantic, TF-IDF, POS, FastText |
| [DISC](../persona-engine/app/ml/voting_systems/disc/disc_system.py) | 4 | Semantic, TF-IDF, POS, FastText |
| [VARK](../persona-engine/app/ml/voting_systems/vark/vark_system.py) | 4 | Semantic, TF-IDF, POS, FastText |
| [Multiple Intelligences](../persona-engine/app/ml/voting_systems/nine_int/nine_int_system.py) | 9 | Semantic, TF-IDF, POS, FastText |

All four wrappers pass ordered labels and model paths to run_ensemble. Each model must emit scores in that exact class order. The missing checkpoint configurations prevent independent verification.

[Preprocessing](../persona-engine/app/ml/data_preprocessing/preprocessors.py) strips surrounding whitespace, removes digits, lowercases text, collapses whitespace and replaces characters outside the ASCII alphanumeric and whitespace set. This loses punctuation and many non-English characters. Book input excludes titles, emotion metadata and dream symbols. Page order is unspecified.

Each tokenizer truncates at **512 tokens**, including special tokens. Long books contribute a single truncated sequence per model. No chunking or per-page averaging occurs. The models run sequentially in evaluation mode under torch.inference_mode on CUDA when available, otherwise CPU. An LRU cache holds up to 32 model/tokenizer pairs per process.

## Worked example of soft voting

The following synthetic probabilities illustrate the calculation for DISC. They are independent of any real diary or checkpoint.

| Variant | Dominance | Influence | Steadiness | Compliance |
|---|---:|---:|---:|---:|
| Semantic | .40 | .30 | .20 | .10 |
| TF-IDF | .35 | .30 | .25 | .10 |
| POS | .10 | .70 | .10 | .10 |
| FastText | .36 | .34 | .20 | .10 |
| **Mean** | **.3025** | **.4100** | **.1875** | **.1000** |

Dominance wins three individual predictions. Influence still wins the ensemble because the implementation averages the full softmax distributions before taking argmax. There is no threshold or calibration step. The score is a relative model output within one framework. It does not measure the strength of a person's psychological trait.

The [dictionary](../backend/src/book/services/superPowers.json) converts the winner into a display name and description. GPT does not choose the winner.

## Historical model development

The developer recalls roughly 12-18 months of dataset preparation and training using approximately 50 million words of public text. The reported process included cleaning, category seed phrases, semantic representations, cosine-similarity filtering, clustering, reduction, category-specific JSON datasets and fine-tuning sixteen DistilBERT classifiers. Variants explored sensitivity to individual terms and broader sentence context.

The names in the dispatcher support the four variant families. Those names do not establish checkpoint contents. The inference code uses Hugging Face automatic sequence classifiers and does not compute TF-IDF, POS or FastText features at runtime. Training scripts, corpora, evaluation splits and metrics are absent. Scientific validity and predictive performance remain unestablished.

## Artifacts needed for inference

Under MODEL_BASE_DIR, provide the exact versioned subdirectories in the four get_*_model_paths functions. Each needs a compatible local model configuration, weights and tokenizer resources. The loader requires local files. Verify label order and output dimensions against each wrapper before interpreting scores. See [environment requirements](development.md).
