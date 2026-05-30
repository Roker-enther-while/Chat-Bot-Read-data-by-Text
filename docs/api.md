# API

## GET /api/v1/health

Returns service health for PostgreSQL, Qdrant, Redis, and storage.

```json
{
  "status": "ok",
  "services": {
    "postgres": "ok",
    "qdrant": "ok",
    "redis": "ok",
    "storage": "ok"
  }
}
```

If a dependency is unavailable and `HEALTH_FAIL_ON_DEPENDENCY_ERROR=false`, the endpoint returns HTTP 200 with `status: "degraded"` and the service value set to an explicit `unavailable: <ErrorType>` string. In Docker, `HEALTH_FAIL_ON_DEPENDENCY_ERROR=true` makes container health fail until dependencies are ready.
