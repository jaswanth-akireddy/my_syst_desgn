# Episode 02 — Scaling and APIs
## Welcome back
ASHA: Welcome back to System Design Daily. I'm Asha.
DEV: And I'm Dev. Last time we followed a request from a phone to a server and back, and we learned the numbers to keep in your head.
ASHA: Today we go one level deeper on two things that show up in every single interview. How a service grows to handle more traffic, which is scaling. And how clients talk to it, which is API design.
DEV: These sound basic.
ASHA: They sound basic, and that's exactly why they matter. Interviewers often decide in the first fifteen minutes whether your foundations are solid. A clean API and a sensible scaling story buy you a lot of trust for the rest of the interview.
DEV: So what's the plan?
ASHA: First half, scaling. Vertical versus horizontal, what statelessness really means in practice, autoscaling, and when to split a system into services. Second half, APIs. Resources and verbs, status codes, pagination, versioning, authentication, and authorization. Then we'll practice designing two APIs out loud.
[pause]
## Vertical scaling: a bigger machine
ASHA: Let's start with a scenario. You built an app. It runs on one server. One machine runs your code and your database. Things go well, and traffic doubles. The server's CPU is at ninety percent. What do you do?
DEV: My instinct is "add more servers."
ASHA: That's one answer. But the very first option is simpler. Get a bigger machine. More CPU cores, more memory, faster disks. That's vertical scaling, or scaling up.
DEV: That feels like cheating.
ASHA: It's not cheating, it's often smart. Vertical scaling needs no code changes. No new failure modes. No distributed systems problems. And as we said last episode, machines today are enormous. You can rent servers with over a hundred CPU cores and hundreds of gigabytes of memory.
DEV: So why doesn't everyone just do that forever?
ASHA: Three reasons. First, there's a ceiling. Eventually there's no bigger machine to buy. Second, cost grows faster than capacity at the high end. The very biggest machines are disproportionately expensive. And third, and most important, one machine is a single point of failure. If it dies, you're completely down. And during maintenance, like upgrading it, you're also down.
DEV: So vertical scaling is great until you need either more than one machine can give, or you need to survive that machine failing.
ASHA: Exactly. And in practice, you hit the availability problem long before you hit the capacity ceiling. Even a small business usually wants more than one server, so that a crash or a deploy doesn't take the site down.
[pause]
## Horizontal scaling: more machines
ASHA: The alternative is horizontal scaling, or scaling out. Instead of one big server, you run many ordinary servers, and spread the work across them.
DEV: With a load balancer in front.
ASHA: Right. The load balancer receives every request and passes it to one of the servers behind it. Need more capacity? Add servers. One crashes? The load balancer's health checks notice, and stop sending it traffic. Want to deploy new code? Replace servers one at a time, and users never notice.
DEV: That sounds strictly better.
ASHA: For application servers, it usually is. But there's a catch, and it's the most important idea in this half. Horizontal scaling only works smoothly if any server can handle any request. And that's only true if the servers are stateless.
DEV: We touched on that last time.
ASHA: We did. Today let's make it concrete, because "make it stateless" is easy to say and there are a few traps.
[pause]
## What stateless really means
ASHA: A stateless server doesn't keep anything in its own memory or disk that a later request depends on. Everything a request needs either comes in with the request, or lives in a shared store that every server can reach.
DEV: Give me an example of state sneaking in.
ASHA: Classic one. Login sessions. In old-school web apps, when you log in, the server creates a session and keeps it in its own memory. Your browser gets a cookie with the session ID. The next request comes in with that cookie, and the server looks up the session in memory.
DEV: And with two servers, the second request might go to the other server, which has never heard of that session.
ASHA: Exactly. You'd get logged out at random. There are three ways to fix it. Option one, sticky sessions. Configure the load balancer to always send the same user to the same server.
DEV: That feels like a band-aid.
ASHA: It is. If that server dies, those users lose their sessions. Load gets uneven, because some servers end up with heavy users. And scaling down becomes awkward. So it's an option, but not a great default.
ASHA: Option two, a shared session store. Keep sessions in something like Redis, which every server can reach. Any server can look up any session in about a millisecond.
DEV: And option three is tokens.
ASHA: Right. Option three, put the session information into a signed token that the client carries, like a JWT, a JSON web token. The token contains the user ID, maybe their role, and an expiry time, all signed by the server with a secret key. Any server can verify the signature without looking anything up.
DEV: So which should I pick in an interview?
ASHA: Both shared sessions and tokens are fine. Here's the trade-off. Tokens are fast and need no lookup, but they're hard to revoke. If a token is valid for an hour and the user logs out, or you ban them, that token keeps working until it expires, unless you add a revocation check, which brings back a lookup.
DEV: So people use short-lived tokens.
ASHA: Exactly. A common setup is a short-lived access token, maybe fifteen minutes, plus a long-lived refresh token that's stored and can be revoked. The client uses the refresh token to get new access tokens. Shared sessions in Redis are the opposite: easy to revoke instantly, but every request does a lookup. Both are reasonable. Just name the trade-off.
[pause]
DEV: What other state sneaks in?
ASHA: Uploaded files. If a user uploads a profile picture and you save it to the server's local disk, other servers can't see it. Fix: store files in shared object storage, like S3. Even better, let clients upload directly to object storage with a pre-signed URL, so the bytes never pass through your servers at all. We'll cover that in the patterns episode.
DEV: Others?
ASHA: In-memory caches. It's fine for a server to keep a small local cache, as long as it's only an optimization. If the data is missing, the server just fetches it from the real source. The problem is when servers have different versions of the data, so users see different things depending on which server they hit. So keep local caches small, short-lived, and for things that don't change often, like configuration.
ASHA: And scheduled jobs. If every server runs a cron job that sends the daily email digest, and you have ten servers, users get ten emails.
DEV: Oh, that's a good one.
ASHA: It's a real bug that happens. Fix: run scheduled jobs in a separate worker, or use a distributed lock so only one server runs each job.
DEV: So the summary is: app servers should be like cattle, not pets. Any one can disappear and nobody cares.
ASHA: Exactly. If you can kill any server at any time and the only effect is that a few in-flight requests get retried, you've got a stateless tier. That's what lets you scale horizontally, deploy safely, and survive failures.
[pause]
## Where state does live, and why it's harder
DEV: But the state has to live somewhere. The database, the cache.
ASHA: Right. And here's the honest truth of system design. Scaling stateless app servers is the easy part. You just add more. Scaling the stateful parts, the databases, caches, and queues, is where the real difficulty is.
DEV: Because you can't just add another database and send half the traffic to it.
ASHA: Not without thinking very carefully. If two databases both accept writes for the same data, they can disagree. If you split data across databases, queries that need data from both get harder. That's what replication and sharding are about, and we have a whole episode on that.
DEV: So the usual story in an interview is: app tier scales horizontally, easy. Then the real conversation is about the data tier.
ASHA: Exactly. And you can say that out loud. "The application servers are stateless, so they scale horizontally behind the load balancer. The interesting scaling question is the database, so let me focus there." That tells the interviewer you know where the hard part is.
[pause]
## Autoscaling
DEV: How do you decide how many app servers to run?
ASHA: You could pick a fixed number based on peak traffic. But then you're paying for peak capacity all night when nobody's using it. So most systems use autoscaling. You define a rule, like "keep average CPU around sixty percent," and the platform adds servers when load goes up and removes them when it goes down.
DEV: Why sixty, not ninety?
ASHA: Headroom. New servers take time to start. Sometimes a minute or more to boot, load code, and warm up. If you wait until ninety percent to react, you'll be overloaded before help arrives. So you scale early.
DEV: What metric should drive it?
ASHA: CPU is the default and works for most compute-heavy services. But for some services, other metrics are better. Number of requests per second per server. Queue length, for workers. If your queue has ten thousand jobs waiting, you want more workers, regardless of their CPU. For connection servers, like WebSockets, the number of open connections.
DEV: Any traps?
ASHA: A few. One, flapping. If you scale up and down too quickly, you thrash. So you add a cooldown, and you scale down more slowly than you scale up. Two, sudden spikes. Autoscaling reacts in minutes, not seconds. If you know a spike is coming, like a sale at ten in the morning, you pre-scale beforehand. Three, the database doesn't autoscale the same way. You can add a hundred app servers, and they'll all open connections to the same database and overwhelm it.
DEV: Connection limits.
ASHA: Yes. A Postgres database can only handle so many simultaneous connections well. So you use connection pooling, often with a pooler sitting between the app servers and the database, so a thousand app processes share a smaller set of real database connections.
DEV: That's a nice detail to mention.
ASHA: It's exactly the kind of thing that sounds like real-world experience. Another small one: when removing a server, drain it first. Stop sending it new requests, let in-flight requests finish, then shut it down. That's called connection draining, and it's how deploys and scale-downs happen without errors.
[pause]
## Monolith or microservices
DEV: Okay, the big architecture question. Should I draw one service or many?
ASHA: Let's define them. A monolith is one application, one codebase, deployed together, that does everything. Users, posts, feeds, payments. Microservices split those into separate services, each with its own codebase, deployment, and usually its own database, talking over the network.
DEV: And the internet has strong opinions.
ASHA: Very strong. Here's a balanced view. A monolith is simpler. Calls between parts are just function calls, fast and reliable. One deploy, one thing to monitor, transactions across all your data are easy. For a small team, it's usually the right choice.
DEV: And microservices?
ASHA: They help when you have many teams who need to work and deploy independently, or when parts of the system have very different scaling needs. Say your video transcoding needs huge machines with GPUs, but your user profile service needs tiny ones. Splitting them lets each scale on its own. They also isolate failures. If the recommendations service crashes, checkout can keep working.
DEV: And the costs?
ASHA: Every call between services is now a network call. It can be slow, it can fail, it needs timeouts and retries. You can't easily do a transaction across two services' databases. Debugging a request that touches ten services needs distributed tracing. And you need service discovery, so services can find each other.
DEV: So what do I do in an interview?
ASHA: Here's the practical answer. In interviews, people usually draw a few services, split along natural lines. For a ride-sharing app, maybe a rider service, a driver location service, a matching service, a trip service, a payment service. That's fine, because it helps you talk about each part separately and scale them differently.
DEV: But not twenty services.
ASHA: Not twenty. Split where there's a real reason: different scaling needs, different data, or a clear boundary. And if the interviewer asks "why separate services?", have a reason ready. "Location updates are very high write volume and need to scale independently of trip management." That's a great answer.
DEV: And if it's a small system?
ASHA: Say so. "At this scale, a single well-structured service is simpler and enough. I'd split out the notification workers because their load is bursty." Showing you won't overbuild is a point in your favor this year.
[pause]
## Service discovery and the API gateway
DEV: You mentioned service discovery. How do services find each other?
ASHA: In a world where servers come and go with autoscaling, you can't hardcode addresses. So you need a registry. Each service instance registers itself when it starts, and is removed when it stops or fails a health check. Callers ask the registry, or more commonly, just call a stable name, and the platform routes it.
DEV: Like Kubernetes services.
ASHA: Exactly. In Kubernetes, you call a service by name, and it load balances across the healthy instances for you. Tools like Consul or etcd can power registries too. In an interview, one sentence is enough. "Services find each other through service discovery, like Kubernetes service names."
DEV: And an API gateway?
ASHA: An API gateway is a front door for all your external traffic. Clients talk to the gateway, and the gateway routes each request to the right internal service. On the way, it handles cross-cutting concerns. Authentication, so each service doesn't have to. Rate limiting. Logging. Sometimes request transformation, like turning one client request into calls to several services.
DEV: So it's basically a smart layer seven load balancer.
ASHA: Pretty much, with more application features. You'll often draw it as the first box after the client. Just don't make it do business logic. Keep it thin. If it becomes a giant blob of logic, it turns into a bottleneck that every team has to change.
[pause]
## A growth story: from one server to millions of users
ASHA: Let's put the scaling half together with a story. It's a classic, and it's a great mental model for interviews, because it shows each piece being added for a reason.
DEV: Like a timeline of an app growing up.
ASHA: Exactly. Stage one. A hundred users. One server runs the web app and the database together. That's completely fine. Anything more is waste.
DEV: Stage two?
ASHA: A few thousand users. The database and the app start competing for memory and CPU. So you move the database to its own machine. Now each can be sized for its job. You also set up backups, because now real people depend on you.
DEV: Stage three.
ASHA: Tens of thousands of users. One app server is busy, and every deploy causes a little outage. So you add a load balancer and a second app server. To do that, you make the app stateless. Sessions go into Redis or tokens. Uploaded files go into object storage. Now you can deploy one server at a time with zero downtime.
DEV: Stage four.
ASHA: Hundreds of thousands of users. The database is now the bottleneck, mostly from reads. Two moves. Add a cache for hot data, like user profiles and popular posts. And add read replicas, copies of the database that serve read queries while the primary handles writes. Images and static files move behind a CDN.
DEV: Stage five.
ASHA: Millions of users. Some work is slow, like sending emails or resizing images, and it makes requests slow. So you add a message queue and background workers. The request does the essential part, puts the rest on the queue, and returns. You add autoscaling for the app tier and workers. You add proper monitoring and alerts, because outages are now expensive.
DEV: And stage six?
ASHA: Tens of millions of users. Now writes outgrow a single primary database, or the data no longer fits comfortably. So you shard, splitting data across several databases by some key, like user ID. Teams have grown too, so you might split the biggest areas into separate services. And maybe you go to multiple regions, for latency and resilience.
DEV: What I like is that each step solves a real, specific pain.
ASHA: That's the lesson. Every component should arrive because a specific limit was reached. In an interview, you're often designing for stage five or six right away, because the prompt says "a hundred million users." But you should still be able to explain why each box is there, and you shouldn't add boxes from stage six if the numbers say you're at stage three.
DEV: So the boxes have to earn their place.
ASHA: Perfectly put. Every box earns its place with a reason.
[pause]
## API design: resources and verbs
ASHA: Second half. APIs. In the interview, this is usually a short step, about five minutes. You write down the endpoints that support the main features. But doing it cleanly makes a great impression.
DEV: Start with REST.
ASHA: REST organizes your API around resources, which are nouns. Users, posts, comments, bookings. Each resource has a URL. And you act on resources using HTTP methods, which are verbs.
DEV: Get, post, put, patch, delete.
ASHA: Right. Get reads. Post creates. Put replaces a resource entirely. Patch updates part of one. Delete removes it. So for a social app: get slash posts slash one two three, to read a post. Post slash posts, to create one. Delete slash posts slash one two three, to delete it. Get slash users slash forty-two slash posts, to list a user's posts.
DEV: Plural nouns, no verbs in the URL.
ASHA: That's the convention. Not slash create post, not slash get user. The method is the verb. Sometimes you have an action that doesn't fit neatly, like "like a post." A common approach is to treat the like as its own resource. Post slash posts slash one two three slash likes, to like. Delete the same path, to unlike.
DEV: And idempotency comes up again here.
ASHA: It does. Get, put, and delete are supposed to be idempotent. Getting something twice is harmless. Deleting something twice leaves it deleted. Putting the same full replacement twice gives the same result. Post is not idempotent by default. Posting twice creates two things. That's why, for important creates, like payments or bookings, you add an idempotency key header.
DEV: And the response codes.
ASHA: A small set covers most cases. Two hundred, okay. Two oh one, created. Two oh four, success with no content, often for deletes. Then client errors in the four hundreds. Four hundred, bad request, the input was invalid. Four oh one, unauthenticated, we don't know who you are. Four oh three, forbidden, we know who you are, but you're not allowed. Four oh four, not found. Four oh nine, conflict, like trying to book a seat that's already taken. Four twenty-nine, too many requests, you're being rate limited.
DEV: And the five hundreds are server errors.
ASHA: Five hundred, something broke on our side. Five oh three, service unavailable, often temporarily overloaded. The useful rule for clients: four hundreds usually mean "don't retry, fix the request," except four twenty-nine, which means "slow down and retry later." Five hundreds often mean "retrying might help."
DEV: Four oh nine for a taken seat is a nice touch in a ticketing interview.
ASHA: It is. Small details like that show you've built real APIs.
[pause]
## Who is the user: never trust the body
ASHA: One habit that interviewers notice immediately. Where does the user ID come from?
DEV: From the auth token. Not from the request.
ASHA: Exactly. A bad API looks like: post slash bookings, with a body containing user ID forty-two and seat A one. Anyone could send user ID forty-three and book on someone else's account. A good API is: post slash bookings, with body seat A one, and the server figures out the user from the verified token.
DEV: Same for reading. Get slash me slash bookings, or get slash bookings, where the server filters by the current user.
ASHA: Right. And if you do have get slash users slash forty-two slash bookings, the server must check that the caller is user forty-two, or an admin. That check is authorization, which we'll come to.
[pause]
## Pagination
DEV: Pagination. How do I return a list of ten thousand things?
ASHA: You don't, all at once. You return pages. There are two main approaches. Offset pagination is the simple one. Get slash posts, question mark, limit equals twenty, and offset equals forty. Skip forty, give me the next twenty.
DEV: That's what most people do.
ASHA: It's easy, and it lets you jump to page five directly. But it has two problems. First, performance. To give you items forty to sixty, the database often still has to walk past the first forty. At offset one hundred thousand, that gets slow.
DEV: And the second?
ASHA: Consistency when data changes. Imagine you're scrolling a feed. You load page one, twenty posts. Meanwhile, five new posts arrive at the top. Now you load page two with offset twenty. Everything has shifted down by five, so you see five posts you've already seen.
DEV: Annoying in a feed.
ASHA: Very. So for feeds and anything that changes often, use cursor pagination. Instead of an offset, the server returns a cursor, which marks exactly where you stopped. Often it's an encoded version of the last item's timestamp and ID. The next request says, "give me twenty items after this cursor."
DEV: And the database query is just "where created at is less than the cursor, order by created at, limit twenty."
ASHA: Exactly. With an index on created at, that's fast no matter how deep you scroll, and new items arriving at the top don't shift anything. That's sometimes called keyset pagination. The trade-off is you can't jump straight to page fifty. But for infinite scroll, nobody does that anyway.
DEV: So: offset for admin tables and small lists, cursor for feeds and big, changing lists.
ASHA: Perfect summary. In an interview, just writing "get slash feed, question mark, cursor equals, and limit equals" tells the interviewer you know this.
[pause]
## Versioning and changing an API safely
DEV: What about changing an API once people are using it?
ASHA: The golden rule is: don't break existing clients. Mobile apps are especially tricky, because some users never update. You might have app versions from two years ago still calling your API.
DEV: So what changes are safe?
ASHA: Adding things is usually safe. A new endpoint, a new optional field in a request, a new field in a response. Well-written clients ignore fields they don't know. Removing or renaming fields, changing types, or changing what a field means, those break clients.
DEV: And when you have to break something?
ASHA: You version. The common approach is putting the version in the URL, like slash v one slash posts and slash v two slash posts. Some APIs use a header instead. You run both versions for a while, move clients over, and only remove the old version once almost no one uses it.
DEV: That ties to the staff-level thing you mentioned. Thinking about migrations.
ASHA: Exactly. Even at mid-level, saying "I'd add this as a new optional field so old clients keep working" shows maturity.
[pause]
## Authentication and authorization
DEV: Okay. Auth. I always mix up the two words.
ASHA: Everyone does, so here's a clean way to remember. Authentication is "who are you?" Authorization is "what are you allowed to do?" Login is authentication. Checking that you can only edit your own posts is authorization.
DEV: Four oh one versus four oh three.
ASHA: Exactly. Four oh one: we couldn't authenticate you. Four oh three: we know who you are, and the answer is no.
DEV: How does authentication usually work for an app?
ASHA: The user logs in with a password, or with a provider like Google. The server verifies them and issues a token. From then on, the client sends that token with each request, usually in an authorization header. The server, or the API gateway, verifies it.
DEV: And "log in with Google" is OAuth.
ASHA: Close. OAuth two is a standard for letting one service access another on a user's behalf, with their permission. OpenID Connect is a layer on top that's used for "log in with Google." In an interview, you rarely need details. "We'll use an identity provider with OpenID Connect, and issue short-lived access tokens" is plenty.
DEV: And for services calling services, or partners calling our API?
ASHA: API keys are common for third-party developers. A key identifies which customer is calling, so you can rate limit and bill them. Between internal services, people use things like service tokens or mutual TLS, where both sides present certificates. One line in an interview is enough.
DEV: And authorization?
ASHA: The simplest model is role-based. Users have roles, like admin, editor, viewer, and roles have permissions. For many apps, you also need ownership checks. You can edit a document if you own it, or it's been shared with you. Those checks belong in the service that owns the data, not only in the gateway. The gateway can say "this is a valid user." The document service has to say "and this user can edit this document."
[pause]
## Rate limiting and protecting the API
DEV: You mentioned rate limiting a few times.
ASHA: We'll do a full deep dive in the patterns episode, but here's the essence. A rate limiter caps how many requests a client can make in a time window. Say, a hundred requests per minute per user. Beyond that, you return four twenty-nine.
DEV: Why do we need it?
ASHA: Three reasons. Protect your system from overload, whether from a buggy client stuck in a loop or an attack. Fairness, so one heavy customer doesn't starve everyone else. And cost control, especially for expensive operations, like AI calls.
DEV: Where does it live?
ASHA: Usually at the API gateway, with counters kept in a shared store like Redis, so all gateway instances see the same counts. In an API design step, just mentioning "the gateway applies per-user rate limits" is a good touch.
DEV: Anything else about protecting an API?
ASHA: Validate all input. Limit request sizes. Use timeouts. And add a request ID to every request, logged at every service it touches, so when something goes wrong you can trace one request across the whole system. That last one is a lovely operational detail.
[pause]
## Slow operations: two oh two and status endpoints
DEV: What if a request takes a long time? Like "generate a PDF report of my last year of transactions," which might take a minute.
ASHA: Don't hold the HTTP request open for a minute. Connections time out, load balancers give up, users refresh and start the job again. Instead, use the asynchronous request pattern.
DEV: Which looks like?
ASHA: The client sends post slash reports. The server validates the request, puts a job on a queue, and immediately returns two oh two, accepted, with a job ID and a status URL. Then the client checks get slash reports slash job ID every few seconds. The status says pending, running, done, or failed. When it's done, the response includes a link to download the result.
DEV: Or instead of polling, the server could push a notification when it's done.
ASHA: Exactly. Server-sent events, a push notification, or an email, depending on the product. And for business customers integrating with your API, a webhook.
DEV: Webhooks are where we call them.
ASHA: Right. The customer registers a URL with you. When something happens, like "payment succeeded," your system sends an HTTP post to their URL. It's an API in reverse. And it brings all our failure tools back. Their server might be down, so you retry with backoff. You might deliver the same event twice, so you include an event ID and tell them to handle duplicates. And you sign each request, so they can verify it really came from you.
DEV: That's a lot of the same ideas, just pointing the other way.
ASHA: That's the nice thing about this field. A small set of ideas keeps coming back. Timeouts, retries, idempotency, queues. Once you know them, you'll see them everywhere.
[pause]
## Making APIs fast: HTTP caching and fewer round trips
DEV: Can the API itself help with performance?
ASHA: A lot. First, HTTP caching. Responses can carry headers that tell browsers, CDNs, and proxies how long they can reuse a response. Cache-Control is the main one. "Cache this for five minutes" for something like a list of popular events, or "never cache this" for a bank balance.
DEV: And ETags?
ASHA: An ETag is a fingerprint of a response, like a hash of its content. The client remembers it. Next time, it sends the ETag back and says "only send me the data if it changed." If nothing changed, the server replies three oh four, not modified, with no body. That saves bandwidth, especially on mobile.
DEV: ETags can also prevent lost updates, right?
ASHA: Nice, yes. If two people edit the same document, each client sends the ETag of the version it started from. If the server's current version has a different ETag, someone else changed it first, and the server rejects the update with a conflict, instead of silently overwriting. That's optimistic concurrency, and we'll go deeper in the patterns episode.
DEV: And fewer round trips?
ASHA: Mobile networks have high latency, so each round trip hurts. Design endpoints around what a screen needs. If the home screen needs the user's profile, their feed, and their notification count, three sequential calls over a slow network add up. Some teams build a small endpoint, or a backend-for-frontend service, that returns everything one screen needs in one response. That's also where GraphQL can genuinely help.
DEV: And compressing responses.
ASHA: Yes, compression like gzip or brotli is cheap and shrinks JSON a lot. And don't return giant objects when clients need three fields. Small things, but they add up at scale.
[pause]
## Common mistakes in the API step
DEV: What do people get wrong in the API step of an interview?
ASHA: Five common ones. One, spending too long on it. It's a five-minute step. Write the main endpoints and move on. You can always come back.
ASHA: Two, endpoints that don't match the requirements. Every core feature you listed should have an endpoint, and you shouldn't invent endpoints for features you said were out of scope.
ASHA: Three, trusting the client. User IDs, prices, or permissions in the request body.
ASHA: Four, forgetting pagination on lists. Any endpoint that returns a list that can grow needs it.
ASHA: Five, getting lost in details nobody asked for. Exact JSON field types, every possible error code. Mention the important ones, like a four oh nine for a taken seat, and skip the rest.
DEV: So: quick, complete, safe, paginated, and focused.
ASHA: Exactly.
[pause]
## Practice: design two APIs out loud
ASHA: Practice time. Dev, design the API for a URL shortener. Users create short links, and anyone can visit a short link and get redirected. Listener, try it yourself first.
DEV: Okay. Two main features: create a short link, and follow one. To create: post slash urls. The body has the long URL, and maybe an optional custom alias and expiry date. The user comes from the auth token, if we require login. It returns two oh one, with the short code and the full short URL.
ASHA: Good. And following one?
DEV: Get slash, then the short code. That returns a redirect, either three oh one or three oh two, with the long URL in the location header.
ASHA: Which one, and why?
DEV: Three oh one is a permanent redirect, so browsers may cache it and never come back to us. That's less load. But we lose analytics, because we won't see repeat clicks. Three oh two is temporary, so every click comes through us, and we can count it. If we care about click analytics, three oh two.
ASHA: Excellent. That's exactly the kind of trade-off interviewers love, and it's in the API step. Anything else?
DEV: Maybe get slash urls for a user to list their links, with cursor pagination. And delete slash urls slash code to remove one. And if two people request the same custom alias, the second gets a four oh nine conflict.
ASHA: Lovely. Now a harder one. A ticket booking system, like Ticketmaster. Users browse events, view seats, and buy tickets.
DEV: Get slash events, with search filters and pagination. Get slash events slash ID, for details. Get slash events slash ID slash seats, for the seat map with availability.
ASHA: Now the tricky part. Booking.
DEV: Right. Seats are contested, and payment takes time. So I don't want "pay and book" in one step. I'd do a reservation first. Post slash events slash ID slash reservations, with the seat IDs. That holds the seats for a few minutes and returns a reservation ID and an expiry time. If a seat is taken, four oh nine.
ASHA: Then?
DEV: Then post slash bookings, with the reservation ID and payment details, plus an idempotency key, so a retry doesn't charge twice. That confirms the booking. If the reservation expired, it fails, and the seats go back to the pool.
ASHA: That's a really strong answer. You've already hinted at the core design challenge, contention and holding seats, just from the API. We'll do Ticketmaster properly in the case studies, and you'll see this exact shape again.
[pause]
## Recap
DEV: Recap time.
ASHA: Vertical scaling means a bigger machine. Simple, no code changes, and machines are big today. But there's a ceiling, it gets expensive, and one machine is a single point of failure.
DEV: Horizontal scaling means more machines behind a load balancer. It only works smoothly when app servers are stateless.
ASHA: Statelessness in practice: sessions in Redis or in signed tokens, not in server memory. Files in object storage, not local disk. Local caches only as an optimization. Scheduled jobs run once, not on every server. Short-lived access tokens plus refresh tokens is a common pattern, and tokens are hard to revoke, so keep them short.
DEV: The hard part of scaling is always the stateful layer: databases, caches, queues. Say that out loud in interviews.
ASHA: Autoscaling: scale on CPU, requests, queue length, or connections. Leave headroom, use cooldowns, pre-scale for known spikes, pool database connections, and drain servers before removing them.
DEV: Monolith versus microservices: monoliths are simpler. Split services where there's a real reason, like different scaling needs or clear ownership. Microservices add network calls, distributed failures, and tracing needs. Don't overbuild.
ASHA: APIs: plural nouns, HTTP verbs, sensible status codes. Two oh one created, four oh one unauthenticated, four oh three forbidden, four oh nine conflict, four twenty-nine rate limited. Get, put, and delete are idempotent. Post isn't, so add idempotency keys for important creates.
DEV: Take the user from the token, never the body. Cursor pagination for feeds, offset for small lists. Add fields, don't break them, and version when you must.
ASHA: Authentication is who you are. Authorization is what you can do. Gateways check tokens, services check ownership. Rate limit at the gateway. And use request IDs everywhere.
DEV: Next episode is databases. Data modeling, relational versus NoSQL, how indexes actually work, and transactions.
ASHA: It's one of the most important episodes in the series. Before then, take an app you use and write down five REST endpoints for it, including pagination and status codes. See you next time.
