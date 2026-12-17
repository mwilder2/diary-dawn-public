# NestJS application server

[System overview](../README.md) ? [Configuration](../docs/development.md) ? [Privacy limitations](../docs/limitations.md)

[Bootstrap](src/main.ts) configures validation, request timeouts, error handling and Swagger. [AuthCoreModule](src/auth-core/auth-core.module.ts) registers the global guard. Journal services use TypeORM repositories and specialized DTOs.

| Workflow | Trace |
|---|---|
| Persist an entry | [DTO](src/page/dto/page.dto.ts) ? [service](src/page/services/page.service.ts) ? [repository](src/page/page.repository.ts) |
| Request classification | [Controller](src/hero-generation/hero-generation.controller.ts) ? [publisher](src/hero-generation/services/hero-generation.service.ts) |
| Present a result | [Subscription](src/hero-generation/services/pub-sub.service.ts) ? [dictionary lookup](src/book/services/book.service.ts) ? [gateway](src/hero-generation/hero.gateway.ts) |
| Chat | [OpenAI adapter](src/hero-generation/services/open-ai.service.ts) |

Use a disposable database only. Automatic synchronization is enabled and authenticated result isolation is incomplete.
