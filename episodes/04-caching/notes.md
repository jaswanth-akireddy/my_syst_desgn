# 04 — Caching

## Why and where
- Caches speed up reads **and protect the database**. Hit ratio is the key number: 90% hits → 1/10 the DB reads; 95% → 80% hits **quadruples** DB load.
- Works because access is skewed: a small hot set serves most traffic. Doesn't help with uniform access, constantly changing data, or unique queries.
- Layers: client (HTTP cache) · CDN · gateway/proxy · in-process · distributed (Redis/Memcached) · DB buffer cache. Say which one.

## Patterns
| Pattern | How | Use when |
|---|---|---|
| Cache-aside | App checks cache → DB on miss → fill with TTL | Default |
| Read-through | Cache loads misses itself | Same, cleaner code |
| Write-through | Write cache + DB together | Must read fresh right after write |
| Write-around | Write DB, **delete** cache key | Common default with cache-aside |
| Write-behind | Write cache, flush DB later | Counters, view counts; can lose data |

- Cache: read-often, change-rarely, expensive, staleness-tolerant. Don't cache: balances, stock at checkout, huge objects.
- Keys include everything that changes the answer (user, language…). Versioned keys avoid races.

## Freshness
- Always set **TTLs with jitter**. Eviction: LRU (default), LFU (stable popularity). Redis: set an eviction policy like `allkeys-lru` (default is `noeviction`).
- **Invalidation:** update DB, then **delete** (not update) the key. Slow-reader race → TTL, delayed double delete, versions, **leases** (Facebook Memcache), or **CDC-driven** invalidation.
- Decide staleness per feature; give users **read-your-own-writes**.

## Failure modes
- **Stampede:** single-flight/locks, stale-while-revalidate, probabilistic early refresh (XFetch), background refresh, jittered TTLs.
- **Hot keys:** local in-process cache (seconds), replicated key copies, shard replicas, hot-key detection.
- **Cache down:** replicas + failover, circuit breakers/rate limits on DB, graceful degradation, warm-up for cold caches.
- **Penetration:** cache "not found" briefly, Bloom filter, rate limit.
- When Redis holds the only copy (sessions, counters, leaderboards), name the source of truth; RDB snapshots / AOF (≈1 s loss).

## Sizing
- 100M users × 1 KB profiles; ~20M daily active → ~20 GB (+overhead, headroom ≈ 40 GB).
- Precomputed feeds: 100M × 500 IDs × 8 B ≈ 400 GB → precompute only for recently active users.

## CDNs
- Pull (default) vs push (big planned releases). Purge is slow; prefer **fingerprinted URLs** with year-long TTLs, short TTL on HTML. **Signed URLs** for private content. Short TTLs on popular public API responses; edges also speed up handshakes.

## Interview template
What's cached · where · how filled · how kept fresh · what happens on failure (+ hit-ratio math).

## Read more
- Hello Interview — Caching; Redis deep dive
- Nishtala et al., "Scaling Memcache at Facebook" (NSDI 2013)
