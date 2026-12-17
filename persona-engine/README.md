# Persona engine

[System overview](../README.md) ? [Model methodology](../docs/machine-learning.md) ? [Configuration](../docs/development.md)

[FastAPI lifespan](app/main.py) starts the [Redis listener](app/messaging/redis_bus.py). Classification requests arrive over Pub/Sub. A successful HTTP ping only demonstrates that the web process can respond.

[Commands](app/ml/commands.py) distinguish guest text from authenticated book requests. The latter use [SQLAlchemy](app/common/database/db_interactions.py) to assemble pages and write score distributions. Four wrappers delegate to [one PyTorch implementation](app/ml/voting_systems/common.py). The [publisher](app/messaging/publisher.py) returns guest winners or a book completion notification.

The sixteen expected checkpoint directories are listed in the commands module. Weights, tokenizer artifacts, corpora and training code are excluded. A valid database URI is required when the application imports its settings.
