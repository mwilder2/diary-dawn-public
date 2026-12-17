# Development and artifact requirements

[Overview](../README.md) - [Known limitations](limitations.md)

This is a source review guide. No dependency installation, build, migration, model inference or live deployment was validated for this snapshot. Use isolated, disposable resources and synthetic data only. Never start TypeORM against an existing database with synchronization enabled.

## Components

| Directory | Recorded versions | Historical entry points |
|---|---|---|
| frontend | Angular 17.3.8, NgRx 17.2.0, TypeScript 5.4.5, Node 18 image | npm start for development, npm run build for Angular SSR |
| backend | NestJS 10.3.8, TypeORM 0.3.20, ioredis 5.4.1, Node 18.16.0 image | npm run build and npm run start:dev |
| persona-engine | Python 3.10 image, FastAPI 0.116.1, SQLAlchemy 2.0.43, Transformers 4.55.1, PyTorch 2.5.1+cu121 | uvicorn app.main:app from the service directory |

The two Node projects each have their own package-lock.json. Install their locked dependencies separately with npm ci in an isolated environment if restoring the project. Review historical dependencies before executing install scripts. The Python [Dockerfile](../persona-engine/Dockerfile) specifies the CUDA wheel index for the [pinned requirements](../persona-engine/requirements.txt). CPU selection in source does not guarantee compatibility with the GPU image or Compose reservation.

## Configuration map

1. **Storage.** [Development Compose](../persona-engine/docker-compose.dev.yml) defines PostgreSQL 15 and Redis 7 on loopback ports 5432 and 6379. Provide POSTGRES_PASSWORD locally. The backend Redis-only Compose file competes for the same port. Use one shared Redis instance.
2. **Application.** Use [backend/.env.example](../backend/.env.example) as the template for backend/src/common/envs/.env.development. The [environment helper](../backend/src/common/helpers/env.helper.ts) requires the physical file, with a suffix determined by NODE_ENV. Supply database details and distinct, private signing secrets. The API defaults to port 3000. The Docker context excludes private environment files, so a container needs the matching configuration mounted at runtime.
3. **Worker.** Use [persona-engine/.env.example](../persona-engine/.env.example) as a template for persona-engine/.env. Set SQLALCHEMY_DATABASE_URI to a complete PostgreSQL URI for the same database as NestJS. Encode reserved characters in credentials. Host processes use loopback, while the Python Compose network uses db and redis. TESTING only affects logging here. It does not simulate inference.
4. **Checkpoints.** [Full Python Compose](../persona-engine/docker-compose.full.yml) starts the API, database and Redis, requests NVIDIA resources and mounts models/classifiers. It does not start Angular or NestJS. The host directory is intentionally excluded. See [model layout](machine-learning.md).
5. **Browser.** The development environment points at localhost. The production environment uses a deliberately invalid domain. Restore a controlled routing configuration before testing SSR, HTTP and both socket paths.
6. **Optional workflows.** Google credentials support identity verification. AWS credentials, region, sender address, storage bucket and two image URLs support email and rendering. OpenAI requires a key and system prompt. Availability of the historical model identifier is unverified. Keep secrets out of Angular bundles.

## Verification opportunities

The backend Jest files exercise scaffold greeting behavior and have drifted from module registration and constructor dependencies. The Angular project retains Karma tooling. No substantive Python test suite accompanies the worker.

Useful isolated checks include validating nested DTOs, normalizing synthetic text, averaging fabricated probability tensors, comparing label dictionaries, exercising NgRx selectors with fixed dates and simulating completion messages. A later integration suite should use disposable PostgreSQL and Redis and explicitly check cross-user isolation.
