# Episode 05 — Scaling data: replication, sharding, hot spots, and consistent hashing
## Welcome
ASHA: Welcome back to System Design Daily. I'm Asha.
DEV: And I'm Dev. In episode two we said the easy part of scaling is the stateless app servers, and the hard part is the data. Today is the hard part.
ASHA: Exactly. Today we answer one question. What do you do when one database machine isn't enough?
DEV: And there are two different ways it can stop being enough.
ASHA: Right, and separating them is the first big idea of today. Problem one: one machine can't handle the read traffic, or you can't afford to lose it if it dies. The answer is replication, keeping copies of the same data on several machines. Problem two: the data is too big for one machine, or the writes are too many. The answer is sharding, splitting the data into pieces across machines.
DEV: Copies versus pieces.
ASHA: That's a perfect way to put it. Replication is copies, sharding is pieces. And real systems usually do both. Each piece has several copies.
DEV: So what's the plan for today?
ASHA: First, replication. Leaders and followers, synchronous versus asynchronous, replication lag and the weird bugs it causes, and failover. Then other replication styles: multi-leader and leaderless quorums. Second half, sharding. Strategies, choosing a shard key, hot spots, cross-shard queries, consistent hashing, and resharding. And practice, of course.
[pause]
## Why replicate
ASHA: Let's start with why you'd keep copies. Four reasons. One, availability. If the only machine holding your data dies, you're down. With copies on other machines, one can take over.
ASHA: Two, durability. A disk can fail, a machine can burn. Copies on other machines, ideally in other buildings, protect against losing data.
ASHA: Three, read scaling. Copies can serve reads. If one database handles ten thousand reads a second, five copies can handle roughly fifty thousand.
ASHA: Four, latency. Put a copy in another region, near users there, and their reads are fast.
DEV: Those are pretty compelling. What's the catch?
ASHA: The catch is keeping the copies in sync. Every write has to reach every copy. And the moment you have copies, you can have copies that disagree. Almost everything in this half of the episode is about managing that.
[pause]
## Leaders and followers
ASHA: The most common setup is called leader-follower. You'll also hear primary-replica, or older terms like master-slave. One copy is the leader. All writes go to the leader. The other copies are followers. The leader sends every change to the followers, and they apply the changes in the same order.
DEV: And reads can go to any of them.
ASHA: Reads can go to the leader or the followers, depending on how fresh they need to be. This is how Postgres, MySQL, and MongoDB usually run, and it's what people mean by "add read replicas."
DEV: How does the leader actually send changes?
ASHA: Databases keep a log of every change, which we met last episode as the write-ahead log. The leader can ship that log to followers. Or it can send a logical description of each change, like "row with ID five now has name Priya." Logical replication is more flexible. It's also what powers change data capture, streaming changes to other systems like search indexes and caches.
DEV: So the same mechanism that keeps replicas in sync feeds Elasticsearch.
ASHA: Exactly. It's one of those ideas that keeps paying off.
[pause]
## Synchronous or asynchronous
ASHA: Now, a key choice. When the leader gets a write, does it wait for the followers before telling the client "done"?
DEV: If it waits, that's synchronous.
ASHA: Right. Synchronous replication means the write is confirmed only after followers have it. The benefit: if the leader dies right after confirming, a follower definitely has the data. No loss. The cost: every write waits for the slowest follower. And if a follower is down or the network is slow, writes stall.
DEV: And asynchronous?
ASHA: The leader confirms immediately and sends changes to followers in the background. Writes are fast and don't depend on followers being healthy. The cost: if the leader crashes before a change reaches any follower, that change is lost, even though the client was told it succeeded.
DEV: That sounds scary.
ASHA: It's a real trade-off. In practice, many systems use a middle ground, sometimes called semi-synchronous. The leader waits for at least one follower to confirm, and the rest are asynchronous. So you always have the data on two machines, without waiting for everyone. Many cloud databases do something like this, sometimes across availability zones.
DEV: So in an interview, what do I say?
ASHA: Something like: "We'll use one leader with replicas in other availability zones. At least one replica is synchronous, so a single machine failure loses no confirmed writes. The other replicas are asynchronous, for read scaling." That shows you understand both sides.
[pause]
## Replication lag and its strange bugs
DEV: You said asynchronous followers can be behind. How far behind?
ASHA: Usually milliseconds. But under heavy load, network trouble, or a long-running query on the follower, it can be seconds or even minutes. That gap is called replication lag. And it causes some really confusing bugs for users. There are three classic ones.
DEV: Let's hear them.
ASHA: Bug one. A user updates their bio. The write goes to the leader. They're redirected to their profile page, which reads from a follower. The follower hasn't caught up yet. The user sees their old bio and thinks the save failed.
DEV: The read-your-own-writes problem again.
ASHA: Exactly. We met it with caching. Fixes: for a short time after a user writes, say ten seconds, read that user's own data from the leader. Or remember the position in the log of the user's last write, and only read from a follower that has caught up to at least that position. Or read things the user can edit, like their own profile, from the leader always.
DEV: Bug two?
ASHA: Monotonic reads. A user refreshes a page twice. The first request goes to a follower that's up to date and shows a new comment. The second goes to a follower that's behind, and the comment disappears. Then it reappears. Time seems to go backwards.
DEV: That's unsettling.
ASHA: Fix: make each user stick to the same follower, for example by hashing their user ID to pick one. Then they might see slightly old data, but it never goes backwards.
DEV: And bug three?
ASHA: Consistent prefix. In a chat, Priya asks "what time is the meeting?" and Rahul answers "three o'clock." Due to lag on different partitions, an observer sees Rahul's answer before Priya's question. Effects appear before causes.
DEV: Answers before questions.
ASHA: Right. Fixes involve making sure related writes go to the same partition, so they're applied in order, or tracking causal order explicitly. For chat, keeping a conversation's messages together on one partition with ordered IDs avoids it.
DEV: These have nice names. Read-your-writes, monotonic reads, consistent prefix.
ASHA: And they come straight from Designing Data-Intensive Applications. Using those terms in an interview, with a fix, signals real depth. We'll revisit them in the consistency episode.
[pause]
## Failover: when the leader dies
ASHA: Now the dramatic part. The leader dies. What happens?
DEV: A follower gets promoted.
ASHA: Right, that's failover. It has three steps, and each has traps. Step one: detect that the leader is dead. Usually by timeouts. If the leader doesn't respond for, say, thirty seconds, it's declared dead.
DEV: But what if it's just slow?
ASHA: That's the first trap. Too short a timeout, and a temporary slowdown triggers an unnecessary failover, which itself causes disruption. Too long, and you're down for longer. There's no perfect number.
ASHA: Step two: choose a new leader. Usually the follower with the most up-to-date data, to minimize loss. Often this is decided by a consensus system, which we'll cover in the consistency episode, so that all the nodes agree on who's in charge.
ASHA: Step three: reconfigure. Clients must send writes to the new leader. And if the old leader comes back, it must accept that it's no longer the leader.
DEV: What if it doesn't?
ASHA: Then you have split brain. Two nodes both think they're the leader, both accept writes, and the data diverges. It's one of the worst failures in distributed systems. The defense is fencing. Each leader gets an increasing number, sometimes called an epoch or term. Storage and other systems reject writes from an old leader with a lower number. Some systems go further and literally cut off power to the old leader, which is charmingly called STONITH: shoot the other node in the head.
DEV: That's a real acronym?
ASHA: Very real. And there's one more trap. With asynchronous replication, the new leader may be missing the last few writes the old leader accepted. Those writes are often just discarded. If other systems, like a cache or a payment provider, already saw those writes, things can get inconsistent.
DEV: So failover can lose data.
ASHA: With async replication, yes, a little. That's why critical systems use at least one synchronous replica. In practice, managed databases like Amazon RDS or Aurora handle failover for you, typically in under a minute. In an interview, it's enough to say "the database runs with a standby replica and automatic failover." But if they ask what could go wrong, you can now talk about split brain, fencing, and lost writes.
[pause]
## Multi-leader replication
DEV: What about letting more than one node accept writes?
ASHA: That's multi-leader replication. Each region, for example, has its own leader that accepts writes locally, and leaders replicate to each other in the background.
DEV: Why would you want that?
ASHA: Mostly for multi-region apps. Users in India write to the Mumbai leader, users in Europe write to the Frankfurt leader. Writes are fast for everyone, and each region keeps working even if the link between regions breaks. Collaborative and offline-first apps work similarly. Your phone is effectively a leader while offline, and syncs later.
DEV: And the problem?
ASHA: Conflicts. Two users in different regions edit the same document title at the same time. Both writes succeed locally. When the leaders sync, which one wins?
DEV: The later one?
ASHA: That's last write wins, and it's common because it's simple. Attach a timestamp to each write and keep the newest. But clocks on different machines aren't perfectly in sync, and the "losing" write is silently discarded. For some data, like a profile photo, that's fine. For a shopping cart, losing an added item is bad.
DEV: What are the alternatives?
ASHA: Keep both versions and let the application or user merge them, like Git does. Or use data structures designed to merge automatically, called CRDTs, conflict-free replicated data types. Counters that only add, sets that merge, and even text editing structures. Collaborative tools use these ideas. But the best strategy is often to avoid conflicts. For example, route all writes for a given user or document to one home region, so only one leader ever writes it.
DEV: So multi-leader is powerful but you pay in conflict handling.
ASHA: Exactly. For mid-level interviews, it's enough to know it exists, why you'd use it, and that conflicts are the cost.
[pause]
## Leaderless replication and quorums
ASHA: There's a third style, leaderless. There's no single leader. Clients send writes to several replicas directly, and read from several replicas.
DEV: That's the Dynamo style.
ASHA: Right. It comes from Amazon's Dynamo paper, and Cassandra and ScyllaDB work this way. The key idea is quorums. Say each piece of data is stored on N replicas, typically three. A write is considered successful when W replicas confirm it. A read asks R replicas, and takes the newest value among the responses.
DEV: And the magic rule is W plus R greater than N.
ASHA: Exactly. With three replicas, if you write to two and read from two, at least one of the replicas you read from must have the latest write, because two plus two is more than three. The sets overlap.
DEV: So you can tune it.
ASHA: Right. W equals three and R equals one gives fast reads, slow and fragile writes. W equals one and R equals three, the reverse. W equals two and R equals two is the balanced, common choice. And you can trade consistency for speed by using W and R of one, accepting stale reads.
DEV: What happens when a replica is down?
ASHA: With W equals two, writes still succeed with two out of three. When the third comes back, it's missing data. A few mechanisms fix that. Read repair: when a read notices one replica has an old value, it writes the newer one back. Hinted handoff: another node temporarily holds writes meant for the down replica and passes them on later. And anti-entropy: a background process compares replicas and copies missing data, often using Merkle trees to find differences efficiently.
DEV: Lots of self-healing.
ASHA: Exactly. Leaderless systems are very available and handle failures gracefully, which is why they suit huge, always-on write workloads. The trade-off is that consistency is weaker and more subtle. Even with quorums, there are edge cases where you can read stale data. So they fit things like messages, activity logs, and sensor data better than bank balances.
[pause]
## When to shard
ASHA: Second half. Sharding, also called partitioning. Splitting the data into pieces, each on a different machine.
DEV: Let's start with when. Because last episode taught me not to do it too early.
ASHA: Right. Shard when one machine can't handle the load even with replicas and caches. Usually one of three things. The data doesn't fit, like many terabytes and growing fast. The write rate is too high for one leader, roughly beyond ten thousand or so writes per second for a typical relational database. Or the working set no longer fits in memory and performance falls off a cliff.
DEV: And if reads are the only problem?
ASHA: Then replicas and caching are usually the answer, not sharding. Replicas scale reads. Only sharding scales writes and storage. That's a crisp sentence to say in an interview.
DEV: What does sharding cost?
ASHA: Quite a lot. Queries that need data from many shards get slower and harder. Transactions across shards become difficult. Some features, like unique constraints across all data, or global counts, get complicated. Operations get harder: more machines, uneven load, and moving data around when you add capacity. That's why we avoid it until the numbers say we need it.
[pause]
## Sharding strategies
ASHA: There are three main ways to decide which shard holds a piece of data. Range, hash, and directory.
ASHA: Range-based sharding. Each shard holds a continuous range of keys. Users A to F on shard one, G to M on shard two, and so on. Or by time: January on one shard, February on the next.
DEV: The benefit is range queries.
ASHA: Exactly. "All orders from last week" lives on one or two shards. The danger is hot spots. If you shard by time, all new writes go to the latest shard, and the others sit idle. If you shard by name, some letters are far more common than others.
DEV: Hash-based?
ASHA: Hash the key, and use the hash to pick a shard. A good hash spreads keys evenly, even if the keys themselves are clustered. User IDs one, two, and three land on completely different shards. That makes load even, which is why hash sharding is the most common default.
DEV: But range queries break.
ASHA: Right. "Users with IDs between one thousand and two thousand" now touches every shard. That's the trade-off: hash gives even distribution, range gives efficient range scans.
DEV: And directory-based?
ASHA: You keep a lookup table that says which shard holds each key or group of keys. Maximum flexibility. You can move one big customer to its own shard just by updating the table. The cost: every request needs a lookup, so the directory must be fast and highly available, usually cached. It's common in multi-tenant systems, where each tenant, like a company using your software, is assigned to a shard.
DEV: And geographic sharding?
ASHA: A special case: shard by region, so Indian users' data lives in India. Good for latency and sometimes required by data residency laws. Users who move or interact across regions need care.
[pause]
## Choosing a shard key
ASHA: Now the most important decision in sharding. The shard key. Get it right and everything is smooth. Get it wrong and you'll be fighting it for years.
DEV: What makes a good shard key?
ASHA: Three properties. One, high cardinality. Lots of distinct values, so you can spread data across many shards. A boolean is a terrible shard key, only two values. Country is poor too, and very uneven.
ASHA: Two, even distribution of load, not just data. Each shard should get roughly similar traffic.
ASHA: Three, query locality. Your most common queries should be answerable from one shard. That's the part people forget.
DEV: Give me examples.
ASHA: A chat app: shard messages by conversation ID. "Load the last fifty messages in this conversation" hits exactly one shard. A social app: shard user data by user ID. "Load my profile, my settings, my posts" hits one shard. A software-as-a-service product: shard by tenant ID. Each company's data stays together, and queries naturally stay within one company.
DEV: And bad keys?
ASHA: Shard by timestamp for a write-heavy table: every new write hits one shard. Shard messages by sender ID: loading a conversation now needs messages from every participant's shard. Shard by something with a few huge values, like "country" for a product mostly used in one country.
DEV: So the shard key comes from the access pattern.
ASHA: Always. And state the trade-off out loud. "I'll shard posts by user ID. Fetching one user's posts is a single-shard query. The cost is that global queries, like trending posts across everyone, have to touch every shard, so I'll compute those separately in the background."
[pause]
## Hot spots and the celebrity problem
DEV: Even with a good key, couldn't one value be huge? Like one celebrity's account?
ASHA: Yes. That's the celebrity problem, or hot key problem at the shard level. If you shard by user ID, and one user has a hundred million followers, the shard holding that user gets an enormous share of reads, and maybe writes.
DEV: How do you fix it?
ASHA: For reads, caching helps a lot, including the local hot-key caches from last episode. For writes to a single hot key, a common trick is key splitting, sometimes called salting. Instead of one key for the celebrity's like counter, use ten sub-keys: "post one two three, part zero" through "part nine." Each like goes to a random part. To read the total, add up the ten parts.
DEV: Spreading writes for one logical thing across several shards.
ASHA: Exactly. The cost is that reads now combine several pieces, so you only do it for keys that are actually hot. Some systems detect hot keys and split them automatically. Another approach is to give very large tenants their own dedicated shard, which is where directory-based sharding shines.
[pause]
## Cross-shard queries and secondary indexes
DEV: What about queries that don't use the shard key? Say users are sharded by user ID, and I want to find a user by email.
ASHA: Great question, and it's a very common interview probe. Two options. Option one, a local secondary index. Each shard indexes its own users' emails. To find an email, you ask every shard, and combine the answers. That's called scatter-gather.
DEV: Which gets slower as you add shards.
ASHA: Exactly, and the slowest shard decides your latency. Option two, a global secondary index. A separate index, itself sharded by email, that maps each email to its user ID. Find the email in the index, then go to the right user shard. Fast reads, but every write now updates two places, which might be on different shards, so the index is often updated asynchronously and can be slightly behind.
DEV: DynamoDB's global secondary indexes work like that, right?
ASHA: Yes, they're eventually consistent for that reason. And for a lookup like email to user ID, a simple dedicated table sharded by email is a great answer.
DEV: And transactions across shards? Say transferring money between two users on different shards.
ASHA: The classic answer is two-phase commit. A coordinator asks every shard to prepare, and only if all say yes, tells them all to commit. It works, but it's slow, and if the coordinator dies at the wrong moment, shards can be stuck waiting. The more common modern answer is to avoid needing it. Choose shard keys so that related data lives together. Or use a saga: a series of local transactions, each with a compensating action if a later step fails. Debit account A, then credit account B, and if crediting fails, refund A.
DEV: We'll do sagas properly in the patterns episode.
ASHA: We will. For now: cross-shard transactions are expensive, so design shard keys to avoid them.
[pause]
## Consistent hashing
ASHA: Now, consistent hashing. A classic interview topic, and honestly an elegant idea.
DEV: Start with the problem it solves.
ASHA: The simplest hash sharding is: shard number equals hash of key, modulo the number of shards. With ten shards, hash mod ten. Works great. Until you add an eleventh shard.
DEV: Then it's hash mod eleven, and almost every key's answer changes.
ASHA: Exactly. Going from ten to eleven shards, roughly ninety percent of keys suddenly belong to a different shard. For a database, that means moving almost all your data. For a cache, it means almost every lookup misses at once, and that's a stampede on your database.
DEV: So consistent hashing fixes that.
ASHA: Here's how. Imagine a circle, a ring, representing all possible hash values, wrapping around from the maximum back to zero. You hash each server's name to place it at a point on the ring. Then you hash each key to a point on the ring. Each key belongs to the first server you reach going clockwise from the key's position.
DEV: And when you add a server?
ASHA: The new server lands at one point on the ring. It takes over only the keys between itself and the previous server going counterclockwise. Every other key stays exactly where it was. Going from ten to eleven servers, only about one eleventh of the keys move, roughly nine percent instead of ninety.
DEV: And removing a server?
ASHA: Its keys move to the next server clockwise. Again, only its share moves.
DEV: But with only a few servers on the ring, couldn't the gaps be really uneven?
ASHA: Yes, that's the real-world problem. Random positions give uneven slices, so one server might own a third of the ring. The fix is virtual nodes. Each physical server is placed on the ring many times, say a hundred or more, at different points. Now each server owns many small slices scattered around the ring, and the total evens out. It also helps with different-sized machines: a bigger server gets more virtual nodes.
DEV: And when a server is removed, its many small slices go to many different neighbors.
ASHA: Exactly, so the load spreads out instead of dumping onto one neighbor. And replication fits naturally. Store each key on the first server clockwise, plus the next two distinct servers, for three copies.
DEV: Where is this used?
ASHA: Cassandra and Dynamo-style databases, many distributed caches, load balancers that need stickiness, and CDNs. Redis Cluster uses a close cousin: a fixed set of sixteen thousand three hundred and eighty-four hash slots that are assigned to nodes. There's also rendezvous hashing, another technique with similar benefits. In interviews, mention consistent hashing when you talk about adding and removing nodes elastically, and explain the ring only if they ask.
[pause]
## Resharding: adding capacity without pain
DEV: Say we did hash mod N on our Postgres shards, and now we need more. What's the practical approach?
ASHA: A very practical trick: create many more partitions than you have machines from the start. Say you have four machines, but split the data into a thousand twenty-four logical partitions. Each machine holds about two hundred fifty-six partitions. A key's partition is fixed forever: hash mod one thousand twenty-four.
DEV: And when you add a fifth machine?
ASHA: You move some whole partitions to it. The mapping of keys to partitions never changes, only the mapping of partitions to machines. Moving a partition is a well-defined unit of work. Many databases and sharding tools work this way, including Elasticsearch, and tools like Vitess for MySQL, and Citus for Postgres.
DEV: And moving data while the system is live?
ASHA: Same idea as schema migrations. Copy the partition to the new machine while it keeps serving, then stream ongoing changes until it's caught up, then briefly pause writes for that partition, switch the routing, and resume. Done carefully, users don't notice.
DEV: That sounds like a nice thing to say if an interviewer asks "what happens when you outgrow your shards?"
ASHA: Exactly. "We start with a large fixed number of logical partitions, so growing means moving partitions between machines, not rehashing every key." That's a mature answer.
[pause]
## Worked example: scaling a photo app's data, step by step
ASHA: Let's tie it all together with one story. Our photo app from episode one. A hundred million daily users, fifty thousand reads a second, a hundred uploads a second. Photos in object storage. We're designing the metadata database: users, posts, follows, likes, comments.
DEV: Start simple. One Postgres leader.
ASHA: Good. What hurts first?
DEV: Reads. Fifty thousand a second, a hundred thousand or more at peak. Writes are tiny. So: a cache in front, say Redis, for posts and profiles. With a ninety-five percent hit rate, the database sees maybe five thousand reads a second. Then a few read replicas to handle that comfortably, in different availability zones.
ASHA: And the leader?
DEV: One synchronous standby in another zone, for failover without losing confirmed writes. The other replicas asynchronous. For read-your-writes, a user's own profile and posts are read from the leader for a few seconds after they write.
ASHA: Now the app grows ten times. A billion daily users. Uploads are a thousand a second, likes are fifty thousand a second.
DEV: Now writes matter. Fifty thousand likes a second is past what one leader should take. And metadata is growing toward tens of terabytes. So it's time to shard.
ASHA: Shard by what?
DEV: Posts and their comments by post ID? Or by user ID? Let me think about access patterns. Viewing a post with its comments and likes: that's per post. Viewing a profile with a user's posts: that's per user. I'd shard user data and their posts by user ID, since profile pages and "my posts" are very common, and keep comments and likes in a separate store sharded by post ID, since they're always fetched per post.
ASHA: Nice, two different shard keys for two different access patterns. What about likes on a celebrity's post?
DEV: That's a hot key. Likes on a single viral post could be thousands per second on one shard. I'd count likes in Redis with key splitting, say ten counters per hot post, and write individual like records asynchronously through a queue, so the database absorbs them in batches.
ASHA: And "who liked this post," for checking whether I liked it?
DEV: For the "did I like this" check, store likes keyed by post ID and user ID, so it's a single-key lookup. Showing the full list of likers is rare, so it can be slower.
ASHA: Follows?
DEV: Two tables, both needed. "Who do I follow," sharded by follower ID, for building my feed. And "who follows me," sharded by followee ID, for fan-out and follower counts. Every follow writes to both, probably asynchronously for the second.
ASHA: That's the same trick as a global secondary index. Two copies, each organized for one query. And the partition count?
DEV: Start with something like four thousand ninety-six logical partitions, mapped onto maybe thirty-two machines. As we grow, move partitions to new machines without rehashing.
ASHA: That's a very strong answer. And notice the order. We didn't shard until the numbers forced us. Then we chose shard keys from access patterns, handled the hot key separately, and planned for growth.
[pause]
## Rapid-fire follow-ups
ASHA: Quick rapid-fire round. Short answers.
ASHA: Do read replicas help write-heavy workloads?
DEV: No. Every replica still has to apply every write. They only add read capacity.
ASHA: Can you have too many replicas?
DEV: Yes. The leader has to send changes to each one, and more replicas means more lag and more cost. Beyond a handful, use caching, or cascade replicas from other replicas.
ASHA: Why not shard by a random value, to get perfectly even load?
DEV: Because then you can't find anything. You'd have to search every shard for every read. The shard key must be something you know at query time.
ASHA: Your largest customer has a hundred times more data than anyone else. What do you do?
DEV: Give that tenant its own dedicated shard, using a directory to route them. Everyone else shares shards by hash.
ASHA: Is consistent hashing needed for a sharded SQL database?
DEV: Not necessarily. A fixed set of logical partitions with a mapping table gives the same benefit of moving only some data. Consistent hashing is most natural for caches and Dynamo-style stores.
ASHA: What's the quickest win before sharding?
DEV: Indexes, caching, read replicas, and a bigger machine. Plus archiving old data you rarely read to cheaper storage.
ASHA: Lovely. That last one, archiving, is underrated. A lot of tables are huge because they hold years of data nobody reads.
[pause]
## Practice
ASHA: Practice. Listener, answer before Dev does.
ASHA: Question one. "Our Postgres database has high CPU from reads. Writes are only five hundred per second. Should we shard?"
DEV: No. Sharding scales writes and storage, but our problem is reads, and our write rate is tiny. I'd add read replicas and route read-only queries to them, add caching for the hottest queries, and check for missing indexes. I'd mention replication lag, and route a user's own data to the leader right after they write, for read-your-writes.
ASHA: Question two. "Design the sharding for a messaging app's message storage."
DEV: Shard by conversation ID, so loading a conversation is a single-shard query, and messages within a conversation stay ordered. Within a shard, store messages sorted by a time-ordered message ID. For a user's list of conversations, a separate table sharded by user ID. Huge group chats might become hot partitions, so I'd watch for those, and possibly split very large channels by time bucket.
ASHA: Question three. "We use a cache cluster with hash mod N. Every time we add a node, our database gets hammered. Why, and what would you change?"
DEV: Adding a node changes N, so almost every key maps to a different cache node, and they all miss at once. That's a stampede. I'd switch to consistent hashing with virtual nodes, so adding a node only moves about one over N of the keys. Or use fixed hash slots like Redis Cluster. And I'd add nodes gradually and warm them up.
ASHA: Question four. "Our leader database crashed, a follower was promoted, and a few customers say their last order disappeared. What happened?"
DEV: Asynchronous replication. The old leader confirmed those orders, but crashed before they reached the follower that got promoted. Those writes were lost in the failover. To prevent it, have at least one synchronous replica, so confirmed writes are always on two machines, and promote that one.
ASHA: Four for four.
[pause]
## Recap
DEV: Recap time.
ASHA: Replication is copies, sharding is pieces. Replication gives availability, durability, read scaling, and lower latency. Only sharding scales writes and storage.
DEV: Leader-follower: writes to the leader, changes shipped to followers through the log. Synchronous means no loss but slower writes. Asynchronous is fast but can lose recent writes on failover. Semi-synchronous, with at least one synchronous follower, is a common middle ground.
ASHA: Replication lag causes three classic anomalies. Read-your-writes, fixed by reading the user's own data from the leader. Monotonic reads, fixed by sticking a user to one replica. Consistent prefix, fixed by keeping related writes together.
DEV: Failover: detect, elect, reconfigure. Watch for false alarms, split brain, which you prevent with fencing tokens, and lost async writes.
ASHA: Multi-leader for multi-region writes and offline apps, at the cost of conflicts: last write wins, merging, CRDTs, or avoiding conflicts with home regions. Leaderless quorums: N replicas, W plus R greater than N, with read repair, hinted handoff, and anti-entropy.
DEV: Shard only when data, writes, or working set outgrow one machine. Range sharding is good for ranges but risks hot spots. Hash sharding spreads load evenly. Directory sharding is flexible, with a lookup cost.
ASHA: Shard keys need high cardinality, even load, and query locality. Shard by user, conversation, or tenant, based on the main access pattern. Split hot keys with salting, or give giant tenants their own shard.
DEV: Queries without the shard key need scatter-gather or a global secondary index, which is usually eventually consistent. Avoid cross-shard transactions, or use sagas.
ASHA: Consistent hashing: a ring, keys go clockwise to the next server, adding a server moves only about one over N of keys, and virtual nodes even out the load. And for resharding, start with many fixed logical partitions and move partitions between machines.
DEV: That's the end of our first five episodes. Next up in the series is consistency: CAP, PACELC, consistency models, quorums, and consensus.
ASHA: Before then, take the app you work on. If it had to grow a hundred times, what would you shard by, and what query would get harder? Say it out loud. See you next time.
