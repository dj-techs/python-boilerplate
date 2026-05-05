---
name: api-design
description: Use when designing or reviewing FastAPI endpoints — covers status codes, error shapes, pagination, idempotency, versioning. Triggers when files under `src/app/api/` change or when asked to design an HTTP endpoint.
allowed-tools: Read, Edit, Glob, Grep
---

# API design skill

Apply when working under `src/app/api/`. The goal is consistent, predictable HTTP for clients and easy maintenance for us.

## Status codes (use the right one)

| Code | When                                                      |
| ---- | --------------------------------------------------------- |
| 200  | GET succeeded; PUT/PATCH/DELETE that returns a body       |
| 201  | POST that created a resource — include `Location` header  |
| 202  | Accepted for async processing — return a job/task ID      |
| 204  | DELETE or PUT with no body                                |
| 400  | Client sent garbage (malformed JSON, missing field)       |
| 401  | Unauthenticated — needs credentials                       |
| 403  | Authenticated but not allowed                             |
| 404  | Resource doesn't exist                                    |
| 409  | Conflict — duplicate, version mismatch, state transition  |
| 422  | Validation error — Pydantic raises this automatically     |
| 429  | Rate limited                                              |
| 500  | Our bug                                                   |
| 503  | Dependency down — db, redis, upstream service             |

Don't return 200 with `{"error": "..."}` in the body. The status code is the contract.

## Error shape

Return RFC 7807-ish problem details. The middleware in `app.core.middleware` does this for any domain exception raised below.

```json
{
  "type": "https://app.example.com/errors/conflict",
  "title": "Email already in use",
  "status": 409,
  "detail": "A user with email a@b.com already exists.",
  "instance": "/v1/users",
  "request_id": "01HXY..."
}
```

Never leak stack traces or internal paths in `detail` outside dev mode (`APP_DEBUG=true`).

## Pagination

Cursor-based for any list endpoint that can grow unbounded:

```http
GET /v1/users?limit=50&cursor=eyJpZCI6MTIzfQ
```

Response:

```json
{
  "data": [...],
  "next_cursor": "eyJpZCI6MTczfQ",
  "has_more": true
}
```

`limit` defaults to 50, max 200. Server enforces; don't trust the client.

Use offset pagination only for admin/internal endpoints where the dataset is bounded.

## Idempotency

Any non-GET endpoint that creates or transitions state must accept an `Idempotency-Key` header for clients that need at-least-once semantics. Store key + response in Redis with a 24h TTL; on a repeat, return the cached response.

Skip this on read-only and naturally-idempotent endpoints (`PUT /resources/{id}` already is).

## Request / response shapes

- Request body: a Pydantic model named `<Verb><Resource>Request` (e.g., `CreateUserRequest`).
- Response body: a Pydantic model named `<Resource>Response` (e.g., `UserResponse`).
- Never reuse the SQLAlchemy model as the response — they drift, and ORM-controlled fields leak.
- Date/time fields: ISO 8601 UTC with `Z` suffix. Always strings, never epoch ints in public APIs.

## Versioning

`/v1/...` for everything. When v2 ships:
- Both versions live in parallel until v1 is sunset.
- Deprecation: `Deprecation: true` and `Sunset: <RFC 1123 date>` headers on v1 responses.
- Don't mutate v1's response shape — even adding a field can break clients with strict schemas.

## Auth

- Bearer tokens in `Authorization: Bearer <token>`. JWT preferred for stateless services.
- Auth dependency lives in `app/api/deps.py`. Routers depend on it; routes don't re-implement it.
- 401 for missing/invalid credentials; 403 for valid credentials lacking scope.

## Rate limiting

Apply at the gateway (nginx, ALB, Cloudflare) for unauthenticated endpoints. For authenticated, use Redis + `app.core.middleware.RateLimitMiddleware` with a per-user window. Send `X-RateLimit-*` headers.

## OpenAPI

FastAPI generates `/docs` and `/redoc` automatically. Make them useful:
- Every endpoint has `summary` and `description`.
- Every Pydantic field has a `description` (and `examples`).
- Group endpoints with `tags=["users"]`.
- Mark deprecated endpoints with `deprecated=True`.

## What to flag in review

- A route handler doing business logic — push it to the service.
- Missing Pydantic types on request body or response.
- 200 status for a creation (should be 201).
- Catching all exceptions in a route — let the middleware translate domain exceptions.
- A new endpoint without a corresponding integration test.
- New field added to a response that lacks a default — clients pinned to old schemas will break.
