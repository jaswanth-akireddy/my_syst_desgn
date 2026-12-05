# Episode 02 — Numbers that matter: latency, throughput, and back-of-envelope math
ASHA: Welcome to System Design Daily. I'm Asha.
DEV: I'm Dev. Today is numbers. And I'll be honest, this is the part of interviews I used to dread.
ASHA: A lot of people do. But you don't need many numbers. You need maybe a dozen, roughly right, and the habit of using them to make decisions. That's what today is about.
[pause]
ASHA: Let's start with speed. Think of it as a ladder, where each step is a lot slower than the one before.
ASHA: Bottom step, memory. Reading from RAM takes around a hundred nanoseconds. Basically instant.
ASHA: Next step, a fast SSD. A random read is in the range of tens to a hundred microseconds. So, roughly a thousand times slower than memory.
ASHA: Next, the network inside a data center. A round trip between two machines is well under a millisecond. Across availability zones in the same region, around one to two milliseconds.
ASHA: And at the top, crossing the world. Between regions, fifty to a hundred and fifty milliseconds.
DEV: So nanoseconds, microseconds, milliseconds, and then tens to hundreds of milliseconds.
ASHA: Exactly. And here's why it matters. A cache lookup in Redis takes about a millisecond, mostly network. A database query that misses the cache and touches disk might take twenty to fifty milliseconds. That gap is the entire reason caches exist.
DEV: And a cross-region call in the middle of a request basically eats your latency budget.
ASHA: Right. If your target is a two hundred millisecond page load, you can't afford three sequential calls across the ocean.
[pause]
ASHA: Now capacity. How much can one machine actually do? This is where many candidates are out of date.
DEV: Out of date how?
ASHA: A lot of interview advice was written years ago, when machines were much smaller. So people learned rules like "shard your database at a hundred gigabytes." Today, you can rent a single server with hundreds of gigabytes of memory, terabytes of RAM on the big ones, and tens of terabytes of local SSD.
DEV: So the rules moved.
ASHA: A lot. Here are working numbers to carry around. One well-tuned Postgres database can comfortably hold a few terabytes, and handle on the order of tens of thousands of simple transactions per second. Writes are usually the first thing to hurt. If you're under about ten thousand writes per second, one primary with some read replicas is often fine.
DEV: And Redis?
ASHA: A single Redis node does on the order of a hundred thousand operations per second, at about a millisecond each, limited mostly by how much memory you give it.
DEV: Kafka?
ASHA: A Kafka broker can move hundreds of thousands to around a million small messages per second. And an application server can hold a huge number of open connections, often tens of thousands to over a hundred thousand, depending on what each one does.
DEV: So one database, a cache, a few app servers. That handles a lot more than people think.
ASHA: It does. The lesson from experienced interviewers is clear. Old numbers lead to over-engineering. If you shard a database that holds a hundred gigabytes, you've added real complexity to solve a problem you don't have. And in twenty twenty-six, overbuilding costs you points.
[pause]
DEV: Okay, now the math. Back-of-envelope estimation.
ASHA: First, a trick that makes everything easy. There are eighty-six thousand four hundred seconds in a day. Round it to a hundred thousand.
DEV: So one million requests a day is about ten per second.
ASHA: Exactly. A hundred million a day is about a thousand per second. A billion a day is about ten thousand per second. Then multiply by two or three for the peak hour, because traffic isn't flat.
DEV: Let's do one. Say a photo app with a hundred million daily active users.
ASHA: Good. Ask: how many reads and writes per user? Say each user views fifty photos a day and uploads one every ten days.
DEV: So reads: a hundred million times fifty is five billion views a day. Divided by a hundred thousand, that's fifty thousand reads per second. Peak, maybe a hundred to a hundred fifty thousand.
ASHA: And writes?
DEV: A hundred million users, one upload every ten days, so ten million uploads a day. That's about a hundred uploads per second.
ASHA: Now what does that tell you? That's the important part.
DEV: Reads are five hundred times writes. So this is a read-heavy system. I should spend my design effort on caching and a CDN for the images, not on scaling writes.
ASHA: That's the whole point. The number changed the design. Let's do storage too.
DEV: Ten million photos a day, say two megabytes each. That's twenty terabytes a day.
ASHA: Times three hundred sixty-five?
DEV: About seven petabytes a year. Okay, that's clearly object storage, like S3, not a database. The database only stores metadata. Who uploaded what, when, and where the file lives.
ASHA: And metadata is small. Maybe a few hundred bytes per photo. Ten million a day is a few gigabytes a day, so around a terabyte a year. That fits on one database for quite a while.
DEV: So photos go to blob storage plus a CDN, metadata in a normal database, and a cache in front for hot reads.
ASHA: You just designed the skeleton of Instagram from three numbers.
[pause]
DEV: Should I always do this math in the interview?
ASHA: No, and this is a newer piece of advice worth knowing. Several interview guides now say: don't spend five minutes on arithmetic that doesn't change anything. Tell the interviewer you'll estimate when a number matters, and then do it at the moment it drives a decision.
DEV: Like when deciding whether something fits in memory.
ASHA: Exactly. "Do all the active sessions fit in one Redis node?" Let's check. Ten million sessions at one kilobyte each is ten gigabytes. Yes, easily. Decision made, and the interviewer saw you reason with numbers.
[pause]
DEV: Any mistakes to avoid?
ASHA: Three big ones. One, false precision. Nobody cares if it's forty-seven thousand or fifty thousand per second. Round aggressively. Powers of ten are your friend.
ASHA: Two, forgetting the peak. Average traffic is not what breaks systems. Peak is.
ASHA: Three, computing numbers and then ignoring them. If your math says a hundred writes per second, and you then propose sharding the database across twenty machines, the interviewer will notice.
DEV: Ouch. But fair.
[pause]
DEV: Recap.
ASHA: The speed ladder: memory in nanoseconds, SSD in microseconds, network inside a data center under a millisecond, across the world fifty to a hundred fifty milliseconds. Cache hit about one millisecond, database miss twenty to fifty.
DEV: One machine is big now. A single Postgres handles a few terabytes and thousands to tens of thousands of transactions a second. Redis around a hundred thousand operations a second. Don't shard early.
ASHA: A day is about a hundred thousand seconds. A million a day is about ten per second. Multiply for the peak. And only estimate when the number changes your design.
DEV: Tomorrow, scaling. Vertical versus horizontal, why stateless servers matter so much, and what really happens when you put a load balancer in front of them.
ASHA: Before then, try this. Pick an app you use every day, and estimate its reads per second out loud. See you tomorrow.
