# Architecture and ownership

[Project overview](../README.md) ? [Request sequences](request-lifecycle.md)

The service boundary follows the work. NestJS owns journal operations and the client-facing contract. Python owns model execution. Both know the PostgreSQL schema, so changes to physical column names and relationships require coordination.

| Boundary | The implementation |
|---|---|
| Browser to application | [Angular providers](../frontend/src/app/app.config.ts) register feature stores and effects. [Routes](../frontend/src/app/app.routes.ts) load components, guard protected views and resolve data. |
| HTTP to domain | [Nest bootstrap](../backend/src/main.ts) installs validation, an exception filter, a 50-second HTTP timeout and Swagger. Controllers delegate to services and repositories. |
| Application to worker | [HeroGenerationService](../backend/src/hero-generation/services/hero-generation.service.ts) publishes JSON. The [subscriber](../backend/src/hero-generation/services/pub-sub.service.ts) uses a separate Redis connection for completion messages. |
| Process to inference | [FastAPI lifespan](../persona-engine/app/main.py) starts a [listener thread](../persona-engine/app/messaging/redis_bus.py). The worker processes messages sequentially. The HTTP root and ping routes do not exercise the models. |
| Inference to presentation | Python persists book scores or publishes guest winners. NestJS resolves display names and descriptions before emitting results. |

## Identity and control

The [authentication service](../backend/src/auth-service/authentication.service.ts) signs access and refresh JWTs. A refresh identifier is stored under a user-specific Redis key, checked and invalidated during rotation. The observed lifetimes are one hour for access and one day for refresh. One stored identifier per user limits simultaneous sessions.

The [authentication guard](../backend/src/auth-core/guards/authentication.guard.ts) defaults to bearer authentication. Explicitly public routes bypass it. The [Angular interceptor](../frontend/src/app/auth/interceptors/auth.interceptor.ts) attaches a bearer token and attempts refresh. Browser route guards control navigation. Resource ownership still needs enforcement at each write and delivery boundary.

## Two independent kinds of AI

The inference worker uses local checkpoints. It has no role in calling OpenAI. The [chat client](../frontend/src/app/hero/services/chat.service.ts) sends the current prompt to an authenticated or public HTTP route. [OpenAiService](../backend/src/hero-generation/services/open-ai.service.ts) combines it with configured system text. The UI displays a conversation, but this call does not automatically attach earlier turns or fetch stored scores.

Other integrations cover Google identity verification, Puppeteer image rendering, S3 storage and SES email. These paths require separate configuration.

## Trade-offs

Publishing identifiers reduces diary text in authenticated Redis messages. It also gives the worker database access and couples two ORMs to one schema. Pub/Sub keeps completion asynchronous, but a disconnected subscriber misses events. The HTTP timeout ends with the HTTP exchange and cannot bound background work. See [operational limitations](limitations.md).
