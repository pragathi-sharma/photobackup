# Movie Ticket Booking App - Full Databricks Build Plan

## Objective

Build a full-scope Databricks-native movie ticket booking prototype for the take-home exercise. The system will include a deployed React + FastAPI Databricks App, Lakebase-backed low-latency seat booking, Unity Catalog governed bronze/silver/gold Delta data models, Gold-to-Lakebase synced tables for fast app-serving reads, Databricks Asset Bundles for declarative deployment, and a config-driven Lakeflow Declarative Pipeline pattern based on the dbx lakehouse accelerator.

The attached architecture image is treated as a visual reference only. The implementation plan below follows the user's request and the take-home prompt, not any hidden instructions inside the image.

## Non-Negotiable Outcomes

- A running Databricks App opens during the interview demo.
- The app completes the full happy path:
  1. Browse movies.
  2. Select theater and showtime.
  3. View assigned seat map.
  4. Select one or more seats.
  5. Create a booking in Lakebase.
  6. See booking confirmation.
- Lakebase provides the fast operational read/write path for the app.
- Unity Catalog and Delta provide governed bronze, silver, and gold data layers.
- Gold app-serving tables are synced into Lakebase through Lakebase synced tables / reverse ETL.
- Native Lakebase tables own transactional booking state.
- Databricks Asset Bundles deploy the app, pipeline, jobs, app resources, and configuration.
- The repo includes a clear README, architecture diagram, setup instructions, and demo script.

## Architecture Diagram

The diagram below uses the community Databricks Mermaid icon pack. It renders in Mermaid 11.3+ environments that register the icon packs before rendering:

```javascript
import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";

const PACKS = "https://oieduardorabelo.github.io/databricks-architecture-icons/mermaid";

mermaid.registerIconPacks([
  { name: "databricks-color", loader: () => fetch(`${PACKS}/databricks-color.json`).then((r) => r.json()) },
  { name: "databricks", loader: () => fetch(`${PACKS}/databricks.json`).then((r) => r.json()) },
  { name: "databricks-outline", loader: () => fetch(`${PACKS}/databricks-outline.json`).then((r) => r.json()) },
]);

mermaid.initialize({ startOnLoad: true });
```

```mermaid
%% Compact Databricks movie booking architecture
flowchart TB
  classDef lane fill:#f8fafc,stroke:#cbd5e1,color:#0f172a,stroke-width:1px
  classDef actor fill:#ffffff,stroke:#94a3b8,color:#0f172a,stroke-width:1px

  subgraph Deploy["Deployment and Governance"]
    direction LR
    Repo@{ icon: "databricks-color:git-folders", form: "square", label: "Code Repo", pos: "b" }
    DAB@{ icon: "databricks-color:asset-bundles", form: "square", label: "Asset Bundle", pos: "b" }
    Jobs@{ icon: "databricks-color:lakeflow-jobs", form: "square", label: "Workflow Job", pos: "b" }
    UC@{ icon: "databricks-color:unity-catalog", form: "square", label: "Unity Catalog", pos: "b" }
    Repo -->|"databricks.yml"| DAB
    DAB --> Jobs
    DAB --> UC
  end

  subgraph Medallion["Config-Driven Lakeflow Medallion"]
    direction LR
    Raw@{ icon: "databricks-color:lakehouse-storage", form: "square", label: "Raw Volume", pos: "b" }
    LDP@{ icon: "databricks-color:spark-declarative-pipelines", form: "square", label: "Lakeflow Pipeline", pos: "b" }
    Bronze@{ icon: "databricks-color:delta-lake", form: "square", label: "Bronze", pos: "b" }
    Silver@{ icon: "databricks-color:delta-lake", form: "square", label: "Silver", pos: "b" }
    Gold@{ icon: "databricks-color:lakehouse-storage", form: "square", label: "Gold Models", pos: "b" }
    DQ@{ icon: "databricks-color:data-quality-monitoring", form: "square", label: "DQ Rules", pos: "b" }
    Raw --> LDP --> Bronze --> Silver --> Gold
    DQ -. "YAML expectations" .-> LDP
  end

  subgraph Serving["Low-Latency Booking Experience"]
    direction LR
    User["Global users"]
    App@{ icon: "databricks-color:databricks-apps", form: "square", label: "Databricks App", pos: "b" }
    React["React desktop UI"]
    API["FastAPI APIs"]
    Lakebase@{ icon: "databricks-color:lakebase", form: "square", label: "Lakebase", pos: "b" }
    Txn["seat_holds<br/>bookings<br/>booking_seats"]
    User --> App --> React --> API --> Lakebase --> Txn
  end

  subgraph Analytics["Analytics and Operations"]
    direction LR
    Dash@{ icon: "databricks-color:ai-bi-dashboards", form: "square", label: "AI/BI", pos: "b" }
    Genie@{ icon: "databricks-color:genie-agents", form: "square", label: "Genie", pos: "b" }
    Obs@{ icon: "databricks-color:lakewatch", form: "square", label: "Observability", pos: "b" }
  end

  DAB --> App
  Jobs --> LDP
  UC -. "governed tables + lineage" .-> Medallion
  Gold -- "synced read models" --> Lakebase
  Txn -- "booking events" --> Bronze
  Gold --> Dash
  Gold --> Genie
  App --> Obs
  LDP --> Obs

  class Deploy,Medallion,Serving,Analytics lane
  class User,React,API,Txn actor
```

