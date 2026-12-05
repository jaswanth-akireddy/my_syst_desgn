# System Design Daily — Roadmap

One episode a day, about 10–12 minutes each, made for listening on earbuds while you do other things.
Two hosts: **Asha** explains, **Dev** asks the questions you would ask. Each episode has a script and short show notes in `episodes/`.

**Tailored for:** 3.5 years of experience, aiming at mid-level (L4/SDE-2) interviews first, with no deadline. The long-term goal is to be genuinely strong at system design, so the path keeps going past the mid-level bar.

What that means in practice:
- **Mid-level bar (Phases 0–5):** solid fundamentals, a clean working design, and correct trade-offs. At this level the interviewer usually steers the deep dives, so you need to answer probes well rather than lead them.
- **Beyond (Phases 6–7):** senior and staff habits like leading deep dives, operations, and cost. Learning these early is what makes a mid-level candidate stand out.
- Case studies in Phase 5 are marked **★** when they are common at mid level.

The path goes from concepts to interview skill to depth:

| Phase | What you get | Episodes |
|---|---|---|
| 0. Orientation | What system design is and how interviews are graded | 1 |
| 1. Foundations | The core ideas every design is built from | 14 |
| 2. The interview playbook | A repeatable way to run a 45–60 minute interview | 6 |
| 3. Patterns | Reusable solutions to the problems that keep coming up | 9 |
| 4. Key technologies | The tools you name in a design, and when each one fits | 9 |
| 5. Case studies | Full designs of the most-asked questions | 18 |
| 6. Senior and staff depth | What separates "passed" from "strong hire" | 9 |
| 7. Mock interviews | Full interviews performed as a conversation | 6 |

About 72 episodes, so roughly 10–11 weeks at one a day.

**How to use it:** listen once while working. On weekends, take one case study and sketch it on paper in 30 minutes **before** listening to its episode, then compare. Listening builds understanding; sketching and talking out loud build interview skill.

---

## Phase 0 — Orientation
- [x] **00** The map: what system design is, how you're graded, and how to use this series

## Phase 1 — Foundations
- [x] **01** How a request travels: DNS, TCP, HTTP, load balancers, real-time connections
- [x] **02** Numbers that matter: latency, throughput, and back-of-envelope math
- [ ] **03** Scaling: vertical vs horizontal, stateless services, load balancing algorithms
- [ ] **04** API design: REST, GraphQL, gRPC, pagination, versioning, auth
- [ ] **05** Data modeling and choosing a database: relational vs NoSQL
- [ ] **06** Indexes: B-trees, LSM trees, secondary and full-text indexes
- [ ] **07** Caching: cache-aside, write-through, eviction, invalidation, stampedes
- [ ] **08** Replication: leaders, followers, lag, failover
- [ ] **09** Sharding and partitioning: shard keys, hot spots, resharding
- [ ] **10** Consistent hashing
- [ ] **11** CAP, PACELC, and consistency models (strong, eventual, read-your-writes)
- [ ] **12** Message queues and event streams: async work, delivery guarantees
- [ ] **13** Blob storage and CDNs
- [ ] **14** Transactions and isolation levels, in plain words

## Phase 2 — The interview playbook
- [ ] **15** The delivery framework: requirements → entities → API → high-level design → deep dives
- [ ] **16** Requirements: asking the right questions and quantifying non-functional needs
- [ ] **17** Estimation that changes the design (and when to skip it)
- [ ] **18** Leading the deep dive: picking what to go deep on
- [ ] **19** Talking about trade-offs: committing to decisions without "it depends"
- [ ] **20** The ten most common ways candidates lose points

## Phase 3 — Patterns
- [ ] **21** Real-time updates: polling, SSE, WebSockets, pub/sub fan-out
- [ ] **22** Dealing with contention: locks, optimistic concurrency, reservations
- [ ] **23** Scaling reads: replicas, caches, denormalization, CDNs
- [ ] **24** Scaling writes: sharding, batching, write-behind, queues
- [ ] **25** Handling large files: presigned URLs, multipart and resumable uploads
- [ ] **26** Long-running tasks: job queues, workers, status polling
- [ ] **27** Multi-step workflows: sagas, orchestration, durable execution
- [ ] **28** Idempotency, retries, and "exactly once"
- [ ] **29** Rate limiting algorithms: token bucket, leaky bucket, sliding windows

## Phase 4 — Key technologies
- [ ] **30** PostgreSQL: what one well-tuned relational database can do
- [ ] **31** Redis: cache, counters, sorted sets, locks, pub/sub
- [ ] **32** Kafka: logs, partitions, consumer groups, retention
- [ ] **33** DynamoDB and Cassandra: wide-column and key-value at scale
- [ ] **34** Elasticsearch: inverted indexes and search
- [ ] **35** ZooKeeper, etcd, and consensus (Raft in 10 minutes)
- [ ] **36** Stream processing with Flink
- [ ] **37** API gateways, service discovery, and service meshes
- [ ] **38** Vector databases and embeddings

## Phase 5 — Case studies
- [ ] **39** URL shortener ★
- [ ] **40** Rate limiter as a service ★
- [ ] **41** News feed (Twitter / Instagram) ★
- [ ] **42** Chat app (WhatsApp) ★
- [ ] **43** Notification system ★
- [ ] **44** Ticket booking (Ticketmaster) ★
- [ ] **45** Ride sharing (Uber)
- [ ] **46** Video streaming (YouTube / Netflix)
- [ ] **47** File sync (Dropbox / Google Drive)
- [ ] **48** Web crawler ★
- [ ] **49** Search autocomplete ★
- [ ] **50** Top-K and leaderboards ★
- [ ] **51** Payment system
- [ ] **52** Distributed key-value store
- [ ] **53** Ad click aggregator
- [ ] **54** Collaborative editor (Google Docs)
- [ ] **55** Distributed job scheduler
- [ ] **56** Serving an LLM chat product (ChatGPT-style)

## Phase 6 — Senior and staff depth
- [ ] **57** Observability: logs, metrics, traces, alerts, SLOs
- [ ] **58** Deployments and rollbacks: canaries, feature flags, schema migrations
- [ ] **59** Multi-region design and disaster recovery
- [ ] **60** Security: authN, authZ, secrets, encryption, abuse
- [ ] **61** Cost reasoning: cost per request and not overbuilding
- [ ] **62** Back-pressure, load shedding, and overload
- [ ] **63** Data pipelines: batch vs streaming, CDC, lakes and warehouses
- [ ] **64** RAG and LLM infrastructure: gateways, batching, caching, evaluation
- [ ] **65** Thinking like staff: scope, migrations, and cross-team trade-offs

## Phase 7 — Mock interviews
- [ ] **66** Mock: design a URL shortener (mid-level bar)
- [ ] **67** Mock: design a news feed (mid-level bar)
- [ ] **68** Mock: design a chat system (mid-level bar)
- [ ] **69** Mock: design a ticket booking system (senior bar)
- [ ] **70** Mock: design a payment system (staff bar)
- [ ] **71** Mock: design an LLM serving platform (staff bar)

---

## Sources the series draws on
- Martin Kleppmann & Chris Riccomini, *Designing Data-Intensive Applications*, 2nd ed. (O'Reilly, 2026) — the best single book for depth
- Hello Interview, *System Design in a Hurry* — delivery framework, core concepts, patterns, numbers to know
- donnemartin, *The System Design Primer* (GitHub)
- Alex Xu, *System Design Interview* vols. 1–2
- Exponent, Design Gurus, Educative interview guides (2026 editions) — for what interviewers grade now
