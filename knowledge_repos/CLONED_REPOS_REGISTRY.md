# Master Cloned GitHub Repositories Registry

> **Maintained for Commander Aadarsh — Autonomous AI Automation Ecosystem**  
> Every repository cloned or tracked in `c:\Users\Futur\Downloads\ai automation project` (plus external user folders noted below), organized by category.  
> **Rule:** Whenever any new GitHub repository is cloned, add it here under its proper category with its remote URL (never store embedded tokens), local path, branch, and purpose.

**Last Audited:** `2026-12-12`  
**Total Git Repositories in Workspace:** `49` (`40` external GitHub clones + `9` custom/project git repos), plus `2` external user-folder clones noted at the bottom.

---

## Quick Index by Category

| # | Category | Count | Key Repositories |
| :--- | :--- | :---: | :--- |
| 1 | [AI Agent Frameworks, Orchestration & Memory (Core Agent Stack)](#1-ai-agent-frameworks-orchestration--memory-core-agent-stack) | 9 | `OpenMausBot`, `browser-use`, `langgraph`, `mem0`, `crewAI`, `instructor`, `dspy`, `deer-flow`, `agency-agents` |
| 2 | [Coding Agents, Control Planes, Design Skills & Dev Tooling](#2-coding-agents-control-planes-design-skills--dev-tooling) | 9 | `t3code`, `impeccable`, `hallmark`, `tailark-blocks`, `ZCode`, `omnirush-gui`, `omnirush-starter`, `ponytail`, `free-claude-code` |
| 3 | [Web & Mobile Automation, Security, OSINT & Reverse Engineering](#3-web--mobile-automation-security-osint--reverse-engineering) | 6 | `artemis`, `schemathesis`, `obscura`, `rea`, `security-audit-skill`, `sherlock` |
| 4 | [CRM, WhatsApp, Sales & Outreach](#4-crm-whatsapp-sales--outreach) | 2 | `wacrm`, `harvey` |
| 5 | [AI Video, Media & Generative Content](#5-ai-video-media--generative-content) | 4 | `Open-Higgsfield-AI`, `OpenChatCut`, `MoneyPrinterTurbo`, `rea-video` |
| 6 | [Trading & Finance Skills](#6-trading--finance-skills) | 1 | `day-trader-skill` |
| 7 | [Model Gateways, Free Cloud GPU & Dev Infrastructure](#7-model-gateways-free-cloud-gpu--dev-infrastructure) | 8 | `zerogpu-router`, `kaggle-shell-mcp`, `kaggle-llm-server`, `dsh-our-free-model`, `magpie`, `gemini-web2api`, `free-for-dev`, `public-apis` |
| 8 | [Gaming, Emulation & Compatibility Layers](#8-gaming-emulation--compatibility-layers) | 1 | `VIctory` |
| 9 | [Custom, Client & Local Project Git Repositories](#9-custom-client--local-project-git-repositories) | 8 | `whatsapp-ai-assistant`, `deploy_eupnea_cloud`, `eupnea_uk_investor_discovery_repo`, `8raise_fundraising_ai`, `instagram_lead_swarm`, `contour_automation`, `godrej_bay_living`, `emaar-landing` |

---

## 1. AI Agent Frameworks, Orchestration & Memory (Core Agent Stack)

> **Mandatory Reference Rule (`AGENTS.md`):** Agents built or upgraded in this workspace must consult `./agent_frameworks/`, `./browser-use`, and `./OpenMausBot`.

| Repo | Local Path | GitHub Remote | Branch / Commit | Added | Purpose & Capabilities |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **OpenMausBot** *(Mandatory)* | `./OpenMausBot` | `https://github.com/milind-soni/OpenMausBot.git` | `main` (`a6cd67c78`) | 2026-11-14 | Local-first multi-bot chat harness (`claude`, `codex`, `grok` CLIs), per-bot Cloud/Local VM/host computers, permission approval broker, MCP server, channels, team playbooks, Composio 500+ app connectors, voice/TTS, and fast Jev routing. *(Also #7 in Instagram Reel `DgNJdLjB5Mq`)* |
| **browser-use** *(Mandatory)* | `./browser-use` | `https://github.com/browser-use/browser-use.git` | `main` (`e717df183`) | 2026-11-14 | Compulsory vision + CDP browser agent (`browser-harness`, persistent REPL, DOM resilience) for all web automation and scraping. |
| **LangGraph** *(Mandatory)* | `./agent_frameworks/langgraph` | `https://github.com/langchain-ai/langgraph.git` | `main` (`c6335a4`) | 2026-11-23 | Stateful cyclic graph orchestration for self-healing agent loops, retries, and state persistence. |
| **Mem0** *(Mandatory)* | `./agent_frameworks/mem0` | `https://github.com/mem0ai/mem0.git` | `main` (`fff8a64`) | 2026-11-23 | Long-term episodic, user, and session memory layer for personalized AI agents. |
| **CrewAI** *(Mandatory)* | `./agent_frameworks/crewAI` | `https://github.com/crewAIInc/crewAI.git` | `main` (`56c26a7`) | 2026-11-23 | Role-based multi-agent swarm collaboration (`Crews`) and event-driven orchestration (`Flows`). |
| **Instructor** *(Mandatory)* | `./agent_frameworks/instructor` | `https://github.com/jxnl/instructor.git` | `main` (`0acb3a1`) | 2026-11-23 | Guaranteed structured LLM outputs with Pydantic schema validation and auto-retry loops. |
| **DSPy** *(Mandatory)* | `./agent_frameworks/dspy` | `https://github.com/stanfordnlp/dspy.git` | `main` (`226d534`) | 2026-11-23 | Algorithmic prompt and pipeline programming/optimization framework. |
| **DeerFlow 2.0** | `./deer-flow` | `https://github.com/bytedance/deer-flow.git` | `main` (`27b2b676`) | 2026-09-05 | ByteDance super-agent harness orchestrating sub-agents, memory, sandboxes, and extensible skills. |
| **Agency Agents** | `./agency-agents` | `https://github.com/msitarzewski/agency-agents.git` | `main` (`4e3ac3c`) | 2026-10-17 | Library of specialized AI agency role prompts/personas across engineering, product, growth, and ops. |

---

## 2. Coding Agents, Control Planes, Design Skills & Dev Tooling

| Repo | Local Path | GitHub Remote | Branch / Commit | Added | Purpose & Capabilities |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **T3 Code** | `./t3code` | `https://github.com/pingdotgg/t3code.git` | `main` (`d6061ec8ad`) | 2026-11-27 | Open-source control plane for coding agents (Claude Code, Codex, Antigravity, Cursor, OpenCode, Grok Build, ACP) across desktop, web, iOS, and Android. *(Instagram Reel `DgNJdLjB5Mq` #1)* |
| **Impeccable** | `./impeccable` | `https://github.com/pbakaus/impeccable.git` | `main` (`2fc5e1459`) | 2026-11-27 | Design vocabulary, 24 steering/review/finish commands, and 62 deterministic anti-AI-slop rules for coding agents (including Google Antigravity, Claude Code, Codex). *(Instagram Reel `DgNJdLjB5Mq` #4)* |
| **Hallmark** | `./hallmark` | `https://github.com/Nutlope/hallmark.git` | `main` (`04977e1`) | 2026-11-27 | Anti-AI-slop web design skill (Together AI) with 50 curated themes, custom brief flow, real-browser `sloplint` checks, and `/hallmark redesign` & `audit`. *(Instagram Reel `DgNJdLjB5Mq` #5)* |
| **Tailark Blocks** | `./tailark-blocks` | `https://github.com/tailark/blocks.git` | `main` (`HEAD`) | 2026-11-27 | Open-source shadcn/ui marketing blocks & landing page design system (`Veil`, `Mist`, `Dusk`) built on Next.js 16, React 19, Tailwind CSS v4, Motion, and Recharts. |
| **ZCode** | `./ZCode` | `https://github.com/zai-org/ZCode.git` | `main` (`3c5b2276`) | 2026-10-27 | AI coding workbench with desktop app, browser interface, terminal agent, shared UI, and Agent CLI/runtime. |
| **OmniRush GUI** | `./omnirush-gui` | `https://github.com/omnirush-ai/omnirush-gui.git` | `main` (`65ecb2d`) | 2026-10-27 | Desktop coding agent app with multi-model picker and CLI integration. |
| **OmniRush Starter** | `./omnirush-starter` | `https://github.com/omnirush-ai/omnirush-starter.git` | `main` (`b7baede`) | 2026-10-27 | Starter workspace and skills kit for working on software projects with OmniRush. |
| **Ponytail** | `./ponytail` | `https://github.com/DietrichGebert/ponytail.git` | `main` (`96608e0`) | 2026-11-12 | Minimal-code, test-first coding skill and benchmarked workflow for AI coding agents. |
| **Free Claude Code** | `./free-claude-code` | `https://github.com/codeaashu/free-claude-code.git` | `main` (`26e0535`) | 2026-10-27 | Lightweight proxy to run Claude Code CLI & VS Code without an Anthropic API key. |

---

## 3. Web & Mobile Automation, Security, OSINT & Reverse Engineering

| Repo | Local Path | GitHub Remote | Branch / Commit | Added | Purpose & Capabilities |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Google ARTEMIS** | `./artemis` | `https://github.com/google/artemis.git` | `main` (`351ca84`) | 2026-11-26 | Google's AI-powered Android device automation & testing platform with native MCP server, CLI, Python SDK, and ADB/UIAutomator control. |
| **Schemathesis** | `./schemathesis` | `https://github.com/schemathesis/schemathesis.git` | `master` (`d790ac8`) | 2026-12-12 | Property-based OpenAPI / GraphQL automated QA fuzzing & API contract testing engine powered by Hypothesis. |
| **Security Audit Skill** | `./security-audit-skill` | `https://github.com/cloudflare/security-audit-skill.git` | `main` (`c1c8a8c`) | 2026-11-27 | Cloudflare's 6-phase coding-agent security audit skill (recon, coverage ledger, hunting, independent verification, JSON/Markdown reporting). *(Instagram Reel `DgNJdLjB5Mq` #3)* |
| **Sherlock** | `./sherlock` | `https://github.com/sherlock-project/sherlock.git` | `master` (`c588d7c`) | 2026-11-27 | OSINT Python tool to hunt down social media accounts by username across social networks. *(Instagram Reel `DgNJdLjB5Mq` #6)* |
| **Obscura** | `./obscura` | `https://github.com/h4ckf0r0day/obscura.git` | `main` (`74b4bec`) | 2026-11-10 | Lightweight, stealthy Rust browser automation tool for screenshots, screencasts, and PDF export. |
| **REA (Reverse Engineer Anything)** | `./rea` | `https://github.com/morluto/rea.git` | `main` (`592c46b00`) | 2026-10-23 | Unified MCP for reverse engineering binaries, mobile/desktop apps, web bundles, and runtime behavior. |

---

## 4. CRM, WhatsApp, Sales & Outreach

| Repo | Local Path | GitHub Remote | Branch / Commit | Added | Purpose & Capabilities |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **wacrm** | `./wacrm` | `https://github.com/ArnasDon/wacrm.git` | `main` (`6dbeb5b`) | 2026-11-26 | Self-hostable WhatsApp Business API CRM (Next.js 16 + Supabase + Tailwind v4): shared inbox, contacts, Kanban pipelines, broadcasts, no-code automations, AI reply assistant, REST API, and MCP server. |
| **Harvey** | `./harvey` | `https://github.com/ethanplusai/harvey.git` | `main` (`4237f07`) | 2026-10-26 | Autonomous outbound sales agent running on Claude Code or Codex subscriptions (lead research, cold email, reply handling). |

---

## 5. AI Video, Media & Generative Content

| Repo | Local Path | GitHub Remote | Branch / Commit | Added | Purpose & Capabilities |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Open-Higgsfield-AI** | `./Open-Higgsfield-AI` | `https://github.com/Anil-matcha/Open-Higgsfield-AI.git` | `main` (`7dd7786`) | 2026-11-14 | Open-source generative AI image and video platform supporting multi-model studios. |
| **OpenChatCut** | `./OpenChatCut` | `https://github.com/0xsline/OpenChatCut.git` | `main` (`7fa4b790`) | 2026-10-25 | Agentic video editor allowing Codex, Claude Code, and built-in agents to read, edit, and export editable video projects. |
| **MoneyPrinterTurbo** | `./MoneyPrinterTurbo` | `https://github.com/harry0703/MoneyPrinterTurbo.git` | `main` (`3d5f4e4`) | 2026-09-23 | Automated AI short-video generator (script, stock footage matching, subtitles, voiceover, background music). |
| **rea-video** | `./rea-video` | `https://github.com/JuneYaooo/rea-video.git` | `main` (`a124acd`) | 2026-11-23 | Shot-by-shot video reverse-engineering and remake planner (`VIDEO.md` / breakdown reports). |

---

## 6. Trading & Finance Skills

| Repo | Local Path | GitHub Remote | Branch / Commit | Added | Purpose & Capabilities |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Day Trader Skill** | `./day-trader-skill` | `https://github.com/Jakeschincariol/day-trader-skill.git` | `main` (`3d0f4ef`) | 2026-10-20 | Suite of 11 Claude trading skills for chart scanning, news tracking, entry/exit timing, risk, and replay backtesting. |

---

## 7. Model Gateways, Free Cloud GPU & Dev Infrastructure

| Repo | Local Path | GitHub Remote | Branch / Commit | Added | Purpose & Capabilities |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **zerogpu-router** | `./zerogpu-router` | `https://github.com/zerogpu/zerogpu-router.git` | `main` (`c770692`) | 2026-11-27 | Smart AI task router (`zerogpu` CLI `3.11.0` + 32 skills) offloading summarization, classification, JSON extraction, embeddings, moderation, and speech to low-cost/edge models. |
| **kaggle-shell-mcp** (`kgsh`) | `./kaggle-shell-mcp` | `https://github.com/NguyenQuocDat06-AI/kaggle-shell-mcp.git` | `main` (`b3d8b4a`) | 2026-11-27 | Turns free 12h Kaggle Dual-T4 / L4 / H100 GPUs into multi-slot live remote terminals, detached job runners, and offline batch runners via MCP & `kgsh` CLI. |
| **kaggle-llm-server** | `./kaggle-llm-server` | `https://github.com/Tahsine/kaggle-llm-server.git` | `main` (`ff511e0`) | 2026-11-27 | Run a free 35B multimodal LLM (`Qwen3.6-35B-A3B` via `llama.cpp` + Cloudflare Tunnel) on free Kaggle GPU with an OpenAI-compatible API. |
| **dsh-our-free-model** | `./dsh-our-free-model` | `https://github.com/Ebony-Vinyl/dsh-our-free-model.git` | `main` (`b1142bd`) | 2026-11-27 | Zero-dependency plugin for DeepSeek Harness (`dsh`) + local OpenAI/Anthropic-compatible gateway exposing free model lanes (OpenCode Zen, Kilo AI, plus 77 BYO-key providers including Groq, Hugging Face, DeepSeek, Gemini, Ollama) with token compression and fallback routing. *(Instagram Reel `DgNJdLjB5Mq` #2)* |
| **Magpie** | `./magpie` | `https://github.com/yetone/magpie.git` | `main` (`e64bb2db4`) | 2026-11-27 | Unified app & local gateway pooling coding subscriptions (Claude, ChatGPT, Copilot, Gemini, Grok, GLM, Kimi) and API keys with automatic quota failover across Claude Code, Codex, Gemini CLI, etc. *(Instagram Reel `DgNJdLjB5Mq` #8)* |
| **gemini-web2api** | `./gemini-web2api` | `https://github.com/Sophomoresty/gemini-web2api.git` | `main` (`2bb988b`) | 2026-08-29 | Exposes Google Gemini web interface as an OpenAI-compatible `/v1/chat/completions` API. *(Note: `./gemini_web2api` also exists as a local Python copy without `.git`.)* |
| **free-for-dev** | `./free-for-dev` | `https://github.com/ripienaar/free-for-dev.git` | `master` (`04cc6197`) | 2026-11-03 | Curated directory of SaaS, PaaS, IaaS, and developer tools offering free tiers. |
| **public-apis** | `./public-apis` | `https://github.com/public-apis/public-apis.git` | `master` (`471427e`) | 2026-12-02 | Collective list of free public APIs for software and web development (indexed locally into the `free-resources` Antigravity plugin). |

---

## 8. Gaming, Emulation & Compatibility Layers

| Repo | Local Path | GitHub Remote | Branch / Commit | Added | Purpose & Capabilities |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **VIctory** | `./VIctory` | `https://github.com/Marvisak/VIctory.git` | `main` (`63bcca4`) | 2026-11-27 | Experimental compatibility layer (Rust/MSVC/D3D12) aiming to run Grand Theft Auto VI (Xbox Series X\|S) natively on Windows PC from user-supplied files. *(Instagram Reel `DgNJdLjB5Mq` #9)* |

---

## 9. Custom, Client & Local Project Git Repositories

> *Any embedded auth tokens in git remotes are intentionally omitted here for security.*

| Project / Repo | Local Path | Git Remote (Sanitized) | Branch / Commit | Created | Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **whatsapp-ai-assistant** | `./whatsapp-ai-assistant` | `https://github.com/rs8073420-hash/whatsapp-ai-assistant.git` | `master` (`3155a3c`) | 2026-09-15 | WhatsApp AI Assistant project |
| **eupnea-brand-reputation-ai** | `./eupnea-brand-reputation-ai` | `https://github.com/rs8073420-hash/eupnea-brand-reputation-ai.git` | `main` (`9905e5a`) | 2026-12-12 | Eupnea Brand, AI Visibility (GEO), Web Listening, Holistic Reviews & PR Intelligence Platform (Project 6) |
| **deploy_eupnea_cloud** | `./deploy_eupnea_cloud` | `https://github.com/rs8073420-hash/eupnea-accelerator-portal.git` | `main` (`ed524da`) | 2026-11-21 | Eupnea Accelerator Portal deployment |
| **eupnea_uk_investor_discovery_repo** | `./eupnea_uk_investor_discovery_repo` | `https://github.com/rs8073420-hash/eupnea-uk-investor-discovery.git` | `main` (`4abceb8`) | 2026-11-21 | Eupnea Early-Stage UK Investor Discovery Engine |
| **8raise_fundraising_ai** | `./8raise_fundraising_ai` | *(local only)* | `main` (`ee186ab`) | 2026-11-19 | 8Raise AI Fundraising Integration for Eupnea Accelerator |
| **instagram_lead_swarm** | `./instagram_lead_swarm` | *(local only)* | `master` (`42abf5d`) | 2026-11-22 | Instagram Real Estate AI Lead Swarm & Seeker Extraction Engine |
| **contour_automation** | `./contour_automation` | *(local only)* | `master` (`da0dd26`) | 2026-09-09 | Contour automation workflows and scripts |
| **godrej_bay_living** | `./godrej_bay_living` | *(local only)* | `master` (`717cdd6`) | 2026-10-01 | Godrej Bay Living landing site |
| **emaar-landing** | `./emaar-landing` | *(local only)* | `master` (`aa04e86`) | 2026-10-09 | Emaar landing page project |

---

## Cloned Repositories Outside This Workspace Root (Tracked for Completeness)

| Repo | Local Path | GitHub Remote | Branch |
| :--- | :--- | :--- | :--- |
| **ai-job-search** | `C:\Users\Futur\Documents\ai-job-search` | `https://github.com/MadsLorentzen/ai-job-search.git` | `main` |
| **AADARSH-GLOBAL** | `C:\Users\Futur\Downloads\richa global` | `https://github.com/rs8073420-hash/AADARSH-GLOBAL.git` | `main` |
