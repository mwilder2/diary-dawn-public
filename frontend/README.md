# Angular client

[System overview](../README.md) ? [Development requirements](../docs/development.md)

[Browser bootstrap](src/main.ts) and [server bootstrap](src/main.server.ts) share the Angular application. [Express](server.ts) hosts the SSR path. [Providers](src/app/app.config.ts) register NgRx state for auth, book, page, user, profile and hero features.

- Follow the [routes](src/app/app.routes.ts) to see lazy components, guards and resolvers.
- Compare [page selectors](src/app/page/store/page.selectors.ts) with [entry-type charts](src/app/book/components/book-chart/book-chart.component.ts). Counts and percentages come from structured records.
- Trace [generation effects](src/app/hero/store/hero.effects.ts) and the [authenticated socket listener](src/app/hero/services/gateway.service.ts). The HTTP response initiates work and the event updates the store.

The UI uses ?hero? and ?superpower? for display descriptions. These are experimental labels. Historical screenshots, live endpoints and unrelated portfolio pages are excluded.
