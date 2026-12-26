# SignalDecay Documentation Index

- **ARCHITECTURE.md**: Modular separation between `connectors/`, `analytics/`, `intelligence/`, `evaluation/`, `api/`, and Next.js App Router pages.
- **METHODOLOGY.md**: Causal rolling Z-score (`shift(1)`), Robust MAD modified Z-score, Isolation Forest, CUSUM, SSE mean-shift, modular BOCPD interface, NetworkX association graphs, and transparent weighted risk scoring (45% deviation, 25% persistence, 20% co-movement, 10% confidence).
- **DATA_SOURCES.md**: World Bank Open Data API (no key), FRED API (requires `FRED_API_KEY`), GDELT DOC 2.0 (no key), Our World in Data (no key). Seeded demo observations are explicitly flagged with `is_demo_data=True`.
- **API_DOCUMENTATION.md**: Interactive OpenAPI docs served at `http://localhost:8000/docs`. Endpoints under `/api/v1`: `/health`, `/overview`, `/countries`, `/indicators`, `/observations`, `/anomalies`, `/signals`, `/news`, `/evaluation`, `/ingestion/status`, `/analytics/changepoints`, `/analytics/network`.
- **SETUP.md**: Run via `docker compose up --build` or locally with Python 3.12+ and Node 22+.
