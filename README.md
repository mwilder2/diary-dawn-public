# Diary Dawn

Diary Dawn is an experimental journal that turns structured entries into text classifications for personal reflection. It brings together an Angular client, a NestJS application server and a Python inference service.

**Source portfolio ? Historical snapshot ? Synthetic data only**

The source shows how a book becomes four classification results. Sixteen local transformer checkpoints are configured across four ensembles. Each ensemble averages class probabilities, then the application maps the winning label to a reader-facing description. A separate GPT-4 chat feature accepts questions.

The trained models, training pipeline, datasets and private deployment settings are absent. End-to-end operation has not been verified. **Do not deploy this snapshot with personal data.** Authenticated result delivery currently broadcasts across connected clients. See [limitations and privacy](docs/limitations.md).

## Follow a book through the system

```mermaid
flowchart LR
  A[Angular and NgRx] -->|HTTP| N[NestJS]
  N -->|Socket.IO events| A
  N <-->|TypeORM| D[(PostgreSQL)]
  N -->|Request| R[Redis Pub/Sub]
  R -->|Text or IDs| P[Python worker]
  P <-->|SQLAlchemy| D
  P -->|Completion| R
  R -->|Result or IDs| N
  N -->|Separate chat prompt| G[OpenAI]
```

For a signed-in user, NestJS publishes identifiers. Python reads the book, extracts eligible entry content and saves scores in PostgreSQL. For a guest, Redis carries the text and returns the winners directly. Both paths use the same classifiers and interpretation dictionary.

## Five-minute source review

| Question | Start here |
|---|---|
| How does one page support seven entry types? | [Page relationships](backend/src/page/entities/page.entity.ts) and [nested DTO discriminator](backend/src/page/dto/page.dto.ts) |
| How are journal records turned into model input? | [SQLAlchemy extraction](persona-engine/app/common/database/db_interactions.py) and [preprocessing](persona-engine/app/ml/data_preprocessing/preprocessors.py) |
| How do sixteen predictions become four results? | [Framework dispatch](persona-engine/app/ml/commands.py) and [shared inference and voting](persona-engine/app/ml/voting_systems/common.py) |
| Where does a winning label acquire its description? | [BookService](backend/src/book/services/book.service.ts) and [classification dictionary](backend/src/book/services/superPowers.json) |
| How does the UI respond to completion? | [Redis subscriber](backend/src/hero-generation/services/pub-sub.service.ts) and [Angular socket handler](frontend/src/app/hero/services/gateway.service.ts) |

For a longer review, follow the [ten source stops](docs/technical-walkthrough.md).

## Repository guide

| Application | Main technologies | Responsibility |
|---|---|---|
| [frontend](frontend/README.md) | Angular 17, NgRx 17, RxJS, Chart.js | Forms, navigation, derived journal statistics and events |
| [backend](backend/README.md) | NestJS 10, TypeORM, Socket.IO | Authentication, journal rules, persistence and orchestration |
| [persona-engine](persona-engine/README.md) | FastAPI, SQLAlchemy, PyTorch, Transformers | Record extraction, local inference and score persistence |

Read the [architecture](docs/architecture.md), [request sequences](docs/request-lifecycle.md), [relational model](docs/data-model.md) and [classification methodology](docs/machine-learning.md). The [development guide](docs/development.md) inventories configuration and missing resources.

## Authorship and scope

I developed Diary Dawn independently with AI-assisted development support. This monorepo brings together snapshots from three private repositories developed at different times. Publication preparation removed private configuration, historical Git metadata, uploads, screenshots and unrelated project material. The original service boundaries and inference logic remain visible.

The framework labels are experimental writing prompts. No clinical validity, psychological measurement accuracy or predictive performance is claimed.