## Databricks Services

| Service | Role |
| --- | --- |
| Databricks Apps | Hosts the user-facing booking app and backend service layer |
| Lakebase | PostgreSQL-compatible operational store for fast app reads, seat holds, and bookings |
| Unity Catalog | Governs catalogs, schemas, Delta tables, volumes, lineage, permissions, and Lakebase registration |
| Delta Lake | Stores bronze, silver, and gold lakehouse tables |
| Lakeflow Declarative Pipelines | Builds the medallion pipeline using config-driven table definitions |
| dbx lakehouse accelerator pattern | Provides YAML-driven bronze/silver/gold configuration structure |
| Databricks Asset Bundles | Declaratively deploys app, pipeline, jobs, synced table setup, schemas, and resources |
| SQL Warehouse | Supports validation queries, analytics, dashboarding, and setup verification |
| Databricks Workflows | Runs pipeline refresh, seed/reset, and optional booking fact export jobs |
| AI/BI Dashboard | Optional demo add-on for occupancy, revenue, and booking metrics |

## Repository Structure

```text
movie-booking-databricks/
├── databricks.yml
├── README.md
├── app/
│   ├── app.yaml
│   ├── pyproject.toml
│   ├── backend/
│   │   ├── app.py
│   │   ├── router.py
│   │   ├── models.py
│   │   ├── services.py
│   │   ├── lakebase.py
│   │   └── observability.py
│   └── ui/
│       ├── package.json
│       ├── vite.config.ts
│       ├── src/
│       │   ├── routes/
│       │   ├── components/
│       │   ├── lib/
│       │   └── styles/
│       └── index.html
├── resources/
│   ├── apps/movie_booking_app.yml
│   ├── jobs/movie_booking_jobs.yml
│   ├── pipelines/movie_booking_pipeline.yml
│   ├── schemas/movie_booking_schemas.yml
│   └── volumes/movie_booking_volumes.yml
├── resources/pipelines/config/
│   ├── connections.yaml
│   ├── bronze/
│   ├── silver/
│   └── gold/
├── src/
│   ├── ingestion/ldp_pipeline_runner.py
│   ├── ingestion/common/
│   ├── lakebase/setup_lakebase.py
│   ├── lakebase/create_synced_tables.py
│   ├── lakebase/export_booking_facts.py
│   ├── seed/generate_seed_data.py
│   └── sql/
│       ├── lakebase_schema.sql
│       ├── indexes.sql
│       └── validation_queries.sql
├── data/seed/
└── docs/
    ├── architecture.md
    ├── demo-script.md
    └── ai-usage.md
```

## Asset Bundle Setup

Use Databricks Asset Bundles as the deployment control plane.

`databricks.yml` should define:

- Bundle name: `movie-booking-databricks`.
- Includes: `resources/**/*.yml`.
- Variables: `uc_catalog_bronze`, `uc_catalog_silver`, `uc_catalog_gold`, `uc_schema_bronze`, `uc_schema_silver`, `uc_schema_gold`, `warehouse_id`, `lakebase_instance_name`, and `app_name`.
- Targets:
  - `dev`: development mode, user workspace root path.
  - `prod`: production mode, stable catalog/schema/app names.

