# Request lifecycles

[Architecture](architecture.md) ? [Channel constants](../persona-engine/app/messaging/topics.py) ? [Publisher](../persona-engine/app/messaging/publisher.py)

## Guest text

```mermaid
sequenceDiagram
    participant A as Angular
    participant N as NestJS
    participant R as Redis
    participant P as Python
    A->>N: Connect /public with sessionId
    A->>N: POST /api/auth/public-hero
    N->>R: generate-hero-channel (text, sessionId)
    N-->>A: HTTP 202 accepted
    R->>P: Deliver text and sessionId
    P->>P: Normalize and run four ensembles
    P->>R: public-hero-completion-channel
    R->>N: sessionId and results array
    N->>N: Look up descriptions
    N-->>A: public-hero event to session room
```

[DiscoveryService](../frontend/src/app/hero/services/discovery.service.ts) uses [HeroService](../frontend/src/app/hero/services/hero.service.ts) to submit the text. The [controller](../backend/src/auth-service/authentication.controller.ts) initiates publication without waiting for confirmation. Each returned item contains modelName, traitName and traitValue, with the score formatted as a four-decimal string. The worker skips result persistence on this path.

Session IDs identify rooms, not individual requests. The ID is client-generated. Connection readiness and nonempty text are not consistently enforced. The unused triggerPublicAnalysis helper targets a chat route and differs from the active path.

## Signed-in book

```mermaid
sequenceDiagram
    participant A as Angular
    participant N as NestJS
    participant R as Redis
    participant P as Python
    participant D as PostgreSQL
    A->>N: POST /api/hero/generate-hero/:bookId
    N->>N: Verify JWT and parse bookId
    N->>R: generate-hero-channel (userId, bookId)
    N-->>A: Initiation response
    R->>P: Deliver identifiers
    P->>D: Query book by owner and ID, then entries
    D-->>P: Page and subtype records
    loop Each framework
        P->>P: Average four distributions
        P->>D: Insert or update result and commit
    end
    P->>R: flask-completion-channel (userId, bookId)
    R->>N: Completion identifiers
    N->>D: Select results by user and book
    D-->>N: Result rows
    N-->>A: hero event broadcast on authenticated gateway
```

The [resolver](../frontend/src/app/hero/resolves/hero.resolve.ts) dispatches generation and waits for loading to begin. The component connects to /auth separately. The [gateway](../backend/src/hero-generation/hero.gateway.ts) joins a user room but emits to the entire server. The [client](../frontend/src/app/hero/services/gateway.service.ts) accepts the event into NgRx without checking a job ID. A separate GET /api/hero/hero/:bookId can retrieve persisted results.

## Failure behavior

A malformed message shape can produce a flask-nest-error-channel notification. No matching active NestJS subscriber was found. Other exceptions are often logged locally. Neither path supplies a durable job record, retries or an acknowledgement of successful presentation. Historical Flask channel names remain part of the FastAPI worker contract.
