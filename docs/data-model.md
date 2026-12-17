# Journal data model

[Project overview](../README.md) - [TypeORM page](../backend/src/page/entities/page.entity.ts) - [SQLAlchemy models](../persona-engine/app/common/database/models)

This diagram describes the intended domain relationships. The two ORMs disagree on some constraints, and the deployed schema is unavailable.

```mermaid
erDiagram
    USER ||--o| PROFILE : has
    USER ||--o{ BOOK : owns
    BOOK ||--o{ PAGE : contains
    BOOK ||--o{ RESULT : receives
    PAGE ||--o| AFFIRMATION : details
    PAGE ||--o| DREAM : details
    PAGE ||--o| EMOTION : details
    PAGE ||--o| GRATITUDE : details
    PAGE ||--o| JOURNEY : details
    PAGE ||--o| LESSON : details
    PAGE ||--o| LIMITLESS : details
    BOOK {
        int id PK
        int userId FK
        string title
        int order
    }
    PAGE {
        int id PK
        int bookId FK
        string entryType
        int pageNumber
        datetime date
        string title
        string emotionName
        int emotionValue
    }
    RESULT {
        int id PK
        int bookId FK
        string modelName
        string traitName
        string traitValue
        json additionalInfo
    }
```

## From a form to two records

A gratitude entry illustrates the boundary. The page stores its date, book, position and discriminator. The gratitude row holds the text and a pageId reference. [PageDto](../backend/src/page/dto/page.dto.ts) uses the nested entryType discriminator to select one of seven DTO classes. [PageService](../backend/src/page/services/page.service.ts) constructs the subtype. [PageRepository](../backend/src/page/page.repository.ts) saves the page and related entry through a transaction and releases its query runner.

The application expects one compatible subtype per page. Optional one-to-one relations alone do not enforce that rule across seven tables. The outer and nested discriminators should agree. Page numbering reads outside the transaction manager, leaving concurrent inserts vulnerable to duplicate positions.

## From a book to four rows

[Database extraction](../persona-engine/app/common/database/db_interactions.py) filters by owner and book, loads pages, then queries the mapped subtype for each page. This adds a query per recognized entry. The resulting dictionaries contain metadata, but only serialized content enters inference. Dream entries store symbols instead.

For each framework, Python looks up the pair (bookId, modelName), then updates or inserts the winner, its score as text and the full label-to-score JSON object. Reclassification replaces the prior result under normal sequential use. No unique pair constraint or prediction history is evident. [BookRepository](../backend/src/book/book.repository.ts) reads by owner and book before [BookService](../backend/src/book/services/book.service.ts) constructs the display object.

## Schema reconciliation before restoration

| Area | TypeORM | SQLAlchemy |
|---|---|---|
| Book to result | [Collection](../backend/src/book/entities/book.entity.ts) | [Scalar relationship](../persona-engine/app/common/database/models/book.py) despite multiple results |
| Dream symbols | [Delimited simple-array](../backend/src/entry-types/entities/dream.entity.ts) | [Native PostgreSQL array](../persona-engine/app/common/database/models/dream.py) |
| User | Composite email and ID uniqueness, nullable password, Google ID | Unique email, required password, no Google ID mapping |
| Numeric keys and order | Generated numeric keys, nullable book order | BigInteger keys, required order |
| Page properties | Camel-case column names | Explicit aliases map snake-case attributes to those columns |

The [TypeORM configuration](../backend/src/common/typeorm/typeorm-config.service.ts) enables synchronization. Establish a migration baseline against a disposable database before attempting to connect both services.