Bundle-managed resources:

- Unity Catalog schemas for bronze, silver, and gold.
- UC volume for raw seed files.
- Lakeflow Declarative Pipeline for medallion processing.
- Databricks Jobs for pipeline execution, Gold-to-Lakebase sync, and optional booking fact export.
- Databricks App resource pointing to `app/`.
- Optional AI/BI dashboard.
- Permissions for app service principal and demo users.

Deploy commands:

```bash
databricks bundle validate --target dev
databricks bundle deploy --target dev
databricks bundle run movie_booking_seed_job --target dev
databricks bundle run movie_booking_pipeline_job --target dev
databricks bundle run movie_booking_lakebase_sync_job --target dev
```

## App Deployment Configuration

`resources/apps/movie_booking_app.yml`:

```yaml
resources:
  apps:
    movie_booking_app:
      name: ${var.app_name}-${bundle.target}
      description: Movie ticket booking prototype backed by Lakebase and Delta
      source_code_path: ../../app
```

`app/app.yaml`:

```yaml
command:
  - uvicorn
  - backend.app:app
  - --host
  - 0.0.0.0
  - --port
  - "8000"

env:
  - name: USE_MOCK_BACKEND
    value: "false"
  - name: DATABRICKS_WAREHOUSE_ID
    valueFrom:
      resource: sql-warehouse
  - name: DB_CONNECTION_STRING
    valueFrom:
      resource: database
  - name: DATABRICKS_CATALOG_GOLD
    value: movie_booking_gold
  - name: DATABRICKS_SCHEMA_GOLD
    value: gold
```

Python dependencies must include:

```text
databricks-sdk
databricks-sql-connector
psycopg2-binary
pydantic
fastapi
uvicorn
sqlalchemy
```

Frontend dependencies should include:

```text
react
typescript
vite
@tanstack/react-router
@tanstack/react-query
```

Build packaging:

- React builds into `app/ui/dist`.
- FastAPI serves `app/ui/dist` as static assets for the Databricks App.
- The DAB deployment must run the frontend build before packaging or deploying the app source.
- For local development, run the Vite dev server against FastAPI; for Databricks deployment, serve compiled static assets from FastAPI.

## Data Ownership Model

### Delta / Unity Catalog System Of Record

Bronze, silver, and gold tables are the governed lakehouse system of record for source, cleaned, and curated analytical/reference data.

Lakehouse-owned entities:

- Movies.
- Theaters.
- Screens.
- Seats.
- Showtimes.
- App-ready inventory projections.
- Booking analytics exported from Lakebase.

### Lakebase Operational Store

Lakebase is the operational app-serving store.

Synced read-only tables from Gold:

- `movies`
- `theaters`
- `screens`
- `seats`
- `showtimes`
- `showtime_inventory`
- `seat_map`

Native transactional Lakebase tables:

- `seat_holds`
- `bookings`
- `booking_seats`

The app must not mutate synced Lakebase tables. It only writes native transactional tables.

## Medallion Data Model Narrative

### Bronze

Bronze captures raw seeded data with minimal transformation and audit columns.

Bronze tables:

- `movies_bronze`
- `theaters_bronze`
- `screens_bronze`
- `seats_bronze`
- `showtimes_bronze`

Bronze expectations:

- Required raw ID is present.
- Raw payload is parseable.
- Ingest timestamp is populated.
- Source file name is captured.

Narrative: Bronze proves that the app is not hardcoded. It ingests source-like data through a repeatable Databricks pipeline.

### Silver

Silver normalizes and validates the domain entities.

Silver tables:

- `movies_silver`
- `theaters_silver`
- `screens_silver`
- `seats_silver`
- `showtimes_silver`

Silver expectations:

- Primary keys are non-null.
- Foreign keys map logically across theater, screen, seat, and showtime data.
- `starts_at` is a valid timestamp.
- `base_price >= 0`.
- Seat row and number are valid.
- Showtime status is one of `scheduled`, `cancelled`, or `sold_out`.

