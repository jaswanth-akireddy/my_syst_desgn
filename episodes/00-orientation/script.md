# Episode 00 — The map: what system design is, how you're graded, and how to use this series
ASHA: Welcome to System Design Daily. I'm Asha.
DEV: And I'm Dev. If you're listening to this with earbuds in while you do something else, good. That's exactly what this show is built for.
ASHA: Every day, one topic, about ten minutes. By the end of the series, the goal is simple. You should be really, really good at system design. Good enough to walk into an interview and lead it.
DEV: So today is the map. What system design actually is, how interviewers grade it, and the path we're going to take together.
[pause]
ASHA: Let's start with the basic question. Dev, what is system design?
DEV: My honest answer? Drawing boxes and arrows until someone says "but what about scale?"
ASHA: That's not wrong, but here's a better one. System design is deciding how the pieces of a software system fit together, so that it does what users need, at the size it needs to run at, with failures it can survive, at a cost that makes sense.
DEV: So it's not about knowing every technology.
ASHA: No. It's about trade-offs. Almost every decision buys you something and costs you something. A cache buys you speed and costs you freshness. A second database copy buys you availability and costs you consistency. The skill is knowing which trade to make, for this problem, and saying why.
DEV: That's the phrase I want people to remember. "For this problem, and say why."
[pause]
ASHA: Now, the interview. A system design interview is usually forty-five to sixty minutes. The interviewer gives you a vague prompt, like "design a URL shortener," or "design Instagram," or "design a chat app."
DEV: And there's no answer key.
ASHA: Right. There's no single correct design. The interviewer is watching how you think. Can you take a fuzzy problem, turn it into clear requirements, sketch a design that works, and then go deep on the hardest part.
DEV: So what exactly are they scoring?
ASHA: Across the big guides and company rubrics, it comes down to four things. First, structure. Do you work through the problem in a sensible order, or do you jump straight to drawing a database?
DEV: The number one mistake, from what I've read. People start drawing before they know what they're building.
ASHA: Exactly. Second, trade-offs. Every choice you make should come with a "because." I picked a relational database because bookings need strong consistency. I put a queue here because the email can be sent later.
DEV: Third?
ASHA: Depth. Can you go deep on one or two parts? Not just "I'll add a cache," but what goes in the cache, how it gets invalidated, and what happens when it goes down.
DEV: And fourth is communication, I'm guessing.
ASHA: Yes. Can the interviewer follow you? Do you check in, explain your reasoning out loud, and listen when they push back? Silent thinking can't be scored.
[pause]
DEV: Has anything changed recently? I keep hearing the bar is higher.
ASHA: It is. Interview guides published in twenty twenty-six point to a few shifts. One, the passing bar is higher, so a performance that used to get an offer sometimes doesn't anymore. Two, questions about AI infrastructure, like "design a system that serves a large language model," now show up in regular software engineer loops, not just machine learning roles.
DEV: Interesting.
ASHA: Three, interviewers now explicitly score operations and cost. How would you monitor this? How would you roll it back? What does a request cost you? And overbuilding is a red flag. If you propose five regions for an app with a thousand users, that's a point lost.
DEV: And I read that going wide without depth doesn't cut it anymore.
ASHA: Right. Two components explained deeply beat five components named and skipped. And saying "it depends" over and over, without ever committing, gets penalized. It's fine to say it depends, as long as you then say on what, and pick one.
[pause]
DEV: Okay. So how is this series going to get someone from here to there?
ASHA: Seven phases. Phase one is foundations. About fourteen episodes on the core ideas every design is built from. How a request travels across the internet. The numbers you need in your head. Scaling, APIs, databases, indexes, caching, replication, sharding, consistency, queues, and storage.
DEV: That's the vocabulary.
ASHA: Exactly. Phase two is the interview playbook. A step-by-step way to run the forty-five minutes. Requirements, core entities, the API, the high-level design, and then the deep dives. Plus how to talk about trade-offs and the common ways people lose points.
DEV: Phase three?
ASHA: Patterns. These are the problems that keep coming back in different costumes. Real-time updates. Two users fighting over the last concert ticket. Scaling reads. Scaling writes. Uploading huge files. Long-running jobs. Retries without double charging someone.
DEV: Once you know the patterns, a new question starts to look like an old one.
ASHA: That's the whole idea. Phase four is key technologies. Postgres, Redis, Kafka, DynamoDB and Cassandra, Elasticsearch, and a few more. Not every feature, just what each one is great at, and when you'd name it in a design.
DEV: Then the fun part.
ASHA: Phase five, case studies. About eighteen full designs. URL shortener, news feed, chat, notifications, ticket booking, ride sharing, video streaming, file sync, web crawler, autocomplete, leaderboards, payments, a key-value store, and a chat product built on a large language model.
DEV: Phase six?
ASHA: Senior and staff depth. Observability, deployments, multi-region, security, cost, overload, data pipelines, and AI infrastructure. This is what separates a pass from a strong hire.
DEV: And phase seven?
ASHA: Mock interviews. Full interviews, played out as a conversation. Dev will be the candidate. I'll be the interviewer. And yes, I will push back.
DEV: I'm already nervous.
[pause]
ASHA: Now, a word on how to actually use this. Listening is great for understanding. But interviews are a performance. You have to say things out loud and draw them.
DEV: So listening alone won't make you good.
ASHA: It'll make you knowledgeable. To get good, add two small habits. First, after each episode, try to say the main idea out loud in one minute. In the car, on a walk, anywhere.
DEV: Like explaining it to an imaginary interviewer.
ASHA: Exactly. Second, once a week, take one case study, and before you listen to the episode, sketch your own design on paper in thirty minutes. Then listen and compare. The gap between your sketch and the episode is exactly what you need to learn.
DEV: I like that. Listen during the week, practice on the weekend.
ASHA: And every episode has short written notes in the repo, with the key points and where to read more. If you want one book for real depth, it's Designing Data-Intensive Applications by Martin Kleppmann and Chris Riccomini. The second edition came out this year.
[pause]
DEV: Okay, quick recap for anyone who was half listening.
ASHA: System design is choosing how the pieces fit together, and it's all about trade-offs. In the interview, you're graded on structure, trade-offs, depth, and communication, and now on cost and operations too. Don't jump to drawing. Commit to decisions and say why. And practice out loud.
DEV: Tomorrow, episode one. What actually happens when you type a web address and press enter. DNS, connections, load balancers, and how servers push live updates to you.
ASHA: It's the foundation for everything else. See you tomorrow.
