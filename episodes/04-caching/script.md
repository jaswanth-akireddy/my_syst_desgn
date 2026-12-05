# Episode 04 — Caching: patterns, eviction, invalidation, stampedes, and CDNs
## Welcome
ASHA: Welcome back to System Design Daily. I'm Asha.
DEV: And I'm Dev. Today's topic is caching, which might be the single most common box people draw in system design interviews.
ASHA: It is. And it's also the box people draw most carelessly. "I'll add a cache here," and then they move on. The interviewer's very next question is usually, "okay, what happens when the data changes?" And that's where a lot of candidates wobble.
DEV: So today we make sure nobody wobbles.
ASHA: Exactly. By the end, you'll know why caches work, where they live, the main patterns for reading and writing, how eviction works, why invalidation is hard and what to do about it, how to survive stampedes and hot keys, what happens when the cache itself fails, and how CDNs fit in. Then we'll practice.
DEV: There's that famous joke, right? There are only two hard things in computer science.
ASHA: Cache invalidation and naming things. Usually attributed to Phil Karlton. And it's funny because it's true. Let's get into it.
[pause]
## Why caching works
ASHA: Let's start with why caching works at all. Last episode we said a cache hit in Redis takes about a millisecond, and a database query that does real work might take twenty to fifty milliseconds or more. So a cache makes reads faster. But that's only half of the reason.
DEV: What's the other half?
ASHA: It protects the database. Every request served from the cache is a request the database never sees. If ninety percent of reads hit the cache, the database only handles ten percent of the reads. That's a tenfold reduction in load. At ninety-nine percent, it's a hundredfold.
DEV: So the hit ratio is the key number.
ASHA: It's the key number. And here's the deeper reason caches work so well in practice. Access is usually very skewed. A small fraction of the data gets most of the traffic. The popular posts, the trending products, the active users. Some people call it the eighty-twenty rule, but in practice it's often even more extreme. A tiny slice of keys gets a huge share of requests.
DEV: So you don't need to cache everything. Just the hot part.
ASHA: Exactly. If you cache the hottest one percent of your data, you might serve most of your traffic from memory. That's why a cache that's much smaller than the database can still be incredibly effective.
DEV: And when does caching not help?
ASHA: When access is uniform, with every item about equally likely. Or when data changes constantly, so cached copies go stale before they're reused. Or when every request is unique, like a search with very specific filters. In those cases, your hit ratio is low, and the cache adds complexity without much benefit.
DEV: That's a good point to make in an interview. Not every system needs a cache.
ASHA: Right. "Do we need a cache here?" is a question you should ask yourself, not assume.
[pause]
## Where caches live
ASHA: Caches exist at many layers. Let's walk from the user inward.
ASHA: First, the client. Browsers cache files and API responses according to HTTP headers like Cache-Control. Mobile apps often keep local copies of data, so the app opens instantly and refreshes in the background.
DEV: The fastest request is the one you never make.
ASHA: Exactly. Second, the CDN. Edge servers near users cache images, videos, scripts, and sometimes API responses. Third, the API gateway or reverse proxy can cache whole responses for popular endpoints.
ASHA: Fourth, the application itself. An in-process cache, inside each app server's memory. It's the fastest server-side cache, no network hop at all, nanoseconds instead of a millisecond. But each server has its own copy, so they can disagree, and the memory is limited.
DEV: Good for small, rarely changing things like configuration or feature flags.
ASHA: Exactly. Fifth, a distributed cache, like Redis or Memcached. A separate cluster of servers holding data in memory, shared by all app servers. This is the one people usually mean when they say "add a cache." Everyone sees the same data, and it can hold much more.
ASHA: And sixth, the database's own cache. Databases keep frequently used pages in memory, called the buffer pool or buffer cache. So even a "database read" is often served from the database's memory, which is part of why one database handles so much.
DEV: So in an interview, when I say "cache," I should say which one.
ASHA: Yes. "A Redis cluster in front of the database, shared by all app servers" is much clearer than "a cache." And for some designs you'll use several layers. A CDN for images, Redis for feeds, and a small in-process cache for configuration.
[pause]
## Reading through a cache: cache-aside and read-through
ASHA: Now the patterns. First, how reads use the cache. The default is cache-aside, sometimes called lazy loading.
DEV: We mentioned it in episode one.
ASHA: Right. The application checks the cache. If the data is there, return it. If not, read from the database, put the result in the cache with an expiry time, and return it. The cache only fills with data that's actually requested.
DEV: Pros?
ASHA: Simple. Resilient: if the cache goes down, the app can still read from the database, more slowly. And the cache naturally holds only what's in demand.
DEV: Cons?
ASHA: The first request for any item is always a miss, so it's slow. And the application code is responsible for managing the cache. And there's a window where the cache can hold stale data after the database changes. We'll come back to that.
DEV: And read-through?
ASHA: Read-through is similar, except the cache itself knows how to load missing data. The app always asks the cache, and on a miss, the cache fetches from the database. It's cleaner for application code, but you need a caching layer or library that supports it. Behaviorally, it's very similar to cache-aside.
[pause]
## Writing through a cache: write-through, write-around, write-behind
DEV: And for writes?
ASHA: Three main patterns. Write-through: every write goes to the cache and the database together, as part of the same operation. The cache is always updated, so reads right after a write see fresh data.
DEV: Sounds great. What's the catch?
ASHA: Writes are slower, because you do two writes. You also fill the cache with data that might never be read. And if the two writes aren't coordinated carefully, for example the database write fails after the cache write succeeds, they can disagree.
DEV: Second?
ASHA: Write-around. Writes go only to the database. The cache is not updated, the old cached entry is just deleted or left to expire. The next read misses and loads fresh data. This works well with cache-aside, and it avoids filling the cache with data nobody reads. It's the most common combination in practice: cache-aside reads, plus deleting the cache entry on write.
DEV: And third?
ASHA: Write-behind, also called write-back. Writes go to the cache, which acknowledges immediately, and the cache flushes changes to the database later, often in batches.
DEV: Super fast writes.
ASHA: Very fast, and batching can massively reduce database load. But if the cache crashes before flushing, you lose writes. So it's for data where small losses are acceptable, or where the cache is made durable. A classic use is counters. View counts on videos: increment in Redis, flush the totals to the database every few seconds.
DEV: Nobody cries if a view count is off by a few.
ASHA: Exactly. Whereas for a bank balance, you'd never use write-behind.
[pause]
## What to cache, and how to name it
DEV: How do I decide what to cache?
ASHA: Good candidates are data that's read often, changes rarely, is expensive to compute or fetch, and can tolerate being slightly stale. User profiles. Product details. A restaurant's menu. The rendered home feed for a user. Results of expensive aggregations, like "top ten trending posts."
DEV: And bad candidates?
ASHA: Data that must always be perfectly fresh, like an account balance during a payment, or remaining inventory at checkout. Data that's rarely reread. And huge objects, which waste memory and are slow to move around.
DEV: Does the shape of what you cache matter?
ASHA: A lot. You can cache raw database rows, or fully assembled objects, or even final rendered responses. The more assembled, the more work you save on a hit, but the more things can make it stale. For example, a cached feed response includes posts, authors' names, and like counts. If any of those change, the whole thing is slightly stale.
DEV: And keys?
ASHA: Keys should be predictable and specific. Something like "user colon forty-two colon profile," or "post colon one two three." Include everything that changes the answer. If the response depends on the user's language, the language goes in the key. Forget that, and a Hindi speaker might get the English version someone else cached.
DEV: That's a real bug, I bet.
ASHA: Very real. One more trick: versioned keys. Put a version number in the key, like "user colon forty-two colon v seven." When the data changes, bump the version. New reads use the new key, and the old entry just expires. You never have to delete anything, and you avoid some race conditions.
[pause]
## TTLs and eviction
ASHA: Every cache has limited memory, and data shouldn't live forever. Two mechanisms handle that. TTLs and eviction.
DEV: TTL is time to live.
ASHA: Right. Each entry expires after a set time. Short TTLs, like thirty seconds, keep data fresh but lower your hit ratio. Long TTLs, like a day, give great hit ratios but data can be stale for longer. TTL is also your safety net. Even if your invalidation logic has a bug, the stale data eventually expires.
DEV: So always set a TTL.
ASHA: Almost always. Even for data you invalidate explicitly. And here's a subtle tip. Add jitter to TTLs. If you cache ten thousand items at the same moment, all with a one hour TTL, they all expire at the same moment, and the database gets ten thousand misses at once. Make TTLs one hour plus or minus a few random minutes, and expiries spread out.
DEV: Jitter, again. Like with retries.
ASHA: Same idea. Synchronized behavior causes spikes. Randomness spreads them. Now, eviction. When the cache is full and needs space, which entry gets kicked out?
DEV: LRU, least recently used.
ASHA: That's the most common. Evict whatever hasn't been accessed for the longest time. It works well because recent access predicts future access. LFU, least frequently used, evicts what's accessed least often. It's better when some items are consistently popular, and resists being polluted by a one-time burst. There's also FIFO, first in first out, and random eviction, which are simpler but usually worse.
DEV: Does Redis do LRU?
ASHA: Redis approximates LRU or LFU by sampling, because exact LRU across millions of keys is expensive. You configure the policy. One gotcha: Redis's default policy is "no eviction," which means when memory is full, writes start failing. For a pure cache, you'd set something like "all keys LRU," so it evicts instead of erroring.
DEV: That's the kind of thing you only learn the hard way.
ASHA: Or from a podcast, hopefully.
[pause]
## Invalidation: the hard part
ASHA: Now, the hard part. Invalidation. Keeping the cache consistent with the database when data changes.
DEV: Let's say a user updates their profile name.
ASHA: Two basic options. Update the cache with the new value. Or delete the cache entry, and let the next read load the fresh value. Which would you pick?
DEV: Updating sounds better, the cache stays warm.
ASHA: Intuitively, yes. But deleting is usually safer. Here's why. Imagine two requests update the same profile at nearly the same time. Request A writes "Priya" to the database, then request B writes "Priya S." to the database. Then, because of timing, B updates the cache first, and A updates the cache second. Now the database says "Priya S." but the cache says "Priya." And it stays wrong until the TTL expires.
DEV: Because the cache updates happened out of order.
ASHA: Exactly. With deletes, both requests just delete the entry. Deleting twice is harmless. The next read loads the truth from the database. Deletes are idempotent and order doesn't matter.
DEV: So: update the database, then delete the cache entry.
ASHA: That's the standard approach. But even that has a rare race. Let's walk through it, because explaining it in an interview shows real depth.
ASHA: A reader misses the cache and reads the old value from the database. Before it writes that value into the cache, a writer updates the database and deletes the cache entry. Then the slow reader finally writes its old value into the cache. Now the cache holds stale data, even though everyone followed the rules.
DEV: Sneaky. How do people fix that?
ASHA: A few ways. The simplest: the TTL eventually fixes it. For many products, that's acceptable. Second, a delayed second delete. After writing, delete the entry, then delete it again a short time later, say half a second, to catch any slow reader. Third, versioning. Store a version number with the cached value, and only overwrite if your version is newer. Fourth, leases. That's what Facebook described in their paper on scaling Memcache. On a miss, the cache hands out a token. Only the holder of a valid token can fill the entry, and a delete invalidates outstanding tokens, so the slow reader's late write is rejected.
DEV: That's a great reference to drop.
ASHA: It is. And one more approach for larger systems. Instead of the application deleting cache entries, you drive invalidation from the database's change stream, with change data capture. Every committed change flows out, and a small service deletes the affected cache keys. That way, no code path can forget to invalidate.
DEV: And the trade-off of all this?
ASHA: Complexity versus freshness. For most features, "update the database, delete the cache, and have a reasonable TTL" is plenty, and it's what you should say first. Bring out leases or versioning if the interviewer pushes, or if the data must be very fresh.
[pause]
## How fresh does it need to be?
DEV: How do I decide how much staleness is acceptable?
ASHA: Ask the product question. What's the harm if a user sees old data for a few seconds? A like count that's off by three: no harm. A profile picture that updates ten seconds late: no harm. A product price at checkout: real harm. Whether a seat is available at the moment of booking: real harm.
DEV: So the answer is per feature.
ASHA: Exactly. And there's one special case worth knowing: read-your-own-writes. Users really notice when they change something and don't see their own change. You edit your bio, refresh, and the old bio is still there. Even if it's fine for others to see the old version for a few seconds, you should see yours.
DEV: How do you handle that?
ASHA: A few ways. Delete the cache on write, so your next read loads fresh data. Or for a short time after a user writes, read their own data straight from the primary database, skipping caches and replicas. Or the client simply shows its own local update immediately. The interview phrase is "read-your-writes consistency," and we'll go deeper in the consistency episode.
[pause]
## Stampedes and the thundering herd
ASHA: Now let's talk about one of the most dangerous cache failures. The stampede.
DEV: Also called the thundering herd.
ASHA: Right. Picture a very popular item. Say the home page's trending list, read ten thousand times a second, all from cache. Its TTL expires. In the next instant, thousands of requests miss at the same time, and every single one goes to the database to recompute it.
DEV: And the database falls over.
ASHA: Often, yes. And if the computation is expensive, like an aggregation, it's even worse. The database slows, requests pile up, timeouts happen, retries add more load. A single expired key can take down a system.
DEV: How do we prevent it?
ASHA: Four main techniques. One, request coalescing, sometimes called single-flight. When many requests miss on the same key at the same time, only one actually goes to the database. The others wait for that one result and share it. You can do this within each app server, and with a short lock in Redis across servers. The first request sets a lock key saying "I'm recomputing this," and others wait briefly or serve the old value.
DEV: Two?
ASHA: Serve stale while revalidating. Keep the old value around a bit past its expiry. When it's expired, serve the old value immediately, and trigger a background refresh. Users get a fast, slightly stale response, and only one refresh happens.
DEV: That's the same idea as the HTTP stale-while-revalidate setting, right?
ASHA: Exactly the same idea. Three, refresh early, probabilistically. As an entry gets close to expiry, each request has a small and increasing chance of refreshing it early. So one request refreshes it before it ever expires, and the herd never forms. There's a well-known algorithm for this, sometimes called X-Fetch. You don't need the math, just the idea.
DEV: And four?
ASHA: For truly critical keys, don't let them expire at all. Have a background job recompute the trending list every thirty seconds and write it to the cache. Readers never miss. This is great when you know exactly which keys are hot and expensive.
DEV: Plus jittered TTLs, so lots of keys don't expire together.
ASHA: Yes, that's the fifth, for the many-keys version of the same problem.
[pause]
## Hot keys
DEV: What about a key that's so popular the cache server itself struggles? Like a celebrity's profile during a big news moment.
ASHA: That's the hot key problem. In a Redis cluster, each key lives on one shard. If one key gets a million reads a second, that one shard gets hammered, while the others sit idle. Adding more shards doesn't help, because the key still lives on one of them.
DEV: So how do you spread it out?
ASHA: A few techniques. One, a local in-process cache in front of Redis, just for hot keys, with a short TTL, say a few seconds. Each app server keeps its own copy, and Redis only sees a few requests per server, not a million.
ASHA: Two, replicate the hot key. Store several copies under different keys, like "celebrity colon forty-two colon copy one" through "copy ten," on different shards. Readers pick a random copy. Writers update all copies.
ASHA: Three, use read replicas of the cache shard, so more machines can serve reads for that shard.
DEV: And how do you even know which keys are hot?
ASHA: Monitoring. Track request counts per key, or sample them. Some systems detect hot keys automatically and promote them to the local cache. In an interview, mentioning "we'd detect hot keys and cache them locally with a short TTL" is a strong move, especially for social media designs.
[pause]
## When the cache itself fails
ASHA: Now the uncomfortable question. What happens when the cache goes down?
DEV: Every request falls through to the database.
ASHA: Right. And if your cache was absorbing ninety-nine percent of reads, the database suddenly gets a hundred times its normal read load. It probably can't handle that. So a cache outage becomes a database outage, which becomes a full outage.
DEV: So the cache has quietly become critical infrastructure.
ASHA: That's the trap. Once your system depends on a high hit ratio, the cache is no longer optional. So you protect it. First, run the cache with replication and automatic failover, so losing one node doesn't lose its data. Redis Sentinel or Redis Cluster provide this, and managed services like ElastiCache handle it for you.
DEV: Second?
ASHA: Protect the database from the flood. Circuit breakers and rate limits on database access, so that during a cache outage, the database serves what it can and the rest fail fast instead of everything collapsing. Graceful degradation, like showing a slightly simpler page, or serving a stale snapshot. And a small local cache can soften the blow.
DEV: And the cold start problem.
ASHA: Right. When a cache restarts empty, or you add a new cluster, the hit ratio starts at zero. So you warm it up. Pre-load the most popular keys before sending it full traffic, or shift traffic to it gradually.
DEV: Any other failure modes?
ASHA: One more with a scary name: cache penetration. Requests for keys that don't exist in the database at all. Like someone requesting random user IDs. Every one misses the cache, and hits the database, and finds nothing. Since there's nothing to cache, it happens every time.
DEV: Like a bot hammering random IDs.
ASHA: Exactly. Fixes: cache the "not found" result too, with a short TTL. Or put a Bloom filter in front that knows which IDs exist, and reject requests for IDs that definitely don't. And rate limit abusive clients.
[pause]
## Redis or Memcached
DEV: Quick one. Redis or Memcached?
ASHA: Memcached is a simple, very fast, multi-threaded key-value cache. Strings in, strings out. Great at exactly that. Redis does that too, plus rich data structures: lists, sets, sorted sets, hashes, counters, streams, geospatial indexes. It has optional persistence to disk, replication, and clustering.
DEV: So Redis is more flexible.
ASHA: Much more. Sorted sets are perfect for leaderboards. Atomic counters for rate limiting and like counts. Sets for "who's online." Geospatial commands for nearby drivers. That's why Redis shows up in so many designs, often doing several jobs at once. In interviews, Redis is the safe default. Mention Memcached if you just need a big, simple, very fast cache, which is what Facebook famously built on.
DEV: And how does a Redis cluster spread data?
ASHA: Redis Cluster divides the key space into sixteen thousand three hundred and eighty-four hash slots, and each node owns a range of slots. A key's slot comes from a hash of the key. Clients learn which node owns which slots, and go directly there. Adding nodes means moving some slots over. We'll talk more about this kind of partitioning in the next episode, with consistent hashing.
[pause]
## CDNs in depth
ASHA: Last major topic. CDNs, which are really just caches spread across the world.
DEV: We covered the basics in episode one. Edge servers near users, holding copies of content.
ASHA: Right. Let's go deeper. Most CDNs work as pull caches. The first request for a file at an edge location misses, the edge fetches it from your origin, which is usually your object storage or web servers, keeps a copy, and serves it. Later requests nearby are hits.
DEV: And push?
ASHA: With a push CDN, you upload content to the CDN ahead of time. It's useful for big files you know will be popular, like a new episode of a show or a game update that millions will download at once. You don't want the first million requests all missing.
DEV: How do you update a file on a CDN? Say we change the logo.
ASHA: Two ways. You can purge, telling the CDN to drop its copies. That works, but it takes time to spread to every edge, and it's easy to get wrong. The better way, for static assets, is versioned URLs. Put a fingerprint of the file's content in its name, like "logo dot a three f nine dot png." When the logo changes, its name changes. The new HTML references the new name. Old copies simply age out.
DEV: So you can cache the files forever.
ASHA: Exactly. Fingerprinted files get very long TTLs, like a year, because a given URL's content never changes. Only the small HTML page, which points to them, needs a short TTL. This is standard practice for web apps.
DEV: What about private content? Like a paid video, or a user's photos in a private album.
ASHA: Signed URLs. Your server generates a URL that includes an expiry time and a cryptographic signature. The CDN checks the signature before serving. Anyone with the link can access it until it expires, but nobody can forge or extend one. That way, the CDN serves private content without your servers handling the bytes.
DEV: And dynamic content? Can CDNs help with APIs?
ASHA: Somewhat. For responses that are the same for everyone, like "list of upcoming events" or a public product page, you can cache at the CDN for a few seconds. Even a five second TTL on a hugely popular endpoint can cut origin traffic dramatically. And even for uncacheable requests, CDNs help, because users connect to a nearby edge, and the edge keeps fast, warm connections back to your servers.
DEV: That's the handshake savings from episode one.
ASHA: Exactly. Shorter round trips for the handshakes, then a fast private path to the origin.
[pause]
## Sizing a cache: how much memory do we need?
DEV: How do I estimate how big the cache needs to be?
ASHA: The same back-of-envelope approach as episode one. Start with what you want to cache, and how big each item is. Say we're caching user profiles for an app with a hundred million users, about one kilobyte per profile.
DEV: All of them would be a hundred gigabytes.
ASHA: Right. But remember skew. Maybe twenty million users are active on a given day. Twenty million times one kilobyte is twenty gigabytes. And the truly hot set, people active in the last hour, might be a few gigabytes.
DEV: So a modest Redis setup holds the entire daily active set comfortably.
ASHA: Exactly. Add overhead, because Redis uses extra memory per key, maybe fifty percent more for small values, and leave headroom. So plan for maybe forty gigabytes, spread across a few nodes with replicas. Now let's do something bigger. Precomputed feeds for a hundred million daily users, each holding five hundred post IDs at eight bytes each.
DEV: Five hundred times eight is four kilobytes per user. Times a hundred million is four hundred gigabytes.
ASHA: That's a real cluster, but entirely doable, maybe a dozen or so large nodes. And it tells you something useful. You might only precompute feeds for users who've been active recently, and build feeds on demand for people who come back after months away.
DEV: The number changed the design again.
ASHA: It always should. That's the point of estimating.
[pause]
## When the cache is more than a cache
DEV: You've mentioned Redis for sessions, counters, rate limits, and leaderboards. Those aren't really caches, are they?
ASHA: Great catch, and it's an important distinction. A true cache holds a copy of data that lives somewhere else. If you lose it, you just reload from the source. But when Redis holds sessions, rate limit counters, or a leaderboard, it might be the only copy.
DEV: So losing Redis means losing data.
ASHA: Exactly. So you need to decide how much loss is acceptable. For rate limit counters, losing the last few seconds is harmless. Users get a fresh window. For sessions, losing them logs everyone out, annoying but survivable. For a game leaderboard that players care about, you'd want persistence or a way to rebuild it from the database.
DEV: Redis has persistence options, right?
ASHA: Two. Snapshots, which write the whole dataset to disk periodically, and an append-only file, which logs every write and can be synced to disk every second. Combined with replicas, that makes data loss rare and small, usually at most a second or so of writes. But Redis isn't designed to be a primary database for data you can never lose. For that, keep the source of truth in a real database and treat Redis as fast, rebuildable state.
DEV: So in an interview, if I put leaderboards in Redis, I should say where the source of truth is.
ASHA: Exactly. "Scores are written to Postgres, and the Redis sorted set is a fast view we can rebuild from it." One sentence, and the interviewer knows you understand the difference.
[pause]
## Rapid-fire follow-up questions
ASHA: Interviewers love quick follow-up questions on caching. Let's do a rapid-fire round. Short answers. Ready?
DEV: Ready.
ASHA: Why not just cache everything forever?
DEV: Memory is limited, and data changes, so forever means stale forever. TTLs bound staleness and let unused data leave.
ASHA: Your cache hit rate drops from ninety-five to eighty percent. Why does the database load quadruple?
DEV: Because misses go from five percent to twenty percent of traffic. Four times as many requests reach the database.
ASHA: Should the cache be in the same region as the app servers?
DEV: Yes. A cross-region cache call costs tens of milliseconds or more, which defeats the purpose. Each region gets its own cache.
ASHA: Then how do you invalidate caches in several regions?
DEV: Broadcast invalidations, for example by publishing change events that each region consumes and uses to delete its local keys. And keep TTLs as a safety net.
ASHA: Should you cache errors?
DEV: Sometimes, for a very short time. Caching "not found" protects against penetration. But caching a temporary failure for long would spread an outage, so keep it to seconds, or don't do it.
ASHA: When would an in-process cache beat Redis?
DEV: For small, extremely hot, rarely changing data, like configuration or feature flags, or as a hot-key shield. No network hop at all. The cost is that each server may be briefly out of sync.
ASHA: Last one. Is the database's own buffer cache enough?
DEV: Sometimes, yes. If the working set fits in database memory and the queries are simple, adding Redis may not be worth it. Redis helps most when queries are expensive, or the read volume is beyond what the database can serve.
ASHA: Perfect round. That last answer especially. Knowing when not to add a cache is a sign of judgment.
[pause]
## How to talk about caching in an interview
DEV: Okay, put it together. When I add a cache in an interview, what should I say?
ASHA: A good cache statement answers five questions. What's cached. Where. How it gets populated. How it stays fresh. And what happens on failure.
DEV: Give me an example.
ASHA: For a news feed. "I'll cache each user's precomputed feed in Redis, as a list of the latest few hundred post IDs. It's populated when posts are created, by the fan-out workers. Post contents are cached separately by post ID, with cache-aside and a one hour TTL with jitter. When a post is edited, we update the database and delete its cache entry. If Redis is down, we fall back to computing the feed from the database, with rate limiting to protect it. For celebrity posts, which are hot keys, we add a short local cache on the app servers."
DEV: That's five sentences, and it covers everything.
ASHA: And it would make any interviewer happy, because it shows you've thought past "add a cache." You can also use numbers. "With a ninety-five percent hit rate, the database only sees about five thousand of our hundred thousand reads per second, which one primary with replicas can handle."
DEV: Using the hit ratio math to justify the database choice.
ASHA: Exactly. The cache and the database decisions support each other.
[pause]
## Practice
ASHA: Practice time. Listener, answer out loud before Dev.
ASHA: Question one. "Our product page is slow. Each page view runs six database queries. What would you do?"
DEV: First, I'd check whether indexes are missing, because that's cheap to fix. Then, since product data is read constantly and changes rarely, I'd cache the assembled product page data in Redis, keyed by product ID and language, with cache-aside and a TTL of maybe ten minutes with jitter. When a product is edited, update the database and delete the key. Price and stock would be fetched separately and not cached for long, because they must be fresh at checkout. Images go through a CDN with versioned URLs.
ASHA: Lovely, especially separating the price. Question two. "Every day at midnight, our database CPU spikes to a hundred percent for a few minutes. What might be happening?"
DEV: Sounds like synchronized cache expiry. Maybe we cache lots of things with a twenty-four hour TTL, set by a job that runs at midnight, so they all expire together and stampede the database. Fix: add jitter to the TTLs, and for the hottest keys, refresh them in the background before they expire, or use single-flight so only one request recomputes each key.
ASHA: Great diagnosis. Question three. "A celebrity posts, and the Redis node holding that post melts. What do you do?"
DEV: That's a hot key. Short term: cache that post in each app server's memory for a few seconds, so Redis sees only a few requests per server. Longer term: detect hot keys automatically, and replicate them across several Redis keys on different shards, reading a random copy.
ASHA: All three excellent.
[pause]
## Recap
DEV: Recap.
ASHA: Caches make reads faster and, just as importantly, protect the database. The hit ratio is the key number: ninety percent hits means a tenth of the database load. Caching works because access is skewed, and a small hot set serves most traffic.
DEV: Caches live at every layer: client, CDN, gateway, in-process, distributed like Redis, and the database's own buffer cache. Say which one you mean.
ASHA: Read patterns: cache-aside is the default, read-through is similar. Write patterns: write-through keeps the cache fresh but slows writes. Write-around, meaning write the database and delete the cache entry, is the common default. Write-behind is fast but can lose data, so use it for things like counters.
DEV: Cache data that's read often, changes rarely, and can be slightly stale. Put everything that changes the answer into the key. Versioned keys avoid some races.
ASHA: Always set TTLs, with jitter. LRU is the usual eviction policy, LFU for stable popularity. Configure Redis to evict, not error.
DEV: Invalidation: update the database, then delete the cache entry rather than updating it. Know the slow-reader race, and the fixes: TTLs, delayed double delete, versions, leases, and change data capture. Decide freshness per feature, and give users read-your-own-writes.
ASHA: Stampedes: single-flight, serve stale while revalidating, early probabilistic refresh, background refresh for critical keys, and jittered TTLs.
DEV: Hot keys: local caches, replicated copies, and detection.
ASHA: Cache failure: replicate the cache, protect the database with circuit breakers and graceful degradation, warm up cold caches, and handle penetration with negative caching or Bloom filters.
DEV: Redis is the flexible default. CDNs: pull by default, versioned URLs for static files, signed URLs for private content, and short TTLs even help dynamic pages.
ASHA: And in the interview: what, where, how it's filled, how it stays fresh, and what happens on failure.
DEV: Next episode: scaling data. Replication, leaders and followers, replication lag, sharding, choosing a shard key, hot spots, and consistent hashing.
ASHA: Before then, think of a feature at your job that's slow, and describe out loud how you'd cache it using those five questions. See you next time.