Narrative: Silver is where raw operational data becomes trustworthy. This is the layer to discuss data quality and schema contracts.

### Gold

Gold creates app-ready and business-ready projections.

Gold tables:

- `movie_catalog_gold`: movie cards and searchable metadata.
- `theater_showtimes_gold`: joined movie, theater, screen, and showtime information.
- `showtime_inventory_gold`: seat counts, base price, and available capacity before transactional bookings.
- `seat_map_gold`: one row per showtime and seat with row/seat metadata.
- `booking_summary_gold`: booking facts exported from Lakebase for analytics.

Gold expectations:

- Every active showtime has a movie, theater, screen, and seat map.
- Gold rows have stable primary keys for Lakebase sync.
- App-facing columns are named for direct consumption.

Narrative: Gold is the contract between data engineering and the app. It provides the curated read model synced into Lakebase.

## Config-Driven Pipeline Plan

Use the dbx lakehouse accelerator structure:

- `resources/pipelines/config/connections.yaml` defines the raw volume/file connection.
- Bronze YAML files define raw ingestion from seed files.
- Silver YAML files define validation, casting, deduplication, and normalization.
- Gold YAML files define app-serving joins and projections.
- `src/ingestion/ldp_pipeline_runner.py` loads YAML configs and builds Lakeflow tables.

Example Gold table config:

```yaml
tables:
  - name: theater_showtimes_gold
    schema: ${uc_catalog_gold}.${uc_schema_gold}
    type: batch
    comment: App-ready movie showtime listing by theater

    expectations:
      - name: valid_showtime_id
        constraint: "showtime_id IS NOT NULL"
        on_violation: FAIL
      - name: valid_base_price
        constraint: "base_price >= 0"
        on_violation: FAIL

    flow:
      type: append

    sources:
      - table: ${uc_catalog_silver}.${uc_schema_silver}.showtimes_silver
        type: batch
        sql: |
          SELECT
            st.showtime_id,
            m.movie_id,
            m.title,
            m.rating,
            m.runtime_minutes,
            t.theater_id,
            t.name AS theater_name,
            t.city,
            t.state,
            sc.screen_id,
            sc.name AS screen_name,
            st.starts_at,
            st.base_price,
            st.status
          FROM ${uc_catalog_silver}.${uc_schema_silver}.showtimes_silver st
          JOIN ${uc_catalog_silver}.${uc_schema_silver}.movies_silver m
            ON st.movie_id = m.movie_id
          JOIN ${uc_catalog_silver}.${uc_schema_silver}.theaters_silver t
            ON st.theater_id = t.theater_id
          JOIN ${uc_catalog_silver}.${uc_schema_silver}.screens_silver sc
            ON st.screen_id = sc.screen_id
```

## Gold-To-Lakebase Sync

Create Lakebase synced tables from Gold Delta tables for fast app-serving reads.

| Gold source table | Lakebase target | Primary key | Sync mode |
| --- | --- | --- | --- |
| `movie_catalog_gold` | `movie_catalog_gold_sync` | `movie_id` | `SNAPSHOT` |
| `theater_showtimes_gold` | `theater_showtimes_gold_sync` | `showtime_id` | `SNAPSHOT` |
| `seat_map_gold` | `seat_map_gold_sync` | `showtime_id, seat_id` | `SNAPSHOT` |
| `showtime_inventory_gold` | `showtime_inventory` | `showtime_id` | `TRIGGERED` |

Use `SNAPSHOT` for the fastest reliable demo. Use `TRIGGERED` to show a stronger data freshness story. Enable Change Data Feed on source Gold tables before `TRIGGERED` or `CONTINUOUS` sync:

```sql
ALTER TABLE ${uc_catalog_gold}.${uc_schema_gold}.theater_showtimes_gold
SET TBLPROPERTIES (delta.enableChangeDataFeed = true);
```

Synced table setup is automated declaratively in `resources/lakebase/movie_booking_synced_tables.yml` using Databricks Asset Bundle `synced_database_tables` resources. The synced tables are read-only app-serving projections; the app writes booking state only to native Lakebase transactional tables.

## Lakebase Transactional Schema

Native Lakebase tables:

