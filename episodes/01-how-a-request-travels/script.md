# Episode 01 — How a request travels: DNS, TCP, HTTP, load balancers, real-time connections
ASHA: Welcome back to System Design Daily. I'm Asha.
DEV: I'm Dev. Today's question sounds simple. What happens when you open an app and it loads your feed?
ASHA: It sounds simple, but almost every box you'll ever draw in an interview sits somewhere on this path. So let's walk it, step by step.
[pause]
ASHA: Step one. Your phone needs to find the server. It knows a name, like api dot example dot com, but the network works with numbers, called IP addresses. So it asks DNS, the domain name system.
DEV: The internet's phone book.
ASHA: Right. DNS answers with one or more IP addresses. Two things matter for design. First, DNS can return different addresses to different users, which spreads people across servers or sends them to the nearest region. Second, every answer comes with a time to live. Clients cache it for that long.
DEV: So if I change where my traffic goes, people don't see the change right away.
ASHA: Exactly. DNS changes are slow to spread. That's why you don't use DNS alone for fast failover.
[pause]
ASHA: Step two. Your phone opens a connection. Almost always that's TCP. TCP gives you reliable, in-order delivery. If a packet gets lost, it's sent again. It starts with a three-step handshake. Hello, hello back, okay.
DEV: And the alternative is UDP.
ASHA: UDP just fires packets with no promises. No ordering, no retries. It's faster and lighter, so it's used for video calls, gaming, and DNS itself, where a late packet is useless anyway. In interviews, default to TCP unless you have a real-time media reason.
DEV: What about QUIC? I keep hearing about it.
ASHA: QUIC is a newer transport built on top of UDP. It gives you TCP-like reliability with faster connection setup, and HTTP three runs on it. Good to mention, but you rarely need to design around it.
ASHA: On top of the connection, there's TLS, which encrypts everything. That's the S in HTTPS. One subtle point. Encryption protects data on the wire. It does not prove the client is honest. Your server still has to validate every request.
[pause]
ASHA: Step three. Your phone sends an HTTP request. Something like get slash feed. HTTP is stateless. Each request carries everything the server needs, usually including an auth token.
DEV: Stateless is a big deal, right?
ASHA: It's huge. If each request stands on its own, any server can handle it. That means you can add servers freely and put a load balancer in front. We'll come back to that in the scaling episode.
DEV: And then the style of API. REST, GraphQL, gRPC.
ASHA: Quick version. REST is resources and verbs. Get a post, create a post. It's the default, and it's what you should use in interviews unless you have a reason not to. GraphQL lets the client ask for exactly the fields it needs, which helps when many different clients want different shapes of data. gRPC uses a compact binary format over HTTP two. It's fast, which makes it great between your own internal services, but browsers don't support it directly.
DEV: So REST outside, gRPC inside, GraphQL when clients differ a lot.
ASHA: That's a solid rule of thumb.
[pause]
ASHA: Step four. Before your request hits an application server, it usually hits a load balancer. And there are two kinds worth knowing.
DEV: Layer four and layer seven.
ASHA: Right. A layer four load balancer works at the connection level. It looks at addresses and ports, picks a server, and pipes the connection through without reading the content. It's very fast, and it keeps one long connection pinned to one server, which is exactly what you want for WebSockets.
DEV: And layer seven reads the actual request.
ASHA: Yes. It understands HTTP. It can send slash images to one group of servers and slash api to another, look at headers and cookies, and act a bit like an API gateway. It costs more CPU, but it's the usual choice for normal web traffic.
DEV: How does it choose a server?
ASHA: Common algorithms are round robin, which just takes turns. Least connections, which picks the least busy server, and that's great when connections are long-lived. And hashing on something like the user or IP, when you want the same user to keep landing on the same server. Load balancers also run health checks, and stop sending traffic to servers that fail them.
[pause]
DEV: Okay, so the request reaches a server, the server answers, done. But what about live updates? A chat message, a driver's location moving on a map.
ASHA: This is a favorite interview topic. You have four options, from simplest to most powerful.
ASHA: One, plain polling. The client asks every few seconds, anything new? Simple, works everywhere, but wasteful and a bit laggy.
ASHA: Two, long polling. The client asks, and the server holds the request open until there's something new or a timeout hits. Then the client immediately asks again. Feels more real-time, still plain HTTP.
ASHA: Three, server-sent events. The client opens one long HTTP response, and the server keeps writing messages into it. It's one direction only, server to client. And it reconnects automatically, picking up from the last message it saw.
DEV: That sounds perfect for things like live scores or streaming text from a chatbot.
ASHA: Exactly what it's used for. Four, WebSockets. The connection starts as HTTP, then upgrades into a two-way channel that stays open. Both sides can send any time.
DEV: So why not always use WebSockets?
ASHA: Because they're stateful. Each open socket lives on one specific server, so you need to track which user is connected where, everything in the path has to support them, and holding millions of them open is expensive. Use them when you truly need two-way traffic, like chat or multiplayer games. If data only flows down to the client, server-sent events are usually simpler.
DEV: That's a good line to say in an interview. "We only need server to client, so I'll use server-sent events instead of WebSockets."
[pause]
ASHA: Now, physics. Light in fiber travels at roughly two hundred thousand kilometers per second. New York to London is about fifty-six hundred kilometers. So a round trip can never be faster than about fifty-six milliseconds, and in practice it's more like seventy to eighty.
DEV: No amount of clever code fixes that.
ASHA: None. Inside one data center, a round trip is under a millisecond. Across the world, it's often a hundred milliseconds or more. That's why global apps put servers in multiple regions, and put static files on a CDN, a network of servers spread around the world that keeps copies close to users.
[pause]
DEV: Last piece. Things fail. What do we say about that?
ASHA: Three tools. First, timeouts. Never wait forever on another service. Second, retries, but carefully. Retry with exponential backoff, so you wait longer each time, and add jitter, a bit of randomness, so thousands of clients don't all retry at the same instant and knock the server over again.
DEV: And only retry things that are safe to repeat.
ASHA: Exactly. Retrying "charge this card" is dangerous unless the operation is idempotent, meaning doing it twice has the same effect as doing it once. The usual trick is an idempotency key. The client sends a unique ID with the request, and the server remembers which IDs it has already processed.
ASHA: Third, circuit breakers. If a downstream service keeps failing, stop calling it for a while and fail fast. After a pause, let one test request through. If it works, close the circuit and resume. This stops one sick service from dragging down everything that depends on it.
[pause]
DEV: Recap time.
ASHA: DNS turns names into addresses, and changes spread slowly. TCP for reliable connections, TLS to encrypt them. HTTP is stateless, which lets you scale by adding servers. REST is your default API, gRPC between internal services. Layer seven load balancers for normal web traffic, layer four for long-lived connections like WebSockets.
DEV: For live updates: polling, long polling, server-sent events, WebSockets. Pick the simplest one that fits.
ASHA: Distance costs real milliseconds, so use regions and CDNs. And for failures: timeouts, retries with backoff and jitter, idempotency keys, and circuit breakers.
DEV: Tomorrow, the numbers you need in your head. How fast is memory, how much can one database really handle, and how to do quick math in an interview without embarrassing yourself.
ASHA: See you then.
