# Guided source review

[Overview](../README.md) - [Data model](data-model.md) - [Inference](machine-learning.md)

Follow a synthetic gratitude entry from request validation to a displayed classification. The final two stops examine the identity and presentation layers separately.

| Stop | Source and symbol | What to examine |
|---|---|---|
| 1 | [Page](../backend/src/page/entities/page.entity.ts) | Shared page metadata and seven optional one-to-one relationships make entry types independently extensible. |
| 2 | [PageDto](../backend/src/page/dto/page.dto.ts) | The nested discriminator selects a validation class for the incoming detail object. Compare the outer and nested type fields. |
| 3 | [PageRepository.createPageAndEntryType](../backend/src/page/page.repository.ts) | Follow the generated page ID into the subtype save, then inspect rollback and release. Observe where the page number is read. |
| 4 | [HeroGenerationService.generateHeroFromBook](../backend/src/hero-generation/services/hero-generation.service.ts) | The JWT subject and book ID cross the worker boundary. Compare the text payload for a guest. |
| 5 | [get_pages_and_entry_types_by_book_and_user](../persona-engine/app/common/database/db_interactions.py) | The worker reconstructs heterogeneous records. The same file converts prediction tensors to JSON-compatible values for persistence. |
| 6 | [process_ml_for_book](../persona-engine/app/ml/commands.py) | Compare the two workflow loops, their common dispatch and the point at which each sends completion. |
| 7 | [run_ensemble](../persona-engine/app/ml/voting_systems/common.py) | Follow one tensor through tokenization, device placement, softmax, stacking, mean and argmax. |
| 8 | [BookService.findResultsByBookAndUser](../backend/src/book/services/book.service.ts) | Raw labels become display objects through a dictionary. The guest path shares that interpretation. |
| 9 | [AuthenticationService.refreshTokens](../backend/src/auth-service/authentication.service.ts) | Trace signature verification, Redis identifier checks, invalidation and issuance. Consider simultaneous sessions. |
| 10 | [Page selectors](../frontend/src/app/page/store/page.selectors.ts) | Inspect date filtering, counts and averages derived from application state. These journal metrics are independent of model output. |

To close the event loop, compare the [completion subscriber](../backend/src/hero-generation/services/pub-sub.service.ts), [gateway](../backend/src/hero-generation/hero.gateway.ts) and [client listener](../frontend/src/app/hero/services/gateway.service.ts). The database query retains ownership information that the final event lacks.