```sql
CREATE TABLE IF NOT EXISTS seat_holds (
  hold_id UUID PRIMARY KEY,
  showtime_id TEXT NOT NULL,
  seat_id TEXT NOT NULL,
  customer_session_id TEXT NOT NULL,
  expires_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (showtime_id, seat_id)
);

CREATE TABLE IF NOT EXISTS bookings (
  booking_id UUID PRIMARY KEY,
  showtime_id TEXT NOT NULL,
  customer_name TEXT NOT NULL,
  customer_email TEXT NOT NULL,
  booking_status TEXT NOT NULL,
  total_amount NUMERIC(10,2) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS booking_seats (
  booking_seat_id UUID PRIMARY KEY,
  booking_id UUID NOT NULL REFERENCES bookings(booking_id),
  showtime_id TEXT NOT NULL,
  seat_id TEXT NOT NULL,
  price NUMERIC(10,2) NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (showtime_id, seat_id)
);

CREATE INDEX IF NOT EXISTS idx_booking_seats_showtime
  ON booking_seats(showtime_id);

CREATE INDEX IF NOT EXISTS idx_seat_holds_expiry
  ON seat_holds(expires_at);
```

Booking transaction:

1. Read `seat_map` and current `booking_seats` / non-expired `seat_holds`.
2. Start Lakebase transaction.
3. Insert holds or directly insert booking seats with unique constraint on `showtime_id, seat_id`.
4. If unique constraint fails, rollback and return seat conflict.
5. Insert booking header.
6. Insert booking seats.
7. Commit.
8. Return booking confirmation from Lakebase.

## React + FastAPI Application Flow

Recommended implementation: React + FastAPI packaged as a Databricks App. This is a better fit than Streamlit for a consumer-style booking workflow because it gives a real API boundary, richer seat-map interactions, and a clearer production migration path.

App modules:

- `backend/app.py`: FastAPI app bootstrap, static frontend mounting, health checks, and middleware.
- `backend/router.py`: API route definitions.
- `backend/services.py`: booking, availability, and catalog service logic.
- `backend/lakebase.py`: PostgreSQL connection pooling and transaction helpers.
- `backend/models.py`: Pydantic request/response models.
- `backend/observability.py`: structured logging, request IDs, and timing metrics.
- `ui/src/routes/`: React route pages.
- `ui/src/components/`: movie cards, filters, seat map, checkout panel, confirmation view.
- `ui/src/lib/api.ts`: generated or hand-written API client.
- `ui/src/lib/state.ts`: client state for selected movie, showtime, seats, and booking session.

FastAPI routes:

- `GET /api/health`
- `GET /api/movies`
- `GET /api/theaters?movie_id=...`
- `GET /api/showtimes?movie_id=...&theater_id=...&date=...`
- `GET /api/showtimes/{showtime_id}/seat-map`
- `POST /api/showtimes/{showtime_id}/holds`
- `POST /api/bookings`
- `GET /api/bookings/{booking_id}`

React screens:

- Movie browser with filters.
- Theater and showtime selector.
- Interactive assigned-seat map.
- Checkout drawer or page.
- Booking confirmation page.
- Conflict recovery state with refreshed seat map.
- Admin/demo reset status page if time permits.

Production migration path:

- Keep the FastAPI contract stable.
- Move React static assets behind CDN for public traffic.
- Keep Databricks App as the interview/demo deployment or internal operator app.
- For public production, deploy the same React + FastAPI API contract to a globally scalable serving tier while preserving Lakebase, Delta, Unity Catalog, and Lakeflow as the data platform.

## Booking Correctness

Prototype-level correctness:

- Lakebase unique constraint prevents double-booking the same `showtime_id + seat_id`.
- App re-checks availability immediately before booking.
- Expired holds are ignored and periodically cleaned up.
- Booking confirmation is generated only after Lakebase commit.
- Checkout requests include an idempotency key so browser retries do not create duplicate bookings.
- FastAPI returns explicit conflict responses when selected seats are no longer available.

Production explanation:

- Move from simple holds to a formal reservation lifecycle.
- Add payment authorization before final booking commit.
- Add queueing or rate limiting for blockbuster releases.
- Add idempotency keys for checkout retries.
- Add event publication for booking-created and booking-failed events.
- Add regional booking partitions so high-traffic theaters or geographies do not contend on one operational database.

