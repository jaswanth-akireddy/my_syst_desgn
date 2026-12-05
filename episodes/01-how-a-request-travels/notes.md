# 01 — How a request travels

**Key points**
- **DNS** maps names to IPs; can spread users across servers/regions; TTL caching means changes propagate slowly → not for fast failover.
- **TCP** = reliable, ordered (3-way handshake). **UDP** = no guarantees, low overhead (video calls, games, DNS). **QUIC** = UDP-based, faster setup, under HTTP/3. Default to TCP.
- **TLS** encrypts; it doesn't make the client trustworthy — still validate input.
- **HTTP is stateless** → any server can handle any request → horizontal scaling.
- APIs: **REST** default; **gRPC** (HTTP/2 + protobuf) for internal service calls, not browsers; **GraphQL** when clients need very different data shapes.
- **L4 load balancer**: connection-level, fast, keeps a connection on one server (WebSockets). **L7**: reads HTTP, routes by path/header, the usual choice for web traffic. Algorithms: round robin, least connections (long-lived connections), hashing (stickiness). Health checks.
- **Live updates**, simplest first: polling → long polling → **SSE** (server→client, auto-reconnect) → **WebSockets** (two-way, stateful, costly). Pick the simplest that fits.
- **Physics**: light in fiber ≈ 200,000 km/s; NY–London RTT ≥ ~56 ms. Use regions and CDNs.
- **Failures**: timeouts; retries with exponential backoff + jitter; only retry idempotent operations (idempotency keys); circuit breakers (closed → open → half-open).

**Read more**
- Hello Interview — Networking Essentials
- System Design Primer — DNS, CDN, Load balancer, Communication sections
