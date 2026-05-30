# Architecture

Milestone 1 establishes the service boundary:

- FastAPI backend for APIs and orchestration
- Next.js frontend for interactive search
- PostgreSQL for metadata
- Qdrant for vectors
- Redis for queue/cache
- Local media directory with MinIO configured for future object storage