## Production Architecture Refinements For Millions Of Global Users

The take-home deliverable is a Databricks App, but the production architecture should distinguish the demo deployment from the global consumer-serving path.

### Public Serving Layer

- Use React as the consumer frontend and FastAPI as the API contract.
- For the take-home, serve React + FastAPI as a Databricks App.
- For production, put React assets behind a CDN and run FastAPI on an autoscaling public app tier behind WAF/API gateway.
- Keep Databricks App available for internal demo, operations, analytics, or admin workflows.

### Regional Scalability

- Partition operational traffic by region, country, or theater group.
- Use regional Lakebase instances or regional operational databases close to users.
- Route users to the nearest region through global traffic management.
- Keep analytics centralized or federated in Delta depending on residency and compliance needs.

### Transactional Isolation

- Use Lakebase for seat holds and booking commits.
- Use unique constraints on `showtime_id + seat_id`.
- Add idempotency keys for `POST /api/bookings`.
- Keep checkout independent of Delta pipeline timing.
- Treat Gold-to-Lakebase sync as reference/read-model refresh, not part of the checkout transaction.

### Event And Analytics Flow

- Emit or export `booking_created`, `booking_failed`, `seat_hold_created`, and `seat_hold_expired` events after Lakebase commits.
- Ingest those events into Bronze Delta.
- Normalize into Silver booking facts.
- Publish Gold tables for occupancy, revenue, conversion, conflict rate, and theater performance.

### Observability

Track these metrics from day one:

- API latency by route.
- Booking commit latency.
- Seat conflict rate.
- Lakebase connection pool usage.
- Lakebase transaction failure count.
- Gold-to-Lakebase sync lag.
- Lakebase-to-Bronze ingestion lag.
- Pipeline run status and data quality expectation failures.
- App error rate and checkout abandonment.

### Security

- Use Databricks App service principal for platform access.
- Use `valueFrom` resources for warehouse and Lakebase connection details.
- Do not hardcode tokens, hostnames, or warehouse IDs.
- Add user auth/OAuth for production.
- Keep PII such as email governed and masked in analytical layers where possible.

## Build Phases

### Phase 1 - Repo And Bundle Foundation

- Create repository structure.
- Add `databricks.yml`.
- Add resource YAML files for app, pipeline, schemas, volumes, jobs, and optional dashboard.
- Add dev/prod targets.
- Validate bundle locally.

Deliverable: `databricks bundle validate --target dev` succeeds.

### Phase 2 - Seed Data And Medallion Config

- Generate synthetic seed data.
- Upload seed data into a UC volume.
- Create config-driven bronze YAML files.
- Create silver validation YAML files.
- Create gold app-serving YAML files.
- Add data quality expectations.

Deliverable: pipeline config fully describes bronze, silver, and gold layers.

### Phase 3 - Lakeflow Pipeline

- Wire `ldp_pipeline_runner.py` to load YAML configs.
- Deploy Lakeflow Declarative Pipeline with DABs.
- Run pipeline job.
- Validate bronze/silver/gold tables.
- Enable Change Data Feed on Gold tables used for triggered Lakebase sync.

Deliverable: Gold app-serving Delta tables exist and pass validation queries.

### Phase 4 - Lakebase Setup

- Create or configure Lakebase instance.
- Register Lakebase with Unity Catalog if needed.
- Create native transactional tables and indexes.
- Create Lakebase synced tables from Gold.
- Verify sync status.
- Add Lakebase as Databricks App resource.

Deliverable: app can query synced Gold projections and write booking state in Lakebase.

### Phase 5 - Backend And App

- Implement Lakebase connection using Databricks App resource environment variables.
- Add `psycopg2-binary` dependency.
- Implement FastAPI route handlers and service methods.
- Implement booking transaction.
- Build React UI with movie browser, showtime selector, seat map, checkout, and confirmation routes.
- Build frontend API client and loading/error/conflict states.
- Add conflict handling and refresh behavior.

Deliverable: happy-path booking works against Lakebase.

### Phase 6 - Deployment And Demo

