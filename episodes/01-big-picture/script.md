# Episode 01 — The big picture: how you're graded, how a request travels, and the numbers to know
## Welcome
ASHA: Welcome to System Design Daily. I'm Asha.
DEV: And I'm Dev. If you're listening with earbuds in while you work, cook, walk, or commute, good. That's exactly what this show is built for.
ASHA: This is a long-form course. Each episode is about forty-five minutes to an hour, and together they take you from zero to genuinely strong at system design.
DEV: Strong enough to walk into an interview and actually enjoy it. That's the goal.
ASHA: The way we'll do it is simple. I'll explain. Dev will ask the questions you'd probably ask if you were sitting here. And every so often we'll stop and practice, the way you would in a real interview.
DEV: And I'll be honest. I'm not pretending to be a beginner. I've been an engineer for a few years. I've built APIs, I've used databases, I've deployed things. But when someone says "design Instagram," my brain still goes a bit blank.
ASHA: That's very normal. Most engineers spend their days inside one part of a system. A feature, a service, a team's corner of the codebase. System design asks you to zoom out and see the whole machine. It's a different muscle.
DEV: So today is the foundation.
ASHA: Today has three parts. First, what system design actually is, and how interviewers grade it. Second, we'll follow one request from your phone all the way to a server and back, and name every piece along the way. And third, the numbers you need in your head, and how to use them to make decisions.
DEV: If you only remember one episode from this whole series, this is a good candidate.
[pause]
## What system design is
ASHA: Let's start with the basic question. Dev, what is system design?
DEV: My honest answer? Drawing boxes and arrows until someone says "but what about scale?"
ASHA: That's not wrong. But here's a better one. System design is deciding how the pieces of a software system fit together, so that it does what users need, at the size it needs to run at, while surviving the failures it will definitely have, at a cost that makes sense.
DEV: Four things there. What users need. The size. Failures. Cost.
ASHA: Exactly. And notice what's not in that definition. It's not "knowing every technology." You don't win by naming more databases than the other candidate.
DEV: So what do you win by?
ASHA: Trade-offs. Almost every decision buys you something and costs you something. A cache buys you speed and costs you freshness, because the cached copy might be out of date. A second copy of your database buys you availability, because if one dies the other is still there, but it costs you consistency, because the two copies might briefly disagree. A message queue buys you resilience and smooth load, and costs you latency and some complexity.
DEV: So there's no free lunch.
ASHA: None. The skill is knowing which trade to make, for this particular problem, and saying why out loud.
DEV: That's the phrase I want people to remember. "For this problem, and say why."
ASHA: There's a nice line at the start of the second edition of Designing Data-Intensive Applications, the book by Martin Kleppmann and Chris Riccomini. The opening chapter is literally about trade-offs in data systems. That's the theme of the whole field.
DEV: And that book is the one you'd recommend for depth?
ASHA: If you only read one book, yes. The second edition came out this year. It's not an interview book. It's an understanding book. But understanding is what makes interviews easy.
[pause]
## How the interview works and how you're graded
DEV: Okay, let's talk about the interview itself. What actually happens?
ASHA: A system design interview is usually forty-five to sixty minutes. The interviewer gives you a vague prompt. "Design a URL shortener." "Design a chat app." "Design Ticketmaster." And then you lead a conversation about how you'd build it.
DEV: And there's no answer key.
ASHA: Right. There's no single correct design. Two strong candidates can draw very different systems and both pass. The interviewer is watching how you think. Can you take a fuzzy problem, turn it into clear requirements, sketch a design that works, and then go deep on the hardest parts.
DEV: So what exactly are they scoring?
ASHA: Across the big interview guides and the company rubrics I've seen described, it comes down to four things. First, structure. Do you work through the problem in a sensible order? Or do you jump straight into drawing a database?
DEV: That's the number one mistake, from what I've read. People start drawing before they know what they're building.
ASHA: Exactly. If you don't know whether the system has a thousand users or a billion, whether it needs to be real-time or can be a few seconds behind, you can't make good choices. So you clarify first.
DEV: Second?
ASHA: Second, trade-offs. Every choice you make should come with a "because." I picked a relational database because bookings need strong consistency. I put a queue here because the confirmation email can be sent a few seconds later, and I don't want the user waiting on it.
DEV: Third?
ASHA: Depth. Can you go deep on one or two parts? Not just "I'll add a cache." But what goes in the cache, what the key looks like, how long it lives, how it gets invalidated when the data changes, and what happens if the cache goes down.
DEV: And fourth is communication, I'm guessing.
ASHA: Yes. Can the interviewer follow you? Do you think out loud? Do you check in? Do you listen when they push back, rather than defending your first idea to the death? An interviewer can't score thinking they can't hear.
DEV: Is it different at different levels? I'm aiming for mid-level roles right now.
ASHA: It is, and that's useful to know. At mid-level, the interviewer expects solid fundamentals, a clean design that works, and sensible trade-offs. They'll usually steer the deep dives. They'll say, "okay, what happens if this server goes down?" and they want a good answer.
DEV: And at senior?
ASHA: At senior, you're expected to drive. You pick which parts to go deep on, you raise the risky areas before they ask, and you bring up operations. How do we monitor this, how do we deploy it safely. At staff level, it's even broader. You question the scope, think about migrations, and reason across teams.
DEV: So for mid-level, the bar is: get the fundamentals right, build something that works, and handle the probes well.
ASHA: Exactly. And here's a secret. If a mid-level candidate shows a few senior habits, like proactively saying "the risky part here is the hot key problem, let me address that," it really stands out.
[pause]
DEV: Has anything changed recently? I keep hearing the bar is higher.
ASHA: It is. Interview guides published this year point to a few shifts. One, the passing bar is higher. A performance that used to get an offer sometimes doesn't anymore, simply because there are more well-prepared candidates.
DEV: Great. Love that.
ASHA: Two, questions about AI infrastructure now show up in regular software engineer loops. Things like "design a system that serves a large language model," or "design a chat product like ChatGPT." Not just for machine learning roles anymore.
DEV: Interesting. And we'll have an episode on that later.
ASHA: We will. Three, interviewers are more explicitly scoring operations and cost. How would you monitor this? How would you roll back a bad deploy? Roughly what does this cost to run? And overbuilding is a red flag. If you propose five regions and twenty microservices for an app with ten thousand users, that's a point lost, not gained.
DEV: I also read that going wide without depth doesn't cut it anymore.
ASHA: Right. Two components explained deeply beat five components named and skipped. And saying "it depends" over and over without ever committing gets penalized. It's completely fine to say it depends, as long as you then say on what, and then pick one.
DEV: Something like, "it depends on whether we need strict ordering. For chat messages we do, so I'll go with..."
ASHA: Perfect. That's a committed answer with a reason.
[pause]
## The path through this course
DEV: Before we dive in, give people the map. Where are we going over the next twenty-seven episodes?
ASHA: Six phases. Phase one is foundations, seven episodes. Today is the big picture. Then scaling and APIs, databases, caching, scaling data with replication and sharding, consistency, and finally async systems and storage.
DEV: That's the vocabulary.
ASHA: Exactly. Phase two is one episode, the interview playbook. A step-by-step way to run the forty-five minutes, plus the common ways people lose points.
DEV: Phase three?
ASHA: Patterns and technologies. Patterns are problems that keep coming back in different costumes. Real-time updates. Two users fighting over the last concert ticket. Scaling reads. Scaling writes. Uploading huge files. Long-running jobs. Retrying without double-charging someone. Then two episodes on the technologies you'll name most often, like Postgres, Redis, Kafka, DynamoDB, and Elasticsearch.
DEV: Then the fun part.
ASHA: Phase four, case studies. Ten episodes of full designs. URL shortener, news feed, chat, ticket booking, crawler, ride sharing, video streaming, payments, and an AI chat product. The ones most common at mid-level are marked with a star on the website.
DEV: And then?
ASHA: Phase five, senior and staff depth. Running things in production, cost, overload, data pipelines. And phase six, mock interviews, where you'll hear full interviews played out. Dev will be the candidate.
DEV: And you'll be the interviewer.
ASHA: And yes, I will push back.
DEV: I'm already nervous.
ASHA: One more thing on how to use this. Listening builds understanding. But interviews are a performance. You have to say things out loud and draw them. So two small habits. After each episode, try to explain the main idea out loud in one minute. And once a week, take one starred case study, and sketch your own design on paper for thirty minutes before you listen to that episode. Then compare.
DEV: The gap between your sketch and the episode is exactly what you need to learn.
ASHA: Exactly.
[pause]
## Following one request: finding the server with DNS
ASHA: Okay. Part two. We're going to follow one request. You open an app on your phone, and it loads your feed. What actually happens?
DEV: It sounds simple.
ASHA: It sounds simple, but almost every box you'll ever draw in an interview sits somewhere on this path. So let's walk it, slowly.
ASHA: Step one. Your phone needs to find the server. The app knows a name, something like api dot example dot com. But the network routes traffic using numbers, called IP addresses. So the phone needs to translate the name into an address. That's DNS, the domain name system.
DEV: The internet's phone book.
ASHA: That's the classic description. In practice, your phone asks a resolver, usually run by your internet provider or a public service. If the resolver doesn't already know the answer, it walks a chain. It asks the root servers who handles dot com, then asks the dot com servers who handles example dot com, and then asks example dot com's own name servers for the address of api dot example dot com.
DEV: That sounds slow.
ASHA: It would be, every time. So everyone caches. Every DNS answer comes with a time to live, a TTL. It says, "you can remember this answer for, say, five minutes." Your phone caches it, the resolver caches it, and most lookups are answered instantly from cache.
DEV: And that's where the design implications come in.
ASHA: Right. Two big ones. First, DNS can return different answers to different people. It can hand back several addresses, so clients spread out across servers. And it can answer based on where you are, so a user in Mumbai gets an address in an Indian data center, and a user in Frankfurt gets one in Europe. That's called geo DNS, and it's how a lot of global traffic routing starts.
DEV: And the second?
ASHA: Because of caching, DNS changes are slow to spread. If a data center dies and you update DNS to point elsewhere, clients that cached the old answer will keep trying the dead address until their TTL expires. Some clients even ignore TTLs and cache longer.
DEV: So DNS alone isn't great for fast failover.
ASHA: Exactly. Which is why you usually put something smarter behind it, like a load balancer, which we'll get to.
DEV: Quick question. I've heard of anycast. Where does that fit?
ASHA: Good one. With anycast, the same IP address is announced from many locations around the world, and the internet's routing naturally sends you to the nearest one. CDNs and big DNS providers use it a lot. You don't need to explain the details in an interview. Just know that "one address, many locations, nearest one wins" is a real tool.
[pause]
## Opening a connection: TCP, UDP, QUIC, and TLS
ASHA: Step two. Your phone has an address. Now it opens a connection. Almost always, that connection is TCP.
DEV: Transmission control protocol.
ASHA: Right. TCP gives you a reliable, ordered stream of bytes. If a packet gets lost, it's sent again. If packets arrive out of order, they're put back in order. It also does flow control, so a fast sender doesn't drown a slow receiver, and congestion control, so it backs off when the network is busy.
DEV: And it starts with the handshake.
ASHA: The three-way handshake. The client says, I'd like to talk. The server says, sure, I hear you. The client says, great. That costs one round trip before any real data flows. Remember that, because round trips are the currency of latency.
DEV: And the alternative is UDP.
ASHA: UDP is the opposite philosophy. It just fires packets. No handshake, no guarantee they arrive, no ordering, no retries. It's lighter and faster, so it's used where a late packet is useless anyway. Video calls, online games, voice. If a frame of video arrives late, you don't want it resent. You want the next one. DNS lookups also use UDP, because they're tiny and quick.
DEV: So in an interview?
ASHA: Default to TCP. Only reach for UDP if you're designing something like video conferencing or a multiplayer game, where real-time media matters more than perfect delivery. And mention that browsers mostly can't use raw UDP directly, outside of things like WebRTC.
DEV: What about QUIC? I keep hearing about it.
ASHA: QUIC is a newer transport protocol built on top of UDP. It gives you TCP-like reliability, but with faster connection setup, and it handles packet loss better when you have many streams at once. HTTP version three runs on QUIC. It's great to mention as an awareness point, but you rarely need to design around it.
ASHA: Now, on top of the connection, there's TLS. That's what puts the S in HTTPS. TLS encrypts everything between your phone and the server, and it lets your phone verify it's really talking to example dot com and not an impostor.
DEV: And that needs its own handshake too.
ASHA: It does, which is another round trip or so, although modern TLS has made it faster. This is one reason connections get reused. Setting one up is expensive, so you keep it open and send many requests over it.
ASHA: One subtle point that's worth saying in interviews. Encryption protects data on the wire. It does not prove the client is honest. A user can send any request they want over a perfectly valid encrypted connection. So your server still has to validate everything. Never trust a price, a user ID, or a permission just because it arrived over HTTPS.
DEV: Like, the user ID should come from the auth token, not from the request body.
ASHA: Exactly. That's a great habit to show in the API part of an interview.
[pause]
## Sending the request: HTTP and API styles
ASHA: Step three. The connection is open and encrypted. Your phone sends an HTTP request. Something like: get, slash feed, with an authorization header carrying a token.
DEV: And HTTP is stateless.
ASHA: Yes, and this is one of the most important ideas in the whole field. Stateless means each request carries everything the server needs to handle it. The server doesn't have to remember anything about your previous requests.
DEV: Why does that matter so much?
ASHA: Because if each request stands on its own, any server can handle it. You can have one server or a thousand, put a load balancer in front, and send each request anywhere. Need more capacity? Add servers. One crashes? Send traffic to the others. That's horizontal scaling, and it starts with statelessness.
DEV: But apps obviously have state. I'm logged in. I have a shopping cart.
ASHA: Right. The trick is to move that state out of the application servers and into somewhere shared. A database, a cache like Redis, or into the token the client carries. The servers stay stateless. The state lives in a place built for it.
DEV: And HTTP versions. One point one, two, three. Do I need to care?
ASHA: A little. HTTP one point one sends one request at a time per connection, so browsers open several connections in parallel. HTTP two lets many requests share one connection at the same time, called multiplexing, and compresses headers. HTTP three does the same thing on top of QUIC, which avoids one lost packet holding up every stream. In an interview, a single sentence is enough. "We'll use HTTP two between services so we can multiplex requests over a few long-lived connections."
DEV: And the style of API. REST, GraphQL, gRPC.
ASHA: REST is resources and verbs. Get a post, create a post, delete a post. URLs are nouns, like slash posts slash one two three. It's simple, it's understood by everyone, it caches well, and it's what you should use in interviews unless you have a reason not to.
DEV: GraphQL?
ASHA: GraphQL lets the client ask for exactly the fields it needs, in one request. It shines when you have many different clients, say a web app, an iPhone app, and a smartwatch app, all wanting different shapes of the same data. It solves over-fetching, getting more than you need, and under-fetching, needing many round trips. But in an interview with fixed requirements, the benefits can be murky, so don't reach for it by default.
DEV: And gRPC.
ASHA: gRPC uses a compact binary format called protocol buffers, over HTTP two. The messages are much smaller than JSON, and it's fast, with strongly typed contracts between services. That makes it great between your own internal services. But browsers don't support it directly, so it's not what your public API usually looks like.
DEV: So: REST on the outside, gRPC on the inside, GraphQL when clients differ a lot.
ASHA: That's a solid rule of thumb. And remember, in an interview you only spend a few minutes on the API. Sketch four or five endpoints that map to the main features, and move on.
[pause]
## Load balancers: layer four and layer seven
ASHA: Step four. Before your request hits an application server, it usually hits a load balancer. There are two kinds worth knowing.
DEV: Layer four and layer seven.
ASHA: Right. The numbers come from the old networking model with seven layers, but you don't need the whole model. Layer four is the transport level, TCP and UDP. Layer seven is the application level, HTTP.
ASHA: A layer four load balancer works at the connection level. It looks at IP addresses and ports, picks a server, and pipes the whole connection through to that server, without reading what's inside. It's very fast and cheap, and it keeps one connection pinned to one server for its whole life.
DEV: Which is what you want for WebSockets.
ASHA: Exactly. Long-lived connections love layer four. A layer seven load balancer, on the other hand, actually understands HTTP. It ends your connection, reads the request, and makes a decision based on what's inside. It can send slash images to one group of servers and slash api to another, route based on headers or cookies, add authentication checks, do rate limiting, and act a lot like an API gateway.
DEV: More flexible, more work.
ASHA: Right, it uses more CPU, but it's the usual choice for normal web traffic. Examples you can name: NGINX, HAProxy, Envoy, or a cloud load balancer like the ones AWS provides.
DEV: How does it choose which server gets the request?
ASHA: A few common algorithms. Round robin, which just takes turns. Simple and fine when requests are similar. Least connections, which picks the server with the fewest active connections. That's great when connections are long-lived, like server-sent events or WebSockets, because round robin could pile them all on a few servers over time. Least response time, which favors the fastest server. And hashing, where you hash something like the user ID or IP address, so the same user keeps landing on the same server.
DEV: When would I want that stickiness?
ASHA: When a server holds something useful for that user. A warm local cache, or an open connection. But be careful. Stickiness fights against statelessness. If that server dies, the user's stuff goes with it. So prefer to keep state elsewhere, and use stickiness as an optimization, not a requirement.
ASHA: The last piece is health checks. The load balancer regularly pings each server. At layer four, it checks whether the server accepts connections. At layer seven, it can call a health endpoint and check for a proper response. If a server fails, it's taken out of rotation automatically.
DEV: And the load balancer itself? Isn't that a single point of failure?
ASHA: Great interview question. In practice, load balancers run as redundant pairs or fleets, and cloud load balancers are managed services built to be highly available. In an interview, you can say, "the load balancer is a managed, redundant service," and move on, unless the interviewer wants to dig in.
[pause]
## Inside the data center: the life of a feed request
DEV: Okay, the request made it to an application server. Then what?
ASHA: Let's keep following it, because this is the shape of almost every system you'll design. The app server first checks your token. Who are you, and are you allowed to do this? Often that's just verifying a signature on the token, so it's fast and doesn't need a database call.
DEV: Then it needs the actual feed.
ASHA: Right. So it asks a cache first, maybe Redis. "Do I already have the feed for user forty-two?" If yes, that's a cache hit. It comes back in around a millisecond.
DEV: And if not?
ASHA: Cache miss. Now it goes to the database. Maybe it fetches the list of people you follow, then their recent posts, sorts them, picks the top fifty. That might take tens of milliseconds, or much more if it's not well designed. Then it puts the result in the cache for next time, and returns it.
DEV: That's the cache-aside pattern, right?
ASHA: Exactly. Check the cache, on a miss read the database, then fill the cache. It's the default caching pattern, and we'll spend a whole episode on caching.
DEV: And the images in the feed?
ASHA: Those don't come from your app servers at all. The feed contains URLs pointing to image files stored in object storage, something like Amazon S3, and served through a CDN, a content delivery network. Your phone fetches them directly from a CDN server that's probably in your city.
DEV: So the app server deals with small JSON, and the heavy bytes go a completely different way.
ASHA: That's a key insight. Keep big files away from your application servers and your database. Store them in blob storage, serve them through a CDN, and keep only the metadata, like who uploaded it and where it lives, in your database.
DEV: And anything slow, like sending notifications?
ASHA: Gets pushed onto a queue. If you post a photo, the app server saves it, puts a message on a queue saying "new post by user forty-two," and responds to you right away. Workers pick up that message later and do the slow stuff, like notifying followers or generating thumbnails.
DEV: So the basic skeleton is: client, load balancer, stateless app servers, cache, database, blob storage with a CDN, and a queue with workers.
ASHA: That skeleton, with variations, covers a huge share of interview designs. Learn to draw it in your sleep.
[pause]
## Live updates: polling, long polling, server-sent events, and WebSockets
DEV: Okay, so far everything is request and response. The client asks, the server answers. But what about live updates? A new chat message. A driver's car moving on the map. A stock price ticking.
ASHA: This is a favorite interview topic, and it's one where a clear answer really impresses. You have four options, from simplest to most powerful.
ASHA: One, plain polling. The client asks every few seconds, "anything new?" Usually the answer is no. It's simple, it works everywhere, and it uses normal HTTP, so all your existing infrastructure handles it. But it's wasteful, because most requests return nothing, and updates are delayed by up to the polling interval.
DEV: For something like checking whether a report finished generating, every five seconds, that's totally fine.
ASHA: Totally fine. Don't over-engineer it. Two, long polling. The client asks, and the server holds the request open until there's something new, or until a timeout, say thirty seconds. When the response comes, the client immediately asks again. It feels much more real-time, and it's still plain HTTP.
DEV: But you're holding lots of open requests.
ASHA: Yes, and each update needs a fresh request, so with frequent updates it gets chatty. Three, server-sent events. The client opens one HTTP request, and the server never really finishes the response. It keeps writing messages into it, one after another, whenever there's something new.
DEV: One direction only.
ASHA: Right, server to client. And it has a nice built-in feature. If the connection drops, the browser automatically reconnects, and tells the server the ID of the last message it received, so the server can resend what was missed.
DEV: That sounds perfect for things like live scores, notifications, or streaming text from a chatbot.
ASHA: That's exactly where it's used. A lot of AI chat products stream their answers token by token over server-sent events. Four, WebSockets. The connection starts as a normal HTTP request, then upgrades into a persistent two-way channel. Both sides can send messages any time, with very little overhead per message.
DEV: So why not always use WebSockets? They sound the most powerful.
ASHA: Because power has a price. WebSockets are stateful. Each open socket lives on one specific server. So now you need to track which user is connected to which server, so that when a message arrives for user forty-two, you know where to deliver it. Every piece of infrastructure in the path, load balancers, proxies, firewalls, needs to support them. Deploys get trickier because restarting a server drops all its connections. And holding millions of them open costs real memory.
DEV: So use them when you truly need two-way, low-latency traffic.
ASHA: Exactly. Chat, multiplayer games, collaborative editing. If data only flows down to the client, server-sent events are usually simpler. If updates are rare and a few seconds of delay is fine, polling is simplest of all.
DEV: That's a great line to say in an interview. "We only need server to client, so I'll use server-sent events instead of WebSockets."
ASHA: And then you've shown the interviewer you know the options and their costs, which is exactly what they want.
DEV: One question. With WebSockets, if user A is connected to server one and user B to server two, how does A's message reach B?
ASHA: Great question, and you'll see it in the chat episode. The short version is: the servers need a way to talk to each other. A common approach is a pub-sub system, like Redis pub-sub or Kafka. Server one publishes "message for user B," and whichever server holds B's connection is subscribed and delivers it.
[pause]
## Distance, regions, and CDNs
ASHA: Now, physics. Because no amount of clever code beats it.
DEV: The speed of light.
ASHA: Light in fiber-optic cable travels at roughly two hundred thousand kilometers per second, about two thirds of its speed in a vacuum. New York to London is about fifty-six hundred kilometers. So a single round trip can never be faster than about fifty-six milliseconds. In practice, with real cable routes and equipment, it's more like seventy to eighty.
DEV: And from India to the US?
ASHA: Typically two hundred milliseconds or more for a round trip. Now remember the handshakes. TCP needs a round trip, TLS needs about another. So before any data flows on a brand new connection, you might have spent several hundred milliseconds just on the distance.
DEV: That's why connection reuse matters so much.
ASHA: Exactly. Inside one data center, a round trip is well under a millisecond. Across availability zones in the same region, a millisecond or two. Across the world, a hundred milliseconds or more. That's why global apps put servers in multiple regions near their users, and put static content on a CDN.
DEV: Talk a bit more about CDNs.
ASHA: A CDN is a network of servers spread across many cities, called edge servers. When a user requests an image or a video chunk, the request goes to the nearest edge. If the edge has a copy, it serves it immediately. If not, it fetches it once from your origin, keeps a copy, and serves everyone nearby after that.
DEV: So it's a giant geographically distributed cache.
ASHA: Exactly that. It cuts latency for users, and it massively reduces load on your own servers. It works best for content that's the same for everyone and doesn't change much. Images, videos, JavaScript files, style sheets. Some CDNs can also cache API responses or run small bits of code at the edge.
DEV: And for dynamic data, like your personal feed?
ASHA: That's where regional deployments come in. You run your app servers and data in several regions, and route users to the nearest one. The hard part, which we'll cover in the senior episodes, is keeping data consistent across regions. For now, remember: distance costs real milliseconds, CDNs fix it for static content, and regions fix it for dynamic content at the cost of complexity.
[pause]
## When things fail: timeouts, retries, idempotency, and circuit breakers
DEV: Last piece of the request journey. Things fail. Networks drop packets, servers crash, databases get slow. What do we say about that?
ASHA: Four tools you should be able to explain in your sleep. First, timeouts. Never wait forever on another service. If you call the payment service and it hangs, your request hangs, your thread is stuck, and soon all your threads are stuck. Every network call needs a timeout.
DEV: How long?
ASHA: Based on how long that call normally takes, plus some margin. If a call normally takes fifty milliseconds, a timeout of a few hundred milliseconds or a second is reasonable. Not thirty seconds.
DEV: Second?
ASHA: Retries. Many failures are temporary. A blip in the network, a server restarting. Trying again often works. But retries done badly can make things much worse.
DEV: How?
ASHA: Imagine a service gets overloaded and starts failing. Every client retries immediately. Now it's getting twice the traffic, and fails even harder. Everyone retries again. That's a retry storm. So you use exponential backoff. Wait a little before the first retry, then twice as long, then twice as long again. And you add jitter, a bit of randomness to each wait, so thousands of clients don't all retry at the exact same instant.
DEV: And you cap the number of retries.
ASHA: Always. Three tries is common. Third tool: idempotency. You should only retry operations that are safe to repeat.
DEV: Like reading data is always safe.
ASHA: Right. But "charge this card ten dollars" is not naturally safe. If the first request actually succeeded but the response got lost, a retry charges the customer twice.
DEV: That's a very bad day.
ASHA: So you make it idempotent, meaning doing it twice has the same effect as doing it once. The usual trick is an idempotency key. The client generates a unique ID for the operation and sends it with every attempt. The server records which keys it has already processed. If it sees the same key again, it just returns the original result instead of charging again.
DEV: Payment APIs do exactly this.
ASHA: They do. It's a great detail to bring up in any design that involves money, bookings, or anything you can't do twice. Fourth tool: circuit breakers.
DEV: Like in your house.
ASHA: Same idea. If a downstream service keeps failing, stop calling it for a while. The breaker opens, and calls fail fast immediately instead of waiting for timeouts. After a pause, it goes half-open and lets one test request through. If that works, it closes and normal traffic resumes. If not, it stays open a bit longer.
DEV: And the point is to stop one sick service from dragging down everything that depends on it.
ASHA: Exactly. Cascading failures are how small outages become big ones. Timeouts, backoff with jitter, idempotency, and circuit breakers are the standard defense. And in an interview, when they ask "what happens if this service is slow?", these are your words.
[pause]
## The numbers that matter: the latency ladder
ASHA: Okay. Part three. Numbers. Dev, you told me this used to be the part you dreaded.
DEV: Very much. I always felt like I'd be caught out not knowing some exact figure.
ASHA: Here's the good news. You don't need many numbers. You need maybe a dozen, roughly right, and the habit of using them to make decisions. Nobody's checking your third decimal place.
ASHA: Let's start with speed. Think of it as a ladder, where each step is a lot slower than the one before.
ASHA: Bottom step, memory. Reading from RAM takes around a hundred nanoseconds. For our purposes, instant.
ASHA: Next step, a fast SSD. A random read takes somewhere in the range of tens to around a hundred microseconds. Roughly a thousand times slower than memory, but still very fast.
ASHA: Next, the network inside a data center. A round trip between two machines is well under a millisecond. Across availability zones in the same region, around one to two milliseconds.
ASHA: And at the top of the ladder, crossing the world. Between regions, fifty to a hundred and fifty milliseconds, sometimes more.
DEV: So nanoseconds, microseconds, under a millisecond, and then tens to hundreds of milliseconds.
ASHA: Exactly. Now, two practical numbers built on that ladder. A cache lookup in Redis takes about a millisecond, mostly network time. A database query that misses its cache and has to do real work might take twenty to fifty milliseconds, sometimes much more for complex queries.
DEV: And that gap is the entire reason caches exist.
ASHA: That's it. And here's how it shows up in a design. Say your target is that the feed loads in under two hundred milliseconds. If your request does three sequential database queries at fifty milliseconds each, you've used a hundred and fifty of your two hundred on the database alone.
DEV: And if one of those calls crosses an ocean, you're done.
ASHA: Exactly. So you parallelize calls where you can, cache the hot stuff, and keep the critical path inside one region.
[pause]
## How much one machine can handle
ASHA: Now capacity. How much can one machine actually do? This is where many candidates are surprisingly out of date.
DEV: Out of date how?
ASHA: A lot of interview advice was written years ago, when machines were much smaller. So people learned rules like "shard your database once it hits a hundred gigabytes." Today, you can rent a single cloud server with hundreds of gigabytes of memory, and some of the biggest ones have terabytes of RAM. Local SSDs can hold tens of terabytes.
DEV: So the rules moved.
ASHA: A lot. Here are working numbers to carry around. These are rough, and they depend on the workload, but they're the right order of magnitude.
ASHA: One well-tuned Postgres database can comfortably hold a few terabytes of data, and handle on the order of tens of thousands of simple queries per second. Writes are usually what hurts first. If you're under roughly ten thousand writes per second, one primary database with a few read replicas is often fine.
DEV: That's a lot more than I'd have guessed.
ASHA: Most people guess low. Next, Redis. A single Redis node can do on the order of a hundred thousand operations per second, at about a millisecond each. Its main limit is memory, since it keeps everything in RAM.
DEV: Kafka?
ASHA: A single Kafka broker can handle hundreds of thousands to around a million small messages per second, and a cluster scales far beyond that. And an application server can hold a huge number of open connections. Tens of thousands to over a hundred thousand, depending on how much work each connection does.
DEV: So one database, one cache, and a handful of app servers can handle a lot more than people think.
ASHA: They really can. And the lesson experienced interviewers keep repeating is this. Old numbers lead to over-engineering. If you shard a database that holds a hundred gigabytes, you've added real complexity, like cross-shard queries and painful rebalancing, to solve a problem you don't have.
DEV: And this year, overbuilding costs points.
ASHA: Right. The strongest answer is usually: start simple, show you know exactly when it would break, and explain what you'd do at that point. "One Postgres primary is enough for our write rate of a few hundred per second. If we grew past roughly ten thousand writes per second, I'd shard by user ID."
DEV: That shows judgment.
ASHA: It shows judgment and it shows you know the numbers. Two birds.
[pause]
## Back-of-envelope math
DEV: Okay, now the math. Back-of-envelope estimation.
ASHA: First, a trick that makes everything easy. There are eighty-six thousand four hundred seconds in a day. Round it to a hundred thousand.
DEV: So one million requests a day is about ten per second.
ASHA: Exactly. A hundred million a day is about a thousand per second. A billion a day is about ten thousand per second. Then multiply by two or three for the peak hour, because traffic isn't flat. People use apps in the evening more than at four in the morning.
DEV: Let's do a full one. Say a photo-sharing app with a hundred million daily active users.
ASHA: Good. Start with behavior. How many reads and writes per user per day? Say each user views fifty photos a day, and uploads one photo every ten days.
DEV: So reads: a hundred million times fifty is five billion views a day. Divided by a hundred thousand seconds, that's fifty thousand reads per second. At peak, maybe a hundred to a hundred and fifty thousand.
ASHA: And writes?
DEV: A hundred million users, one upload every ten days, so ten million uploads a day. Divided by a hundred thousand, about a hundred uploads per second.
ASHA: Now the important part. What does that tell you?
DEV: Reads are about five hundred times writes. So this is a very read-heavy system. My design effort should go into making reads fast and cheap. Caching, a CDN for the images, maybe precomputing feeds. Not into scaling writes. A hundred writes a second is nothing.
ASHA: That's the whole point of estimation. The number changed the design. Let's do storage.
DEV: Ten million photos a day, say two megabytes each. That's twenty terabytes a day.
ASHA: Times three hundred and sixty-five?
DEV: About seven petabytes a year. Okay, that's clearly object storage, like S3. Not a database. The database only stores metadata. Who uploaded what, when, the caption, and where the file lives.
ASHA: And how big is the metadata?
DEV: Maybe a few hundred bytes per photo. Ten million a day is a few gigabytes a day. So roughly a terabyte a year.
ASHA: Which fits on one database for quite a while, based on the numbers we just learned.
DEV: So: photos in blob storage with a CDN in front, metadata in a normal relational database, a cache for the hot reads.
ASHA: You just designed the skeleton of Instagram from three numbers.
[pause]
DEV: Let me try a different one, to practice. A chat app. Fifty million daily users, each sends forty messages a day.
ASHA: Go for it.
DEV: Fifty million times forty is two billion messages a day. Divided by a hundred thousand, twenty thousand messages per second on average. Peak, maybe fifty thousand.
ASHA: Now what does that tell you?
DEV: That's a lot of writes. Way past the ten thousand writes per second I'd want on one Postgres primary. So the message store needs to scale writes. Either shard it, or use a database built for heavy writes, like Cassandra.
ASHA: Nice. Storage?
DEV: Say each message is about a hundred bytes of text plus metadata, call it two hundred bytes. Two billion times two hundred bytes is four hundred gigabytes a day. About a hundred and fifty terabytes a year.
ASHA: And connections?
DEV: If maybe twenty percent of users are online at peak, that's ten million open connections. At, say, fifty thousand connections per server, that's around two hundred connection servers.
ASHA: Look at what happened. With a couple of minutes of math you learned that this system is write-heavy, needs a horizontally scalable message store, and needs a large fleet of connection servers plus a way to route messages between them. That's the opposite of the photo app.
DEV: Same technique, completely different design.
[pause]
DEV: Should I always do this math in the interview?
ASHA: No, and this is a newer piece of advice worth knowing. Several interview guides now say: don't spend five minutes up front on arithmetic that doesn't change anything. It's fine to tell the interviewer, "I'll skip detailed estimates for now and calculate when a number affects a decision." Then do the math at the exact moment it drives a choice.
DEV: Like when deciding whether something fits in memory.
ASHA: Exactly. "Do all the active sessions fit in one Redis node? Ten million sessions at one kilobyte each is ten gigabytes. Yes, easily." Decision made, and the interviewer saw you reason with numbers.
DEV: Any mistakes to avoid?
ASHA: Three big ones. One, false precision. Nobody cares if it's forty-seven thousand or fifty thousand per second. Round aggressively. Powers of ten are your friend.
ASHA: Two, forgetting the peak. Average traffic is not what breaks systems. Peak does. And some systems have extreme peaks, like a ticket sale opening at ten in the morning, where traffic might be a hundred times normal for a few minutes.
ASHA: Three, computing numbers and then ignoring them. If your math says a hundred writes per second, and you then propose sharding the database across twenty machines, the interviewer will notice.
DEV: Ouch. But fair.
[pause]
## Practice: say it out loud
ASHA: Okay, practice time. I'm going to ask you three interview-style questions, Dev. Listener, try answering each one out loud before Dev does. Pause if you need to.
ASHA: Question one. "Your app needs to show users live updates when someone likes their post. How would you deliver those updates?"
DEV: Okay. Likes only flow from the server to the user, and a second or two of delay is fine. So I'd use server-sent events. It's one-directional, runs over normal HTTP, and reconnects automatically. I wouldn't use WebSockets because I don't need two-way communication, and they're more expensive to run. If the app was very small, even polling every few seconds would be acceptable.
ASHA: Good. Clear choice, clear reason, and you mentioned the alternative. Question two. "Our checkout service calls a payment provider that sometimes times out. What do you do?"
DEV: First, put a timeout on the call so we don't hang. Then retry with exponential backoff and jitter, a few times at most. But because it's a payment, I'd make sure the call is idempotent by sending an idempotency key, so a retry never charges twice. And I'd wrap the provider in a circuit breaker, so if it's down, we fail fast and maybe show the user "payment pending" instead of tying up all our servers.
ASHA: Excellent. That's a strong answer at any level. Question three. "We have ten million daily users who each make twenty requests a day. Do we need to shard our database?"
DEV: Ten million times twenty is two hundred million requests a day, divided by a hundred thousand, about two thousand requests per second on average. Maybe five thousand at peak. If most are reads, that's comfortably one primary database with read replicas and a cache. I wouldn't shard. I'd mention that if writes alone approached ten thousand per second, or the data grew past a few terabytes, that's when I'd revisit it.
ASHA: Perfect. And notice what made all three answers strong. A decision, a reason, and awareness of the alternative.
[pause]
## Recap
DEV: Okay, recap time. For anyone who was half listening while doing something else.
ASHA: System design is choosing how the pieces fit together, and it's all about trade-offs. In the interview, you're graded on structure, trade-offs, depth, and communication. At mid-level, you need sound fundamentals and good answers to probes. This year, cost and operations matter more, and overbuilding is a red flag. Commit to decisions and say why.
DEV: The request journey. DNS turns names into addresses, and because of caching, changes spread slowly. TCP for reliable connections, UDP for real-time media, TLS for encryption. And encryption doesn't mean the client is honest. Validate everything.
ASHA: HTTP is stateless, and statelessness is what lets you scale by adding servers. Keep state in databases and caches. REST for public APIs, gRPC between internal services, GraphQL when clients need very different data.
DEV: Load balancers: layer seven for normal web traffic, layer four for long-lived connections. Round robin, least connections, or hashing. Health checks take dead servers out.
ASHA: The basic skeleton: load balancer, stateless app servers, cache, database, blob storage with a CDN, and a queue with workers for slow jobs.
DEV: For live updates: polling, long polling, server-sent events, WebSockets. Pick the simplest one that fits.
ASHA: Distance costs real milliseconds, so use regions and CDNs. For failures: timeouts, retries with backoff and jitter, idempotency keys, and circuit breakers.
DEV: The numbers. Memory in nanoseconds, SSD in microseconds, within a data center under a millisecond, across the world fifty to a hundred fifty milliseconds. Cache hit about a millisecond, database miss twenty to fifty.
ASHA: One machine is big now. A single Postgres handles a few terabytes and tens of thousands of simple queries a second. Redis around a hundred thousand operations a second. Don't shard early.
DEV: A day is about a hundred thousand seconds. A million a day is about ten per second. Multiply for the peak. And only estimate when the number will change your design.
ASHA: Next episode, we go deeper on scaling and APIs. Vertical versus horizontal scaling, what really makes a service stateless, how to design clean APIs, pagination, versioning, and authentication.
DEV: Before then, try this. Pick an app you use every day and estimate its reads per second, out loud. Then decide whether it's read-heavy or write-heavy, and what that means for its design.
ASHA: See you next time.
