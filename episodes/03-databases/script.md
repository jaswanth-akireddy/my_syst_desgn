# Episode 03 — Databases: data modeling, relational vs NoSQL, indexes, transactions and isolation
## Welcome
ASHA: Welcome back to System Design Daily. I'm Asha.
DEV: And I'm Dev. Today is databases, which you called one of the most important episodes in the series.
ASHA: It is. Almost every system design interview eventually becomes a conversation about data. Where does it live, what shape is it, how do you find it fast, and what happens when two people change it at the same time.
DEV: And it's where I've seen a lot of people get nervous. "SQL or NoSQL?" feels like a trap question.
ASHA: It often is a trap, but only if you answer by fashion instead of reasons. By the end of today, you'll have a clear way to choose, and you'll know what's going on under the hood well enough to defend your choice.
DEV: What's the plan?
ASHA: Five parts. First, data modeling: turning a product into tables or documents. Second, the database families: relational, key-value, document, wide-column, graph, and a few specialists. Third, how to choose. Fourth, how databases actually store data and how indexes work. And fifth, transactions and isolation: what happens when things happen at the same time.
[pause]
## What a database actually gives you
ASHA: Let's start with a slightly philosophical question. Why use a database at all? Why not just write files?
DEV: Because databases do a lot of hard things for you.
ASHA: Exactly. Four big ones. One, durability. When the database says "saved," your data survives a crash or a power cut. It does that with tricks like a write-ahead log, where every change is written to a log on disk before it's applied, so it can be replayed after a crash.
DEV: Two?
ASHA: Querying. You can ask questions of your data. "Give me all orders from last week over a thousand rupees, sorted by date." Without scanning everything by hand.
ASHA: Three, concurrency. Thousands of requests can read and write at the same time, and the database keeps things sane. Four, constraints. It can enforce rules, like "every order must belong to a real customer," or "no two users can have the same email."
DEV: And different databases make different trade-offs across those four.
ASHA: That's the whole story. Some give you rich queries and strong guarantees, and scale writes less easily. Others scale enormously, and give you simpler queries and weaker guarantees. Knowing which trade you're making is the skill.
[pause]
## Data modeling: from product to entities
ASHA: Before choosing a database, you need to know what you're storing. That's data modeling. In an interview, it starts with the core entities step. You list the main nouns.
DEV: Let's use Instagram. Users, posts, comments, likes, follows.
ASHA: Good. Now think about relationships. A user has many posts. A post has many comments and many likes. And follows connect users to users. Many to many.
DEV: In a relational database, that's tables.
ASHA: Right. A users table, with an ID, a username, an email, a created date. A posts table, with an ID, the author's user ID, a caption, an image URL, a created date. A comments table with the post ID and author ID. A likes table with a user ID and post ID. And a follows table with two columns, follower ID and followee ID.
DEV: And the image itself isn't in the database.
ASHA: Correct, it's in object storage. The database just has the URL or key. Now, this design is normalized. Each fact lives in exactly one place. The username lives only in the users table. Posts refer to users by ID.
DEV: Why does that matter?
ASHA: Because when a user changes their username, you update one row, and everything that refers to them sees the new name. No duplicates to keep in sync. Normalization keeps data correct and updates cheap.
DEV: But reads need joins.
ASHA: Right. To show a post with the author's name and profile picture, you join posts with users. And that's the tension. Normalized data is great for writes and correctness. Reads that need data from many tables need joins, which get more expensive at scale.
DEV: And the opposite is denormalization.
ASHA: Denormalization means duplicating some data to make reads fast. For example, storing the author's username directly on each post, or keeping a like count on the post instead of counting likes every time.
DEV: Faster reads, but now updates are more work.
ASHA: Exactly. If the username changes, you have to update it in every post, or accept that old posts show the old name for a while. If a like happens, you update the likes table and the counter, and those two can drift.
DEV: So when do you denormalize?
ASHA: The usual advice is: start normalized. Denormalize specific hot read paths, when you have evidence they're too slow. Like count on a post is a classic example worth doing. Every feed view shows it, and counting rows every time would be wasteful.
DEV: And in an interview?
ASHA: Show the few key tables and fields, don't write a full schema. Say which fields are central to the design. And if you denormalize something, say why. "I'll store a like count on the post, because every feed read needs it, and I'll update it asynchronously."
[pause]
## Relational databases
ASHA: Let's go through the families, starting with relational. Postgres, MySQL, and cloud versions of them. Data lives in tables with a fixed schema. You query with SQL. You get joins, constraints, and transactions.
DEV: The classic.
ASHA: The classic, and still the best default for most applications. Here's why. SQL is incredibly expressive, so new product questions don't require redesigning your storage. Transactions let you change several rows atomically, so money moves correctly and seats aren't double-booked. Constraints catch bugs. And the tools are mature: backups, replication, monitoring, decades of knowledge.
DEV: And as we learned, one Postgres instance goes a long way.
ASHA: A few terabytes and tens of thousands of simple queries per second, with read replicas for more reads. Postgres also has great extensions. JSON columns for flexible data. Full-text search for simple cases. PostGIS for geographic queries. pgvector for embedding search.
DEV: So what's the weakness?
ASHA: Scaling writes beyond one machine. Relational databases were designed around a single primary that handles writes. Once you need to split data across many machines, joins and transactions across machines get hard. You can do it, by sharding, or by using distributed SQL databases like CockroachDB, Spanner, or YugabyteDB, but it's more complex.
DEV: Distributed SQL is worth naming?
ASHA: Worth knowing. They give you SQL and transactions across many machines and even regions, at the cost of higher latency for writes and more operational complexity. Good to mention for things like global payments, where you need strong consistency at large scale.
[pause]
## NoSQL families
DEV: Okay, NoSQL. It's not really one thing, is it?
ASHA: No, it's a bucket of very different databases that just aren't relational. Let's go one by one.
ASHA: Key-value stores. The simplest model. You put a value under a key, and get it back by key. Redis, which keeps everything in memory, and DynamoDB, which is a managed service from AWS, can both be used this way. It's extremely fast and scales very well, because each key can live on any machine. But you can only look things up by key. "Find all users in Mumbai" isn't something a pure key-value store does.
DEV: Good for sessions, caches, shopping carts.
ASHA: Exactly. Next, document databases, like MongoDB. You store documents, usually JSON, and each one can have its own shape. A document can nest data inside it. A blog post document might contain its comments as an array.
DEV: Flexible schema.
ASHA: Right. Good when your data is naturally a self-contained tree, and you usually read the whole thing at once. Like a product in a catalog, with very different attributes for a shirt versus a laptop. The trade-off: relationships across documents are weaker. Joins are limited, and if you nest too much, documents get huge.
DEV: Next.
ASHA: Wide-column stores, like Cassandra, ScyllaDB, and in a way Bigtable and HBase. Data is organized by a partition key, and within each partition, rows are sorted by a clustering key. They're designed for very high write throughput across many machines.
DEV: Like chat messages.
ASHA: Classic example. Partition key: the conversation ID. Clustering key: the message timestamp. All messages for one chat live together, sorted by time. "Give me the last fifty messages in this chat" is one fast read from one partition. And writes spread across the whole cluster.
DEV: What's the catch?
ASHA: You design tables around your queries, up front. Queries that don't match the partition key are expensive or impossible. No joins. And consistency is tunable but often eventual by default. Discord famously stored messages in Cassandra and later moved to ScyllaDB, which is a compatible database, for exactly this kind of workload.
DEV: Graph databases?
ASHA: Neo4j and others. Data is nodes and edges. Great for queries that follow many relationships. "Friends of friends who like jazz and live in Pune." In interviews, they come up less than you'd think. Even social networks often store their graphs in sharded relational or key-value stores, because the common queries are simple, like "who does this user follow."
DEV: And the specialists?
ASHA: A few worth knowing. Search engines like Elasticsearch, for full-text search and filtering. Time-series databases, like InfluxDB or TimescaleDB, for metrics and sensor data. Columnar data warehouses, like BigQuery, Snowflake, or ClickHouse, for analytics over huge amounts of data. And vector databases for AI similarity search.
DEV: These usually sit next to the main database, not instead of it.
ASHA: Exactly. A very common architecture: Postgres as the source of truth, with data copied to Elasticsearch for search, and to a warehouse for analytics.
[pause]
## How to choose
DEV: Okay. Give me the decision process for "SQL or NoSQL?"
ASHA: I'd frame it as four questions. Question one: what are my access patterns? How will I read and write this data? If you need flexible queries, joins, and ad-hoc filtering, relational. If you have a few very predictable patterns, like "get by key" or "get latest items in this partition," key-value or wide-column can work beautifully.
DEV: Two?
ASHA: How much consistency do I need? Money, inventory, bookings: you want transactions and strong consistency. Relational is the natural fit. Feeds, likes, view counts, chat history: eventual consistency is usually fine.
DEV: Three?
ASHA: What's the scale, especially for writes? Remember, one Postgres handles a lot. If your math says a few hundred or a few thousand writes per second, relational is fine. If it says hundreds of thousands of writes per second, like a metrics system or a huge chat app, a wide-column store or sharded setup becomes attractive.
DEV: And four?
ASHA: How does the data's shape behave? Highly relational, with lots of connections and constraints: relational. Self-contained documents with variable fields: document store. Simple values by key: key-value.
DEV: And the default?
ASHA: In an interview, a great default is: "I'll use Postgres for the core data, because it gives us transactions and flexible queries, and our write volume fits on one primary." Then switch only when the numbers or access patterns push you. Interviewers generally don't care much which database you name. They care that your reason is right.
DEV: I've heard that before. Hello Interview's guides say something similar, that the reasoning matters more than the brand name.
ASHA: Right. Picking DynamoDB with a clear explanation of your partition key is just as good as picking Postgres with a clear explanation. Picking either with no reason is weak.
[pause]
## Designing for access patterns: a DynamoDB example
DEV: You mentioned designing around queries. Can we do a concrete example?
ASHA: Let's model chat in DynamoDB. In DynamoDB, every item has a partition key, and optionally a sort key. Items with the same partition key live together, sorted by sort key. You can efficiently get one item by its full key, or get a range of items within one partition.
DEV: So for messages: partition key is conversation ID, sort key is the timestamp, maybe plus the message ID to keep it unique.
ASHA: Good. Now "get the latest fifty messages in conversation X" is one query: partition X, sorted descending by sort key, limit fifty. Fast at any scale.
DEV: What about "list all conversations for user Y, most recent first"?
ASHA: That's a different access pattern, and this table can't answer it, because the partition key is conversation ID, not user ID. So you'd add another table, or a secondary index, keyed by user ID, with the conversation's last activity time as the sort key.
DEV: So each important query gets its own structure.
ASHA: Exactly. That's the mindset shift. In relational, you model the data and write queries later. In DynamoDB or Cassandra, you list your queries first and model the data to serve them. If a new query shows up later that doesn't match, you might be scanning the whole table, which is slow and expensive.
DEV: And hot partitions?
ASHA: Good thinking ahead. If one partition key gets a huge share of traffic, like one massive group chat or a celebrity's account, all that traffic lands on one partition, which lives on one machine. That's a hot partition. We'll cover fixes in the sharding episode. The short version: choose keys with many distinct values and even traffic, and split the hottest keys if needed.
[pause]
## How data is stored: B-trees and LSM trees
DEV: Okay, under the hood. How does a database actually store data on disk?
ASHA: There are two dominant designs, and knowing them helps you explain why some databases are great at writes and others at reads. B-trees and LSM trees.
DEV: B-trees first.
ASHA: A B-tree is a balanced tree of fixed-size pages on disk, often a few kilobytes each. The top page points to ranges of keys in child pages, which point to narrower ranges, down to leaf pages with the actual data or pointers to it. Because the tree is very wide, each page can point to hundreds of children, even a billion keys fit in a tree only a few levels deep.
DEV: So finding any key is just a few page reads.
ASHA: Exactly. Three or four levels, and the top levels are usually cached in memory, so a lookup is often one or two disk reads. Range queries are also efficient, because keys are sorted, so you find the start and walk forward. Postgres and MySQL use B-trees for their tables and indexes.
DEV: And writes?
ASHA: To update a key, you find its page and modify it in place. If the page is full, it splits. That means lots of small random writes to disk. On modern SSDs that's okay, but it limits very high write throughput.
DEV: And LSM trees?
ASHA: Log-structured merge trees. The idea is: never update in place. New writes go into an in-memory sorted structure, plus an append-only log for durability. When the in-memory part fills up, it's flushed to disk as a sorted, immutable file. Over time you get many such files. In the background, the database merges them together, discarding old versions. That's called compaction.
DEV: So writes are always fast sequential appends.
ASHA: Exactly, which makes LSM trees excellent for write-heavy workloads. Cassandra, ScyllaDB, RocksDB, and many others use them. The cost shows up on reads. A key might be in memory, or in any of several files on disk. So reads may check multiple places. To help, each file has a Bloom filter, a small structure that can say "this key is definitely not in this file," so most files are skipped.
DEV: And compaction costs something too.
ASHA: It uses disk bandwidth and CPU in the background, and can cause latency spikes if it falls behind. So, the one-sentence summary for interviews: B-trees are balanced for reads and writes, great for general-purpose relational workloads. LSM trees favor high write throughput, which is why write-heavy stores like Cassandra use them.
DEV: That's a nice thing to drop when justifying Cassandra for chat or metrics.
ASHA: Exactly. "Cassandra's LSM-based storage turns writes into sequential appends, which suits our twenty thousand messages per second." That sounds like understanding, not memorization.
[pause]
## Indexes: the basics
ASHA: Now, indexes. This is a topic where a little depth goes a long way in interviews.
DEV: Start with the basics. What is an index?
ASHA: An index is an extra data structure that lets you find rows by some column without scanning the whole table. Like the index at the back of a book. Without it, to find every mention of "caching," you'd read every page. With it, you jump straight to the right pages.
DEV: And without an index, the database does a full table scan.
ASHA: Right. On ten rows, nobody cares. On a hundred million rows, a full scan might take minutes and crush the database. Many real production incidents are just "someone ran a query on a column with no index."
DEV: So why not index every column?
ASHA: Because indexes aren't free. Every index takes storage. And every write must update every index on that table. Insert a row into a table with ten indexes, and you're really doing eleven writes. So indexes speed up reads and slow down writes. You index the columns you actually query by.
DEV: What kind of index is the default?
ASHA: A B-tree index, the same structure we just talked about, built on the indexed column, pointing to the rows. It supports exact lookups, like "email equals x," and range queries, like "created after Monday," and sorting by that column.
DEV: And hash indexes?
ASHA: Hash indexes only support exact matches. They can be slightly faster for that one thing, but no ranges, no sorting. B-tree is the right default.
[pause]
## Indexes: composite, covering, and the leftmost rule
DEV: What about queries on more than one column?
ASHA: Composite indexes. An index on two or more columns, in a specific order. Say you often run "get posts by user forty-two, newest first." A composite index on user ID, then created at, is perfect. The index is sorted first by user ID, and within each user, by time. So the database jumps to user forty-two's section and reads the latest entries in order.
DEV: Does the order of columns matter?
ASHA: A lot. It's called the leftmost prefix rule. An index on user ID then created at helps queries that filter on user ID, or on user ID and created at. It does not help a query that only filters on created at, because the index is sorted by user first. Like a phone book sorted by last name, then first name. Great for finding all the Sharmas. Useless for finding everyone named Priya.
DEV: That's a good analogy. And covering indexes?
ASHA: If the index contains all the columns a query needs, the database can answer from the index alone, without touching the table. That's a covering index, and it can make hot queries much faster. You can add extra columns to an index just for this purpose.
DEV: So for a feed query that needs post ID, user ID, and created at, an index containing all three answers it directly.
ASHA: Exactly. In an interview, a sentence like "we'll have a composite index on user ID and created at, so fetching a user's recent posts is a single index range scan" is a very good sign.
[pause]
## Special indexes: full-text and geospatial
DEV: What about search? Like finding posts that contain the word "sunset."
ASHA: A normal B-tree index can't help with "contains this word somewhere in the text." For that, you need an inverted index. It maps each word to the list of documents containing it. "Sunset" points to posts one, seven, and nine thousand. Search engines like Elasticsearch are built around inverted indexes, plus ranking, typo tolerance, and language analysis.
DEV: Postgres can do some of that too.
ASHA: It has built-in full-text search, which is fine for modest needs. For serious search at scale, people copy data into Elasticsearch or OpenSearch. And here's an important design point. That copy is eventually consistent. Usually, changes flow from the main database to the search index through change data capture, which reads the database's log of changes and streams them out. So a new post might take a second or two to become searchable.
DEV: Which is usually fine.
ASHA: Usually totally fine. Just say it. "Search is eventually consistent, with about a second of lag, which is acceptable for this product."
DEV: And maps? "Find restaurants within two kilometers."
ASHA: Geospatial indexes. A normal index on latitude and longitude separately doesn't work well, because you need both at once. Common approaches: geohashing, which turns a location into a string where nearby places share a prefix, so you can use a normal index on the prefix. Quadtrees, which split the map into squares recursively, with more subdivision in dense areas. And R-trees, which group nearby shapes into bounding boxes. PostGIS in Postgres uses R-tree style indexes. Redis also has geospatial commands built on geohashes.
DEV: That'll matter for the Uber episode.
ASHA: It will. For now, just know: location search needs a special index, and geohashes, quadtrees, and PostGIS are the names to know.
[pause]
## Transactions and ACID
ASHA: Last big part. Transactions. What happens when multiple things need to happen together, and when many people do things at the same time.
DEV: ACID.
ASHA: Let's actually understand it rather than recite it. A transaction is a group of operations that the database treats as one unit. The classic example is a money transfer. Subtract a hundred from account A, add a hundred to account B. You never want just one of those to happen.
ASHA: A is atomicity. All or nothing. If anything fails midway, everything is rolled back, as if it never happened.
ASHA: C is consistency. The database moves from one valid state to another, respecting your rules, like "balance can't go negative." Honestly, this one is partly the application's job.
ASHA: I is isolation. Concurrent transactions shouldn't interfere with each other in confusing ways. This is the subtle one, and we'll spend time on it.
ASHA: D is durability. Once committed, it survives crashes.
DEV: And NoSQL databases often have weaker transactions.
ASHA: Historically, yes. Many offered atomicity only for a single item or a single partition. Some have added multi-item transactions, like DynamoDB, with limits. That's a big reason relational databases are the default for money and bookings.
[pause]
## Isolation: what goes wrong when things happen at once
DEV: Okay, isolation. Why is it subtle?
ASHA: Because perfect isolation, where every transaction behaves as if it ran alone, one after another, is expensive. So databases offer weaker levels that are faster but allow certain anomalies. You need to know which anomalies, because they cause real bugs.
DEV: Let's hear the anomalies.
ASHA: First, the dirty read. Transaction A changes a row but hasn't committed. Transaction B reads that uncommitted change. Then A rolls back. B has acted on data that never existed. Almost every real database prevents this by default.
DEV: Second?
ASHA: Non-repeatable read. Within one transaction, you read a row twice and get different values, because someone else committed a change in between. Imagine generating a report that reads your balance at the start and at the end, and they don't match.
DEV: Third?
ASHA: Lost update. This one bites people constantly. Two requests both read a counter, say the like count is ten. Both add one in application code. Both write back eleven. One like is lost.
DEV: Oh, that's the classic read-modify-write bug.
ASHA: Exactly. And the fourth is write skew, which is sneakier. Two transactions each read the same data, make a decision based on it, and write to different rows. Each write is fine alone, but together they break a rule.
DEV: Example?
ASHA: A meeting room booking system with a rule: no overlapping bookings. Two people at the same moment check whether the room is free from two to three. Both see it's free. Both insert a booking. They inserted different rows, so neither saw a conflict. Now the room is double-booked.
DEV: Ouch. And that looks exactly like the Ticketmaster problem.
ASHA: It's the core of every booking problem. Keep it in mind.
[pause]
## Isolation levels in practice
ASHA: Now, the isolation levels. Read committed: you only see committed data, so no dirty reads. But non-repeatable reads, lost updates, and write skew can happen. This is the default in Postgres.
DEV: Interesting, the default allows lost updates.
ASHA: Yes, which surprises people. Next, snapshot isolation, which Postgres calls repeatable read. Each transaction sees a consistent snapshot of the database as of when it started. Reports become consistent. Postgres also detects some lost updates at this level and aborts one of the transactions. But write skew can still happen.
DEV: And MySQL?
ASHA: MySQL's InnoDB engine defaults to its own version of repeatable read. The details differ between databases, which is why you should test rather than assume. Finally, serializable: the strongest. The database guarantees the result is as if transactions ran one at a time. It prevents write skew too. Postgres implements this efficiently with something called serializable snapshot isolation, which aborts transactions that would conflict, so your app must retry them.
DEV: So why not always use serializable?
ASHA: It costs performance, and under heavy contention, lots of transactions get aborted and retried. So most systems use the default level, and handle the dangerous cases explicitly.
[pause]
## Handling concurrency: locks and versions
DEV: How do you handle them explicitly?
ASHA: Three main tools. One, atomic operations. For the like counter, don't read, add, and write back in your code. Tell the database to do it in one statement: "update posts, set likes equal likes plus one, where ID is one two three." The database handles it safely.
DEV: Simple and effective.
ASHA: Two, pessimistic locking. Before reading something you plan to change, lock it. In SQL, "select ... for update." Anyone else trying to lock the same rows waits until you commit. It's simple and safe, but under heavy contention, people queue up, and you must watch for deadlocks, where two transactions wait on each other forever.
DEV: And three?
ASHA: Optimistic concurrency control. Don't lock. Add a version number to each row. Read the row and its version. When you write, say "update this row, set version to six, where version is still five." If someone else changed it first, the version is no longer five, zero rows are updated, and you know you lost the race. Then you retry or tell the user.
DEV: When do I use which?
ASHA: Optimistic is great when conflicts are rare, like editing your own profile. No locks held, high throughput. Pessimistic is better when conflicts are frequent and retries would be wasteful, like many people grabbing seats in the same section of a hot concert.
DEV: And for the meeting room write skew?
ASHA: Options. Use serializable isolation for that transaction. Or lock something that represents the room and time slot, so the second transaction waits. Or best of all, use a database constraint. Postgres even has exclusion constraints that can forbid overlapping time ranges for the same room. If you can push the rule into a constraint, the database guarantees it for you.
DEV: And for seats, a unique constraint on event plus seat in the bookings table does the same.
ASHA: Exactly. Two inserts for the same seat, and the database rejects the second. That's a really strong answer in a booking interview, and we'll build on it in the patterns and case study episodes.
[pause]
## Changing your data safely: schema migrations
DEV: Something nobody talks about in interviews, but happens all the time at work. Changing the schema.
ASHA: It's a lovely senior-sounding detail, and it's very practical. Say you want to rename a column from "name" to "display name," on a table with two hundred million rows, without downtime.
DEV: If I just rename it, every running app server that still uses "name" breaks instantly.
ASHA: Exactly. Because deploys aren't instant, old and new code run side by side for a while. So you use the expand and contract approach. Step one, expand. Add the new column, without removing the old one. Step two, deploy code that writes to both columns. Step three, backfill. Copy old values into the new column, in small batches, so you don't lock the table or overload the database. Step four, switch reads to the new column. Step five, contract. Once nothing uses the old column, drop it.
DEV: Five steps to rename a column.
ASHA: Five boring, safe steps instead of one exciting outage. And two other gotchas. Adding an index to a huge table can lock writes for a long time, so you use options like Postgres's "create index concurrently." And big backfills should be throttled, because they compete with real traffic.
DEV: That also connects to the API versioning idea. Add first, remove later.
ASHA: Same principle at a different layer. Never break the old thing until nothing depends on it.
[pause]
## Worked example: the data layer for a food delivery app
ASHA: Let's put the whole episode together with one design. A food delivery app, like Swiggy or Zomato. Customers browse restaurants, place orders, and track delivery. Let's design only the data layer, and justify every choice.
DEV: Okay. Core entities first. Customers, restaurants, menu items, orders, order items, delivery partners, and payments.
ASHA: Good. Now go through them by access pattern and consistency.
DEV: Orders and payments are money. They need transactions. When an order is placed, I create the order, its items, and a pending payment record, all atomically. So Postgres for orders and payments. The write rate: say five million orders a day. Divided by a hundred thousand, fifty orders a second on average, maybe a few hundred at dinner peak. Easily one primary.
ASHA: Indexes?
DEV: Orders by customer, newest first, for the "my orders" page. So a composite index on customer ID and created at. Orders by restaurant and status, for the restaurant's dashboard of active orders. So an index on restaurant ID and status.
ASHA: Good. What about restaurants and menus?
DEV: Menus are read a lot, written rarely. Each restaurant's menu is a natural document: categories, items, options, add-ons, all with different shapes. I could store it as a JSON column in Postgres, or in a document store. Either way, I'd cache menus heavily, maybe in Redis, because the same menu is read thousands of times between edits.
ASHA: And search? "Biryani near me, open now, under thirty minutes."
DEV: That's full-text plus geography plus filters. I'd copy restaurant and dish data into Elasticsearch, which handles text, geo-distance filters, and ranking together. Fed by change data capture from Postgres, so it lags by a second or two. Fine for search.
ASHA: Delivery partner locations?
DEV: That's very different. Say a hundred thousand active partners, each sending a location every five seconds. That's twenty thousand writes a second, and I only care about the latest location. That doesn't belong in Postgres. I'd keep current locations in Redis, using its geospatial commands to find nearby partners. And if I need location history for analytics, stream it through Kafka into a warehouse.
ASHA: Order status updates, like "picked up" and "arriving"?
DEV: The status itself is part of the order in Postgres, updated in a transaction. The live map and status updates to the customer go over server-sent events, since they only flow from server to client.
ASHA: That's a really good answer, and look at what you did. You didn't pick one database for everything. Postgres for transactional data. Cached documents for menus. Elasticsearch for search. Redis for fast-changing locations. A warehouse for analytics. Each one chosen by access pattern, consistency need, and write rate.
DEV: And each one earns its place.
ASHA: Exactly. Though for a mid-level interview, you'd keep it to the parts the interviewer cares about. If they asked about tracking, focus on locations. If they asked about ordering, focus on transactions.
[pause]
## Practice: choose and justify
ASHA: Practice. I'll describe a system, and you choose the database and say why. Listener, answer out loud first.
ASHA: One. An e-commerce order system. Orders, payments, inventory.
DEV: Postgres. Orders and inventory need transactions. When someone buys, I need to decrement stock and create the order atomically, and never oversell. The write rate for orders is moderate, so one primary is fine, with read replicas for order history pages.
ASHA: Two. Storing every click event from a website with fifty million daily users, for analytics later.
DEV: That's write-heavy and append-only, and I'll query it in aggregate. I'd send events through Kafka into a columnar warehouse like ClickHouse or BigQuery. If I needed fast lookups of recent events per user, Cassandra with user ID as the partition key and timestamp as the clustering key.
ASHA: Three. A product catalog where a phone has fifty attributes, and a T-shirt has five completely different ones.
DEV: The variable attributes fit a document model. MongoDB would work. Or Postgres with a JSON column for the attributes, and normal columns for shared fields like price and name, and Elasticsearch for search and filtering across products.
ASHA: Four. The like count on posts keeps losing likes under heavy traffic. Why, and how do you fix it?
DEV: It's a lost update. Two requests read the same count and write back the same plus-one. Fix it with an atomic increment in the database. And if a single post gets massive traffic, like a viral post, I might count likes in Redis with atomic increments and flush to the database periodically.
ASHA: All four strong. Notice the pattern: access patterns, consistency needs, write volume, data shape.
[pause]
## Recap
DEV: Recap time.
ASHA: Databases give you durability, querying, concurrency, and constraints. Different databases trade these off differently.
DEV: Model your data from the core entities. Start normalized: each fact in one place. Denormalize hot read paths on purpose, like a like count, and say why.
ASHA: Relational, like Postgres, is the best default: SQL, joins, transactions, constraints, and one machine goes a long way. Its weakness is scaling writes across many machines. Distributed SQL exists for global, strongly consistent needs.
DEV: Key-value for lookups by key. Document stores for self-contained, variable-shaped data. Wide-column stores like Cassandra for huge write volumes with known query patterns. Search engines, time-series databases, warehouses, and vector databases as specialists next to your main database.
ASHA: Choose with four questions: access patterns, consistency needs, write scale, and data shape. In DynamoDB or Cassandra, design tables around queries, choose partition keys with many values and even traffic.
DEV: B-trees: balanced reads and writes, used by Postgres and MySQL. LSM trees: fast sequential writes, with compaction and Bloom filters, used by Cassandra and RocksDB.
ASHA: Indexes make reads fast and writes slower. B-tree by default. Composite indexes follow the leftmost prefix rule. Covering indexes answer queries from the index alone. Inverted indexes for text search. Geohashes, quadtrees, and PostGIS for location. Search copies are eventually consistent through change data capture.
DEV: ACID: atomic, consistent, isolated, durable. Anomalies: dirty reads, non-repeatable reads, lost updates, and write skew. Postgres defaults to read committed.
ASHA: Handle concurrency with atomic updates, pessimistic locks like select for update, optimistic version checks, and best of all, database constraints like unique keys.
DEV: Next episode: caching. Cache-aside versus write-through, eviction policies, the very hard problem of invalidation, cache stampedes, and CDNs.
ASHA: Before then, think about an app you've built at work. What's its slowest query, and what index would fix it? See you next time.