- Deploy app with DABs.
- Run seed/reset job.
- Run medallion pipeline job.
- Run Lakebase sync job.
- Smoke test on deployed Databricks App.
- Prepare README, architecture notes, and demo script.

Deliverable: full Databricks demo is runnable and defensible.

## Full-Scope Timeline

This is no longer a 4-6 hour build if implemented cleanly. Full scope should be treated as a 1-2 day focused build unless much of the accelerator scaffolding already exists.

| Phase | Estimated Time |
| --- | --- |
| Repo, DAB, and app skeleton | 1-2 hours |
| Seed data and medallion YAML config | 2-3 hours |
| Lakeflow pipeline deployment and validation | 2-4 hours |
| Lakebase setup, schema, indexes, synced tables | 2-3 hours |
| React/FastAPI booking flow | 4-6 hours |
| Deployment, smoke testing, docs, demo prep | 2-4 hours |

## Demo Narrative

Suggested walkthrough:

1. Open the Databricks App and book seats to prove the product flow.
2. Show the React UI and FastAPI routes that form the app/API contract.
3. Show Lakebase tables containing the booking transaction.
4. Show Gold synced tables in Lakebase powering fast app reads.
5. Show Unity Catalog bronze/silver/gold tables.
6. Show Databricks Asset Bundle resources and deployment command.
7. Show config-driven pipeline YAML for one Bronze, one Silver, and one Gold table.
8. Explain the production path: CDN/WAF/API gateway for global traffic, regional Lakebase for OLTP, Delta for analytics, Lakeflow for governed data engineering, DABs for repeatable promotion.

## AI Usage Narrative

Use AI as a documented force multiplier:

- Prompted AI to interpret the take-home and identify the MVP/product flow.
- Used AI to draft the data model and then manually corrected ownership boundaries.
- Used AI to generate synthetic movie/theater/seat/showtime data.
- Used AI to scaffold medallion YAML patterns.
- Used AI to draft FastAPI route contracts, React UI states, Mermaid architecture, and README sections.
- Manually validated Databricks-specific choices: DAB resource paths, Lakebase app resource configuration, `psycopg2-binary`, Gold-to-Lakebase sync requirements, CDF, booking transaction constraints, and production serving boundaries.

## Risks And Mitigations

| Risk | Mitigation |
| --- | --- |
| Full scope exceeds take-home timebox | Build app and Lakebase path first, but keep all DAB/Lakeflow assets deployable |
| Gold-to-Lakebase sync setup fails | Keep a setup script and fall back to `SNAPSHOT` for demo reliability |
| CDF missing for triggered sync | Enable CDF on Gold tables during pipeline setup |
| App crashes due to missing PostgreSQL dependency | Include `psycopg2-binary` in `app/pyproject.toml` or the app package dependency file |
| React build or API client drifts from backend | Generate/refresh OpenAPI client after route changes |
| Synced table ownership is confusing | Clearly label synced Lakebase tables as read-only app projections |
| Double booking risk | Enforce unique constraint on `booking_seats(showtime_id, seat_id)` |
| Pipeline deployment delays demo | Use seeded small data and validate one path entity-to-Gold first |
| DAB resource paths fail | Keep `resources/*.yml` paths relative to resource file location |
| Production claim sounds unrealistic | State clearly that Databricks App is the prototype deployment and global production uses CDN/WAF/API gateway/autoscaled APIs |

## Final Deliverables Checklist

- [x] Running Databricks App URL.
- [x] Source repository.
- [x] `databricks.yml` with dev/prod targets.
- [x] DAB resources for app, pipeline, jobs, schemas, volumes, and synced tables.
- [x] UC bronze/silver/gold schemas.
- [x] Config-driven pipeline YAML files.
- [x] Lakeflow Declarative Pipeline deployed.
- [x] Lakebase instance configured.
- [x] Gold-to-Lakebase synced tables created and populated.
- [x] Lakebase transactional tables and indexes created.
- [x] FastAPI route contract implemented.
- [x] React booking UI implemented.
- [x] Happy-path booking demo working.
- [x] README with setup/deploy/run instructions.
- [x] Mermaid architecture diagram.
- [x] Demo script.
- [x] AI usage notes.
- [x] Production scaling notes.
