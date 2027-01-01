<img src="assets/room.svg" width="100%" alt="Manvik Talwar's pixel studio: a desk, a monitor scrolling recent commits, a bookshelf and a cat">

The monitor scrolls my latest commits; the shelf holds a book for each language I write.

[GitHub](https://github.com/CodexManvik) · [Website](https://codexmanvik.github.io) · [LinkedIn](https://linkedin.com/in/manvik-talwar) · [Email](mailto:manvik.talwar@gmail.com)

**AI/ML engineer in Ghaziabad, India. Open to full-time roles from July 2027, and to freelance projects now, remote anywhere.** I build RAG chatbots that show their sources, LLM agents that ask before they act, automation and startup MVPs.

[Hire me](https://codexmanvik.github.io/services/india/ai-ml-developer/) · [Try a RAG chatbot](https://codexmanvik.github.io/services/rag-chatbot-developer/) · [What a chatbot costs](https://codexmanvik.github.io/services/india/ai-chatbot-cost/) · [All services](https://codexmanvik.github.io/services/)

<img src="assets/about.svg" width="100%" alt="Manvik Talwar. Final-year CS (AI/ML). I build LLM systems that keep working when nobody's watching: retrieval, agents, local inference.">
<img src="assets/stats.svg" width="100%" alt="Commits, pull requests, stars and best streak">
<img src="assets/projects.svg" width="100%" alt="Projects">

<a href="https://github.com/CodexManvik/intelliops"><img src="assets/intelliops.svg" width="49%" alt="intelliops: groups alert storms into incidents, proposes a fix and waits for a person to approve it"></a> <a href="https://github.com/CodexManvik/Deep-Learning-Based-Watermarking"><img src="assets/watermarking.svg" width="49%" alt="Deep-Learning-Based-Watermarking: hides 256 bits inside an image, invisibly"></a>
<a href="https://github.com/CodexManvik/Aethel"><img src="assets/aethel.svg" width="49%" alt="Aethel: a desktop AI agent that runs entirely on your machine"></a> <a href="https://github.com/CodexManvik/Agentic-Rag-for-Distributed-Content"><img src="assets/agentic-rag.svg" width="49%" alt="Agentic RAG: says not enough evidence instead of making things up"></a>

<img src="assets/activity.svg" width="100%" alt="The last 26 weeks of contributions, streaks and the 12-month total">

<details>
<summary><b>more about me: all projects, open source, stack</b></summary>

final-year cs (ai/ml) at manipal university jaipur. i mostly build llm stuff that has to keep working when nobody's watching: retrieval, agents, local inference, and the unglamorous guardrails around them.

interned at plexuscare (hospital documents to insurance claims), niva bupa (claims adjudication with a local llm), techlearn (backend analytics apis) and path infotech (enterprise rag on azure).

#### things i've built

- **[intelliops](https://github.com/CodexManvik/intelliops)**: aiops platform for the deloitte capstone. groups alert storms into incidents, works out the root cause, fixes things on kubernetes and rolls back if the fix doesn't hold. the llm gets a short list of allowed actions and has to ask a human first. seven services, first written in python and then rebuilt in rust against recordings of the original's behaviour: idle memory went from about 500 MiB to 111 MiB.
- **[aethel](https://github.com/CodexManvik/Aethel)**: desktop agent that runs entirely on your machine. it writes down how it did each task as a markdown skill, and once a skill has worked the same way three times it skips the llm and just replays it. a small cpu model handles intent routing in ~0.2s (0.91 precision/recall). shipped v2 with an installer.
- **[interview mirror](https://interview-mirror-hy2n.vercel.app)**: mock interviews with a three-person ai panel that actually takes turns, reads your body language in the browser and grades you on evidence from what you said. live, 1,200+ tests, built with [archit](https://github.com/Archit1030).
- **[agentic rag](https://github.com/CodexManvik/Agentic-Rag-for-Distributed-Content)**: langgraph rag that says "not enough evidence" instead of making things up. comes with its own eval harness: 0.69 hit@k, 0.55 mrr, and it blocked every prompt injection in the test set.
- **[deep watermarking](https://github.com/CodexManvik/Deep-Learning-Based-Watermarking)**: hides 256 bits inside an image where you can't see them (37.3 db psnr, 0.97 ssim) and they survive jpeg and noise. trained on 50k images.
- **[floatchat](https://github.com/CodexManvik/FloatChat-AI)**: ask questions about ocean float data in plain english, get sql-backed answers and maps over 88k real measurements. sih 2025 national semi-finalist.
- **[discord plugins](https://github.com/CodexManvik/discord-plugins)**: eighteen small betterdiscord plugins (mostly better favourites: gif previews, shareable categories, backups) plus a homebase screen that installs them. each is a single file, and there's a [site](https://codexmanvik.github.io/discord-plugins/) with a page for each.

#### open source

- fixed a bug in [clipy](https://github.com/clipy-recorder/clipy): when a model provider cut its answer off halfway, the moments code treated it as a final failure instead of retrying. [merged](https://github.com/clipy-recorder/clipy/pull/329).

#### right now

- taking freelance ai/ml projects: remote anywhere, on site for the right one
- looking for ai/ml roles, full-time from july 2027

#### stack

- **languages:** python · rust · sql · typescript · javascript
- **how i build:** claude code every day, and every other major ai coding assistant i've tried
- **ml:** pytorch · tensorflow · keras · scikit-learn · numpy · pandas · opencv · mediapipe · hugging face
- **llms:** langgraph · langchain · mcp · llama.cpp · ollama · azure openai · groq · whisper · rag · evals
- **backend & data:** fastapi · flask · websockets · postgres · mysql · redis streams · chromadb · lancedb · pgvector
- **infra:** docker · kubernetes · prometheus · grafana · azure · github actions · vercel · render
- **frontend & desktop:** react · tailwind · tauri · supabase

</details>
