# System Design Daily — Roadmap

Long-form episodes of **45–60 minutes**, made for listening on earbuds while you do other things.
Two hosts: **Asha** explains, **Dev** asks the questions you would ask. Every episode has chapters, a script and short notes.

**Tailored for:** 3.5 years of experience, aiming at mid-level (L4/SDE-2) interviews first, with no deadline. The long-term goal is to be genuinely strong at system design, so the path keeps going past the mid-level bar.

- **Mid-level bar (Phases 1–4):** solid fundamentals, a clean working design, correct trade-offs. At this level the interviewer usually steers the deep dives, so you need to answer probes well.
- **Beyond (Phases 5–6):** senior and staff habits — leading deep dives, operations, cost. Learning these early is what makes a mid-level candidate stand out.
- Case studies marked **★** are the ones most common at mid level. Practise those hardest.

27 episodes, about 22–25 hours of audio. At one episode every day or two, that's 5–8 weeks.

**How to use it:** listen while you work, at whatever speed suits you. On weekends, take one ★ case study and sketch it on paper for 30 minutes **before** listening to its episode, then compare. Listening builds understanding; sketching and talking out loud build interview skill.

---

## Phase 1 — Foundations
- [x] **01** The big picture: how you're graded, how a request travels, and the numbers to know
- [ ] **02** Scaling and APIs: stateless services, load balancing, REST/GraphQL/gRPC, pagination, auth
- [ ] **03** Databases: data modeling, relational vs NoSQL, indexes (B-tree, LSM), transactions and isolation
- [ ] **04** Caching: cache-aside, write-through, eviction, invalidation, stampedes, CDNs
- [ ] **05** Scaling data: replication, sharding, shard keys, hot spots, consistent hashing
- [ ] **06** Consistency: CAP, PACELC, consistency models, quorums, consensus in plain words
- [ ] **07** Async systems and storage: queues, event streams, delivery guarantees, blob storage

## Phase 2 — The interview playbook
- [ ] **08** Running the interview: requirements, entities, API, high-level design, deep dives, estimation, trade-off talk, and the most common ways to lose points

## Phase 3 — Patterns and technologies
- [ ] **09** Patterns I: real-time updates, contention, scaling reads, scaling writes
- [ ] **10** Patterns II: large files, long-running jobs, multi-step workflows and sagas, idempotency, rate limiting
- [ ] **11** Technologies I: PostgreSQL, Redis, Kafka
- [ ] **12** Technologies II: DynamoDB and Cassandra, Elasticsearch, ZooKeeper/etcd, Flink, API gateways, vector databases

## Phase 4 — Case studies
- [ ] **13** URL shortener and rate limiter ★
- [ ] **14** News feed (Twitter / Instagram) ★
- [ ] **15** Chat app and notification system ★
- [ ] **16** Ticket booking (Ticketmaster) ★
- [ ] **17** Web crawler, search autocomplete, and top-K leaderboards ★
- [ ] **18** Ride sharing (Uber)
- [ ] **19** Video streaming and file sync (YouTube, Dropbox)
- [ ] **20** Payment system and distributed key-value store
- [ ] **21** Ad click aggregator, job scheduler, and collaborative editing
- [ ] **22** Serving an LLM chat product (ChatGPT-style)

## Phase 5 — Senior and staff depth
- [ ] **23** Running it in production: observability, SLOs, deployments, rollbacks, multi-region, security
- [ ] **24** Thinking bigger: cost, overload and back-pressure, data pipelines, RAG infrastructure, staff-level scope

## Phase 6 — Mock interviews
- [ ] **25** Mocks at the mid-level bar: URL shortener and news feed
- [ ] **26** Mocks at the mid-level bar: chat and ticket booking
- [ ] **27** Mocks at the senior bar: payments and an LLM serving platform

---

## Sources the series draws on
- Martin Kleppmann & Chris Riccomini, *Designing Data-Intensive Applications*, 2nd ed. (O'Reilly, 2026)
- Hello Interview, *System Design in a Hurry* — delivery framework, core concepts, patterns, numbers to know
- donnemartin, *The System Design Primer* (GitHub)
- Alex Xu, *System Design Interview* vols. 1–2
- Exponent, Design Gurus and Educative interview guides (2026 editions) — for what interviewers grade now
