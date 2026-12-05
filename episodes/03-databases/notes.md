# 03 — Databases

## Modeling
- Start from core entities and relationships. **Normalize** first (each fact once); **denormalize** hot read paths on purpose (e.g. like count on a post) and say why.
- Files go to object storage; the DB keeps the key/URL.
- Schema changes without downtime: **expand → dual-write → backfill (throttled) → switch reads → contract**. Build big indexes concurrently.

## Families
| Family | Examples | Best for | Watch out for |
|---|---|---|---|
| Relational | Postgres, MySQL | Default: transactions, joins, constraints, flexible queries | Scaling writes past one primary |
| Distributed SQL | Spanner, CockroachDB, YugabyteDB | Strong consistency at global scale | Write latency, complexity |
| Key-value | Redis, DynamoDB | Lookups by key: sessions, carts, caches | No ad-hoc queries |
| Document | MongoDB | Self-contained, variable-shaped records | Weak cross-document joins |
| Wide-column | Cassandra, ScyllaDB | Huge write volume, known queries (chat, metrics) | Model per query, no joins, hot partitions |
| Graph | Neo4j | Deep relationship traversals | Rarely needed in interviews |
| Specialists | Elasticsearch, ClickHouse/BigQuery, TimescaleDB, vector DBs | Search, analytics, time series, similarity | Usually copies next to the source of truth |

**Choosing:** access patterns · consistency needs · write scale · data shape. Default: "Postgres, because transactions + flexible queries, and our write rate fits one primary." Reasons beat brand names.

**DynamoDB/Cassandra:** list queries first; partition key + sort/clustering key per query (chat: partition = conversation, sort = time). Many distinct, evenly-hit keys.

## Storage engines
- **B-tree:** sorted pages, few levels, in-place updates → balanced, great for general OLTP (Postgres, MySQL).
- **LSM tree:** memtable + log → immutable sorted files → compaction; Bloom filters skip files → fast writes, costlier reads (Cassandra, RocksDB).

## Indexes
- Speed reads, slow writes, use storage. Index what you query.
- B-tree default (equality, ranges, sorting); hash = equality only.
- **Composite** + **leftmost prefix** rule (phone book: last name, then first). **Covering** index = answer from the index alone.
- **Inverted index** for text (Elasticsearch), fed by **CDC**, eventually consistent.
- **Geo:** geohash, quadtree, R-tree / PostGIS, Redis GEO.

## Transactions and isolation
- ACID: atomic, consistent, isolated, durable.
- Anomalies: dirty read · non-repeatable read · **lost update** (read-modify-write) · **write skew** (both check, both insert → double booking).
- Levels: read committed (**Postgres default**) · snapshot / repeatable read · serializable (Postgres SSI aborts conflicts; retry).
- Fixes: atomic updates (`SET likes = likes + 1`) · pessimistic locks (`SELECT … FOR UPDATE`, watch deadlocks) · optimistic versions (`WHERE version = 5`) · **constraints** (unique event+seat, exclusion constraints for time ranges).

## Worked example: food delivery
Postgres for orders/payments (≈50 orders/s avg) with indexes on (customer_id, created_at) and (restaurant_id, status) · menus as cached documents · Elasticsearch for search + geo · Redis GEO for partner locations (≈20k writes/s) · Kafka → warehouse for history · SSE for live status.

## Read more
- Kleppmann & Riccomini, *DDIA* 2nd ed. — chapters on data models, storage and retrieval, transactions
- Hello Interview — Data Modeling, Database Indexing
- Use The Index, Luke (use-the-index-luke.com) — indexing explained well
