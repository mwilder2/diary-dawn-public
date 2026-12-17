# Limitations and restoration priorities

[Project overview](../README.md) ? [Request lifecycles](request-lifecycle.md)

**Keep this snapshot offline and use synthetic records.** The following findings come from source inspection. Publication cleanup removed private material without attempting a production security retrofit.

## Before handling any real user data

| Finding | Consequence | Restoration priority |
|---|---|---|
| [Authenticated gateway](../backend/src/hero-generation/hero.gateway.ts) joins rooms but broadcasts results | Other clients could receive personal classification output | Scope emissions to verified owners and correlate events to requests. Test with two simultaneous users. |
| [Page transfer](../backend/src/page/services/page.service.ts) and [book deletion](../backend/src/book/services/book.service.ts) rely on supplied IDs | Authentication alone does not establish ownership of every record | Authorize all source and target records within the write transaction. |
| [Worker](../persona-engine/app/ml/commands.py) continues after an empty retrieval | Missing, unauthorized or content-free books can yield misleading writes | Reject unavailable books and empty text before inference. Recheck ownership when saving. |
| Public session IDs are client-generated and can be registered on delivery | Room membership is a weak identity boundary | Issue scoped server-side sessions and validate them before processing. |
| [Hero controller](../backend/src/hero-generation/hero-generation.controller.ts) exposes generic message publication | Application clients can influence internal messaging | Restrict publication to validated domain operations. |

Review token purpose validation, browser storage, socket query credentials, refresh concurrency, permissive CORS, remaining diagnostic logs and third-party data flows. Historical dependencies have not received a current security audit.

## Reliability and interpretation

- **Delivery.** A sequential listener, transient Pub/Sub messages and connection timing can lose requests or responses. Multiple subscribers can duplicate work. Define job identity, retries and idempotency before scaling.
- **Persistence.** Independent commits permit partial results. Reconcile [schema differences](data-model.md), enforce uniqueness and plan atomic writes.
- **Coverage.** Unordered concatenation and truncation can omit most of a book. Dream symbols are excluded. Evaluate ordered windows and aggregation with labeled data before making performance claims.
- **Resources.** All sixteen models can remain resident in each process. Measure latency and memory before increasing worker count.
- **Evidence.** The original checkpoints, training source and evaluation reports are unavailable. No accuracy, calibration, diagnosis or scientific validity is established.

## Snapshot boundaries

Private histories, deployment notes, inactive infrastructure examples, generated JavaScript, uploaded files, unreviewed artwork, screenshots and unrelated project content were excluded. Personal addresses and infrastructure identifiers were replaced with configuration or reserved domains. The publication copy also normalizes package names, corrects the Python manifest filename and removes selected sensitive logging. Historical interface names remain where the applications share a contract.
