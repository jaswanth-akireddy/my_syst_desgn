# 05 — Scaling data

**Replication = copies, sharding = pieces.** Replicas scale reads, availability, durability, latency. Only sharding scales **writes and storage**.

## Replication
- **Leader–follower:** writes to the leader; changes shipped via the log (WAL / logical replication, which also powers CDC).
- **Sync** (no loss, slower, stalls if a follower is down) vs **async** (fast, can lose recent writes on failover) → **semi-sync**: ≥1 synchronous standby in another AZ.
- **Lag anomalies** and fixes:
  - Read-your-writes → read the user's own data from the leader for a few seconds, or wait for the replica to reach the write's log position.
  - Monotonic reads → pin each user to one replica.
  - Consistent prefix → keep related writes in one partition, ordered.
- **Failover:** detect (timeouts: false alarms vs downtime) → elect (most up-to-date, via consensus) → reconfigure. Risks: **split brain** (prevent with **fencing tokens**/epochs, STONITH), lost async writes.
- **Multi-leader:** per-region writes, offline apps. Cost: conflicts → last-write-wins (lossy), merge, **CRDTs**, or avoid by giving each record a home region.
- **Leaderless (Dynamo, Cassandra):** N replicas, write to W, read R, **W + R > N** for overlap (N=3, W=R=2). Self-healing: read repair, hinted handoff, anti-entropy (Merkle trees).

## Sharding
- Shard when data, write rate (~>10k writes/s on one relational leader) or working set outgrow one box. Reads-only problem → replicas + cache.
- Costs: cross-shard queries and transactions, global constraints, operations.
- **Range** (range scans; hot spots) · **Hash** (even load; no range scans) · **Directory** (flexible; lookup cost; great for tenants) · **Geographic** (latency, residency).
- **Shard key:** high cardinality, even load, **query locality**. Good: user_id, conversation_id, tenant_id. Bad: timestamp, sender_id for conversations, country, booleans, random values.
- **Hot keys:** cache, **salting/key splitting** (N sub-counters, sum on read), dedicated shard for giant tenants.
- **Secondary lookups:** local index + scatter-gather (slowest shard wins) vs **global index** sharded by the lookup field (fast, usually async).
- **Cross-shard transactions:** 2PC (slow, blocking) → prefer co-locating data or **sagas** with compensations.

## Consistent hashing
- `hash % N`: 10 → 11 nodes moves ~90% of keys (cache stampede). Ring: key → next node clockwise; adding a node moves ~1/N (~9%).
- **Virtual nodes** for even load and different machine sizes; replicate to the next nodes on the ring.
- Used by Cassandra/Dynamo, caches, CDNs. Redis Cluster: 16,384 fixed hash slots. Also rendezvous hashing.
- **Resharding:** many fixed logical partitions (e.g. 1,024–4,096) mapped onto fewer machines; move partitions, not keys (Vitess, Citus, Elasticsearch). Copy → stream changes → brief cutover.

## Worked example (photo app metadata)
Cache + replicas until writes force sharding → users & posts by user_id; comments & likes by post_id → hot-post likes via split Redis counters + queued writes → follows stored twice (by follower, by followee) → 4,096 logical partitions on ~32 machines.

## Read more
- Kleppmann & Riccomini, *DDIA* 2nd ed. — replication and sharding chapters
- DeCandia et al., "Dynamo: Amazon's Highly Available Key-value Store" (2007)
- Hello Interview — Sharding, Consistent Hashing
