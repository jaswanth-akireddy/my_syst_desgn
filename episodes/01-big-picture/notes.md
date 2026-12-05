# 01 — The big picture

## How you're graded
- System design = fitting pieces together to meet user needs, at scale, surviving failures, at sensible cost. It's about **trade-offs**: say what you chose and **why**.
- Graded on **structure** (clarify before drawing), **trade-offs** (every choice has a "because"), **depth** (go deep on 1–2 parts), **communication** (think out loud).
- **Mid-level:** solid fundamentals, a working design, good answers to the interviewer's probes. **Senior:** you drive the deep dives and raise risks and operations yourself.
- 2026 shifts: higher bar; AI/LLM questions in general SWE loops; cost and operations scored; overbuilding is a red flag; depth beats breadth; endless "it depends" is penalized.

## The request journey
| Step | Key facts |
|---|---|
| DNS | Name → IP; cached for the TTL so changes spread slowly; geo DNS and anycast route users to nearby servers |
| TCP / UDP / QUIC | TCP reliable and ordered (handshake = 1 round trip); UDP for real-time media; QUIC under HTTP/3 |
| TLS | Encrypts and authenticates the server. Doesn't make the client trustworthy, so validate input and take user ID from the token |
| HTTP | Stateless, so any server can serve any request → horizontal scaling. HTTP/2 multiplexes requests over one connection |
| APIs | REST by default; gRPC between internal services; GraphQL when clients need very different data |
| Load balancer | L7 reads HTTP (route by path/header); L4 forwards connections (WebSockets). Round robin, least connections, hashing; health checks |

**Standard skeleton:** load balancer → stateless app servers → cache → database; blob storage + CDN for files; queue + workers for slow jobs.

**Live updates** (simplest first): polling → long polling → server-sent events (server→client, auto-reconnect) → WebSockets (two-way, stateful, costly). Cross-server delivery via pub/sub.

**Failures:** timeouts on every call; retries with exponential backoff + jitter, capped; retry only idempotent operations (idempotency keys); circuit breakers (closed → open → half-open).

## Numbers
| | |
|---|---|
| RAM read | ~100 ns |
| SSD random read | ~10–100 µs |
| Round trip within a data center | < 1 ms (1–2 ms across AZs) |
| Cross-region | ~50–150 ms+ |
| Redis hit / uncached DB query | ~1 ms / ~20–50 ms |
| One Postgres | a few TB, tens of thousands of simple QPS, think about sharding past ~10k writes/s |
| One Redis node | ~100k ops/s |
| One Kafka broker | hundreds of thousands to ~1M small msgs/s |

**Estimation:** 1 day ≈ 10⁵ s. 1M/day ≈ 10/s. Peak ≈ 2–3× (much more for flash sales). Round hard, estimate only when it changes a decision, and never ignore your own numbers.
- Photo app, 100M DAU: ~50k reads/s vs ~100 writes/s → read-heavy → cache + CDN; 20 TB/day of photos → object storage; metadata ~1 TB/yr → one DB.
- Chat app, 50M DAU × 40 msgs: ~20k writes/s avg → write-heavy store (sharded or Cassandra); ~10M connections → ~200 connection servers + pub/sub.

## Read more
- Kleppmann & Riccomini, *Designing Data-Intensive Applications* 2nd ed., ch. 1–2
- Hello Interview — Delivery, Networking Essentials, Numbers to Know
- System Design Primer — DNS, CDN, load balancers, latency numbers
