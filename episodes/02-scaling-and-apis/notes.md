# 02 — Scaling and APIs

## Scaling
- **Vertical** (bigger box): no code changes, machines are huge now, but there's a ceiling, it gets expensive, and it's a single point of failure.
- **Horizontal** (more boxes behind a load balancer): needs **stateless** app servers.
- Keeping servers stateless: sessions in Redis **or** signed tokens (JWT); files in object storage; local caches only as an optimization; scheduled jobs run once (separate worker or a lock).
- Tokens: fast, no lookup, hard to revoke → short-lived access token + revocable refresh token.
- The hard part is the **stateful** tier (DB, cache, queue). Say so.
- **Autoscaling:** scale on CPU / RPS / queue length / connections; ~60% target for headroom; cooldowns; pre-scale for known spikes; **connection pooling** so app servers don't swamp the DB; **drain** before removing.
- **Growth story:** 1 box → separate DB → LB + 2 stateless servers → cache + read replicas + CDN → queue + workers + autoscaling + monitoring → sharding, services, regions. Every box earns its place.
- **Monolith vs microservices:** monolith is simpler; split for different scaling needs, clear ownership, failure isolation. Costs: network calls, no cross-service transactions, tracing, service discovery. Don't overbuild.
- **API gateway:** single front door; auth, rate limiting, logging, routing. Keep it thin.

## APIs
- REST: plural nouns, HTTP verbs. `GET /posts/123`, `POST /posts`, `POST /posts/123/likes`.
- Idempotent: GET, PUT, DELETE. Not POST → idempotency keys for payments/bookings.
- Status codes: 200, 201, 204 · 400, 401 (who are you?), 403 (not allowed), 404, 409 (conflict, e.g. seat taken), 429 (rate limited) · 500, 503.
- **User comes from the token, never the body.**
- **Pagination:** offset (simple, jump to page; slow when deep, shifts when data changes) vs **cursor/keyset** (stable and fast; use for feeds).
- **Versioning:** adding is safe, removing or renaming breaks clients; `/v1`, `/v2`; run both during migration.
- **Auth:** authentication = who; authorization = what. OIDC for login, short-lived tokens, API keys for partners, mTLS between services. Gateway validates tokens; the owning service checks permissions.
- **Slow work:** `202 Accepted` + job ID + status endpoint, or push / webhook. Webhooks need retries, event IDs, and signatures.
- **Speed:** Cache-Control, ETags (304s and optimistic concurrency), fewer round trips (backend-for-frontend), compression.
- Common mistakes: spending too long, endpoints that don't match requirements, trusting the client, no pagination, needless detail.

## Practice answers
- URL shortener: `POST /urls` → 201 with code; `GET /{code}` → 302 (analytics) vs 301 (cacheable, less load).
- Ticketing: `POST /events/{id}/reservations` (hold seats, 409 if taken) → `POST /bookings` with reservation ID and idempotency key.

## Read more
- Hello Interview — API Design
- Alex Xu, *System Design Interview* vol. 1, ch. 1 "Scale from zero to millions of users"
