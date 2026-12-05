# 02 — Numbers that matter

**Latency ladder (rough)**
| Operation | Time |
|---|---|
| RAM read | ~100 ns |
| SSD random read | ~10–100 µs |
| Round trip in a data center | < 1 ms |
| Across AZs, same region | ~1–2 ms |
| Cross-region | ~50–150 ms |
| Redis cache hit | ~1 ms |
| Uncached DB query | ~20–50 ms |

**Capacity of one box (working numbers)**
- Postgres: a few TB comfortably; ~tens of thousands of simple TPS; consider scaling writes past ~10k writes/s. Don't shard at 100–500 GB.
- Redis: ~100k+ ops/s per node, ~1 ms; bounded by memory.
- Kafka broker: hundreds of thousands to ~1M small messages/s.
- App server: tens of thousands to 100k+ open connections.

**Estimation shortcuts**
- 1 day ≈ 86,400 s ≈ **10⁵ s**. 1M/day ≈ 10/s; 100M/day ≈ 1,000/s; 1B/day ≈ 10,000/s. Peak ≈ 2–3× average.
- Worked example (100M DAU photo app): ~50k reads/s vs ~100 uploads/s → read-heavy → cache + CDN. ~20 TB/day of photos → object storage; metadata ~1 TB/year → one database.

**Rules**
- Estimate when a number changes a decision; say so upfront instead of doing arithmetic for its own sake.
- Round hard. Plan for peak. Don't compute numbers and then ignore them.

**Read more**
- Hello Interview — Numbers to Know
- Jeff Dean's "latency numbers every programmer should know" (older, but the ratios still teach)
