# Eupnea Brand, AI Visibility & Holistic Reputation Intelligence Platform

Standalone AI platform built for **Eupnea** and the **Eupnea Accelerator Program** covering four integrated pillars:

1. **AI Visibility & GEO Lab**: Probes how AI tools describe Eupnea & the Accelerator (`gemini-4-hydrogen` via `v1beta/interactions` + web RAG), audits websites (`llms.txt`, `robots.txt`, JSON-LD `Organization` + `EducationalOccupationalProgram`, `sameAs`, `/accelerator` health), and generates ready-to-deploy GEO technical fixes.
2. **Autonomous Web Listening & Engagement Swarm**: Sweeps Google News RSS, Bing News RSS, Hacker News, and Open Web, filters homonym collisions (medical *eupnea* and *Eupnea Linux*), surfaces founder engagement opportunities, and drafts Human-in-the-Loop replies.
3. **Holistic Reviews & Beyond-Clutch Hub**: Tracks Clutch alongside F6S, G2, Trustpilot, GoodFirms, Crunchbase, Google Business Profile, Sortlist, and Glassdoor; generates multi-channel alumni review capture campaigns; includes a 60-second `/alumni-feedback` intake page and AI case-study converter.
4. **Free & Affordable PR Platform Discovery & Pitch Studio**: Evaluates 36+ journalist quote marketplaces, UK/EU tech publications, podcast guest platforms, high-DA thought-leadership hubs, and free/low-cost PR wires, with live URL/form verification and tailored AI pitch / AP press-release drafting.

## Run Locally
```bash
pip install -r requirements.txt
uvicorn app:app --host 0.0.0.0 --port 8100
```
Open `http://localhost:8100/` (and `http://localhost:8100/alumni-feedback`).
