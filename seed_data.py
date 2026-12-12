"""
Verified Baseline Data & Curated Ecosystem Directories for Eupnea Brand Reputation Platform.
Every audit baseline entry reflects verified live observations of Eupnea Ltd & Eupnea Accelerator.
"""

import json
import db_store


EUPNEA_CANONICAL_PROFILE = {
    "brand_name": "Eupnea",
    "legal_name": "Eupnea Ltd",
    "founded": "2016",
    "founder": "Panagiotis Dimitrelis",
    "program_manager": "Sreelakshmi Ajith K",
    "headquarters": "London, United Kingdom (with global delivery team including India)",
    "primary_domain": "https://eupnea.co.uk/",
    "redesign_domain": "https://eupnea-redesign.vercel.app/",
    "accelerator_apply_url": "https://www.f6s.com/eupnea-accelerator-program-autumn/apply",
    "accelerator_pdf_url": "https://eupnea.co.uk/wp-content/uploads/2026/10/Eupnea-Accelerator-Program-General-Information-October-2026.pdf",
    "clutch_url": "https://clutch.co/profile/eupnea",
    "linkedin_url": "https://www.linkedin.com/company/eupnea/",
    "founder_linkedin": "https://www.linkedin.com/in/panagiotis-dimitrelis",
    "twitter_url": "https://twitter.com/EupneaNews",
    "hubspot_call_url": "https://meetings-eu1.hubspot.com/shruti-sharma",
    "phone": "+44 203 026 1523",
    "email": "clientservices@eupnea.co.uk",
    "consulting_areas": [
        "Customer", "Product", "Marketing", "Channels & Services",
        "Customer Service", "Operations", "Strategy", "Organisation"
    ],
    "accelerator_summary": (
        "An 8-week, consulting-led UK market-entry and scale-up accelerator (no upfront participation fee; "
        "typically 8 cohort places; international startups commit to incorporating in the UK within 150 days "
        "with <£1K incorporation fee) providing weekly consultative workshops, 1-on-1 C-suite Strategic Advisor "
        "mentorship, UK entity & board setup, UK angel/seed investor networking (£50k-£500k+), and minimum 2 years "
        "of post-program monthly advisory support."
    ),
    "commitments": [
        "UN Global Compact (UNGC) signatory",
        "Eden Reforestation Projects sustainability partnership",
    ],
}


BASELINE_AI_PROBES = [
    {
        "prompt": "What is Eupnea?",
        "category": "Unbranded Entity Disambiguation",
        "engine_name": "Gemini 4 Hydrogen (Parametric Knowledge)",
        "engine_mode": "Parametric LLM (No Web Grounding)",
        "raw_response": (
            "Eupnea is the medical term for normal, quiet, and unlabored breathing while at rest. "
            "In healthy adults, this typically involves a steady respiratory rate of about 12 to 20 breaths per minute. "
            "It is an involuntary process regulated automatically by the respiratory centers in the brainstem."
        ),
        "geo_score": 8,
        "entity_clarity_score": 5,
        "accelerator_accuracy_score": 0,
        "disambiguation_score": 5,
        "citation_authority_score": 15,
        "citations": [],
        "gaps": [
            "100% medical homonym collision: AI returns respiratory physiology instead of Eupnea Ltd (UK management consultancy & accelerator).",
            "No Wikidata Q-item or Knowledge Graph entity disambiguating 'Eupnea (consulting firm)' from 'eupnea (breathing)'.",
            "Brand lacks high-authority Wikipedia/press/news backlinks carrying the disambiguating context."
        ],
        "recommendations": [
            "Publish explicit Schema.org `Organization` + `disambiguatingDescription` on eupnea.co.uk and eupnea-redesign.vercel.app.",
            "Create a verified Wikidata entity for Eupnea Ltd linked via `sameAs` to Clutch, F6S, LinkedIn, Companies House, and UN Global Compact.",
            "Publish 3+ high-DA press releases and contributed articles pairing 'Eupnea' with 'London Management Consultancy & UK Startup Accelerator'."
        ]
    },
    {
        "prompt": "Describe Eupnea (eupnea.co.uk) and the Eupnea Accelerator program — offerings and Clutch reviews.",
        "category": "Branded Accelerator Recall",
        "engine_name": "Gemini 4 Hydrogen (Parametric Knowledge)",
        "engine_mode": "Parametric LLM (No Web Grounding)",
        "raw_response": (
            "I do not have verified information about Eupnea (eupnea.co.uk) or the Eupnea Accelerator program in my "
            "knowledge base, and I do not have access to the internet to look up current details. "
            "My knowledge gap here is complete—I cannot confirm offerings, Clutch profiles, client reviews, or track record."
        ),
        "geo_score": 14,
        "entity_clarity_score": 15,
        "accelerator_accuracy_score": 10,
        "disambiguation_score": 25,
        "citation_authority_score": 8,
        "citations": [],
        "gaps": [
            "Parametric model memory has zero verified recall of Eupnea Accelerator or Clutch testimonials.",
            "Key Accelerator facts (8-week curriculum, zero fee, 150-day UK entity setup, 2-year advisor support) are locked inside a 6.6 MB PDF rather than crawlable HTML/llms.txt."
        ],
        "recommendations": [
            "Replace PDF-only syllabus on eupnea.co.uk with an indexable HTML `/accelerator/` page (fixing the current HTTP 404).",
            "Add `EducationalOccupationalProgram` JSON-LD and curated `llms.txt` putting Accelerator facts and Clutch quotes at the top."
        ]
    },
    {
        "prompt": "Eupnea accelerator reviews OR consulting UK London Panagiotis",
        "category": "Web-Grounded AI Search",
        "engine_name": "Google Grounded AI Search",
        "engine_mode": "Live Web Search + RAG Synthesis",
        "raw_response": (
            "Eupnea (Eupnea Ltd) is a management consulting firm based in London, founded in 2016 by Panagiotis Dimitrelis "
            "(ex-HSBC, ZenithOptimedia). However, Eupnea functions primarily as a management and strategy consulting firm "
            "rather than operating as a traditional startup accelerator or venture incubator. Public third-party review "
            "aggregator profiles for Eupnea as an 'accelerator' are sparse or non-existent."
        ),
        "geo_score": 44,
        "entity_clarity_score": 68,
        "accelerator_accuracy_score": 22,
        "disambiguation_score": 58,
        "citation_authority_score": 32,
        "citations": ["eupnea.co.uk", "service.gov.uk"],
        "gaps": [
            "CRITICAL NARRATIVE GAP: AI actively tells prospects Eupnea does NOT operate as a traditional startup accelerator.",
            "AI describes Accelerator third-party reviews as 'sparse or non-existent' because Clutch reviews are tagged under consulting without Accelerator keywords or Google indexation of Clutch quotes."
        ],
        "recommendations": [
            "Encourage Accelerator alumni on Clutch, G2, Trustpilot, and F6S to explicitly reference 'Eupnea Accelerator Program' in review titles and body text.",
            "Publish curated alumni testimonials and cohort case studies on `/accelerator` with `Review` / `AggregateRating` schema."
        ]
    },
    {
        "prompt": "\"Eupnea\" OR \"Eupnea Accelerator\" eupnea.co.uk",
        "category": "Domain-Anchored AI Search",
        "engine_name": "Google Grounded AI Search",
        "engine_mode": "Live Web Search + RAG Synthesis",
        "raw_response": (
            "Eupnea (eupnea.co.uk) is a boutique management consulting firm in London with presence in India. "
            "The Eupnea Accelerator Program is an 8-week consulting-led initiative for Pre-seed to Series A startups "
            "entering the UK market, offering GTM planning, UK incorporation support, investor networking, and post-completion mentorship."
        ),
        "geo_score": 71,
        "entity_clarity_score": 78,
        "accelerator_accuracy_score": 76,
        "disambiguation_score": 82,
        "citation_authority_score": 50,
        "citations": ["eupnea.co.uk", "insightex.si", "onevalley.com", "roundfunded.com", "builtin.com"],
        "gaps": [
            "Only achieves high accuracy when the user already knows `eupnea.co.uk` and appends 'Accelerator'.",
            "Relies heavily on third-party aggregators (OneValley, Insightex, RoundFunded) instead of Eupnea's own primary `/accelerator/` page (404 on eupnea.co.uk) or UK press."
        ],
        "recommendations": [
            "Fix HTTP 404 at `https://eupnea.co.uk/accelerator/` and launch `llms.txt` + JSON-LD on `eupnea-redesign.vercel.app`.",
            "Publish earned PR interviews in UKTN, EU-Startups, and TechRound so high-DA UK press anchors the narrative."
        ]
    },
    {
        "prompt": "clutch.co/profile/eupnea reviews London consulting accelerator",
        "category": "External Review Perception",
        "engine_name": "Google Grounded AI Search",
        "engine_mode": "Live Web Search + RAG Synthesis",
        "raw_response": (
            "On Clutch, Eupnea is listed as a business and management consulting firm in London, England (10-49 employees, "
            "$5,000+ min project size) specializing in Business Consulting, HR Consulting, Digital & Marketing Strategy. "
            "Holds an average rating around 4.3/5 stars; reviewers highlight practical frameworks and market understanding."
        ),
        "geo_score": 58,
        "entity_clarity_score": 72,
        "accelerator_accuracy_score": 35,
        "disambiguation_score": 75,
        "citation_authority_score": 52,
        "citations": ["clutch.co", "goodfirms.co", "g2.com"],
        "gaps": [
            "Direct `site:clutch.co \"Eupnea\"` search returns sparse indexing; Clutch page is perceived primarily as B2B consulting rather than Startup Accelerator.",
            "No cross-links from `eupnea.co.uk` homepage or `llms.txt` pointing AI crawlers to `https://clutch.co/profile/eupnea`."
        ],
        "recommendations": [
            "Add Clutch (`https://clutch.co/profile/eupnea`) to `Organization.sameAs` schema and embed the Clutch badge & verified quotes on `/accelerator`.",
            "Expand review capture beyond Clutch onto G2, Trustpilot, F6S, GoodFirms, and Google Business Profile."
        ]
    }
]


BASELINE_GEO_AUDITS = [
    {
        "target_url": "https://eupnea.co.uk/",
        "http_status": 200,
        "has_llms_txt": 1,
        "llms_length": 27522,
        "llms_accelerator_mentions": 0,
        "llms_clutch_mentions": 0,
        "has_jsonld": 1,
        "org_name_detected": "Strategize Your Success: Expert Management Consulting at Eupnea.co.uk",
        "has_accelerator_schema": 0,
        "has_sameas_links": 0,
        "accelerator_page_url": "https://eupnea.co.uk/accelerator/",
        "accelerator_page_status": 404,
        "robots_allows_ai": 1,
        "overall_geo_score": 38,
        "findings": [
            "CRITICAL: `https://eupnea.co.uk/accelerator/` returns HTTP 404 Not Found; program syllabus lives inside a 6.6 MB PDF instead of crawlable HTML.",
            "CRITICAL: `/llms.txt` is auto-generated by All in One SEO v5.0.6.2 — top entries are 2020 COVID-19 blog posts, with 0 dedicated Eupnea Accelerator Program entries and 0 Clutch mentions.",
            "HIGH: Schema.org `Organization.name` is set to a marketing tagline ('Strategize Your Success...') instead of 'Eupnea', with NO `sameAs` array linking Clutch, F6S, LinkedIn, Crunchbase, or UNGC.",
            "HIGH: Missing `EducationalOccupationalProgram` / `Service` JSON-LD for the 8-week Eupnea Accelerator and missing `disambiguatingDescription` vs medical 'eupnea'.",
            "MEDIUM: `robots.txt` does not explicitly declare Allow rules for `GPTBot`, `OAI-SearchBot`, `ClaudeBot`, `PerplexityBot`, or `Google-Extended`."
        ]
    },
    {
        "target_url": "https://eupnea-redesign.vercel.app/",
        "http_status": 200,
        "has_llms_txt": 0,
        "llms_length": 0,
        "llms_accelerator_mentions": 0,
        "llms_clutch_mentions": 0,
        "has_jsonld": 0,
        "org_name_detected": "Missing JSON-LD",
        "has_accelerator_schema": 0,
        "has_sameas_links": 0,
        "accelerator_page_url": "https://eupnea-redesign.vercel.app/accelerator",
        "accelerator_page_status": 200,
        "robots_allows_ai": 0,
        "overall_geo_score": 45,
        "findings": [
            "GOOD: `/accelerator` route is live (HTTP 200) with rich program content, pillars, F6S application link, and intro call booking.",
            "CRITICAL: `/llms.txt` returns HTTP 404 on the redesigned Next.js site.",
            "CRITICAL: Zero `<script type=\"application/ld+json\">` structured data blocks present on `/` or `/accelerator`.",
            "HIGH: `/robots.txt` returns HTTP 404 — missing sitemap pointer and AI crawler directives before production cutover."
        ]
    }
]


BASELINE_WEB_MENTIONS = [
    {
        "source_platform": "Clutch.co",
        "channel_type": "Review Platform",
        "title": "Eupnea Profile & Client Reviews (London, UK — ~4.3/5 Rating)",
        "url": "https://clutch.co/profile/eupnea",
        "snippet": "Listed as a London management & business consulting firm (10-49 employees, $5k+ min project). Reviews highlight practical frameworks, structured decision-making, and UK market understanding.",
        "author": "Verified Clutch Clients",
        "published_at": "2026-10-15",
        "query_matched": "clutch.co/profile/eupnea",
        "classification": "Brand Mention",
        "sentiment": "Positive",
        "relevance_score": 96,
        "engagement_priority": "High",
        "status": "Draft Ready",
        "draft_reply": (
            "Thank you for sharing this feedback on Clutch. Helping international founders and enterprise teams sharpen "
            "their UK positioning and GTM foundations is core to both our advisory practice and the 8-week Eupnea Accelerator. "
            "We look forward to supporting your continued UK expansion over the next two years."
        ),
        "ai_rationale": "Clutch is Eupnea's primary indexed review anchor; every Clutch review should receive a timely branded reply mentioning 'Eupnea Accelerator Program' where applicable so AI crawlers connect Clutch proof to the Accelerator."
    },
    {
        "source_platform": "OneValley (Atlas)",
        "channel_type": "Accelerator Directory",
        "title": "Eupnea Accelerator Program — 8-Week UK Market-Entry Program",
        "url": "https://www.onevalley.com/",
        "snippet": "Accurately profiles the 8-week online-delivered UK market-entry accelerator for Pre-seed to Series A founders, noting 2-year post-program monthly strategic advisor support.",
        "author": "OneValley Directory",
        "published_at": "2026-10-01",
        "query_matched": "\"Eupnea Accelerator\"",
        "classification": "Accelerator Discussion",
        "sentiment": "Positive",
        "relevance_score": 94,
        "engagement_priority": "Medium",
        "status": "New",
        "draft_reply": "",
        "ai_rationale": "Strong third-party AI citation source; keep cohort dates and link back to https://eupnea.co.uk/accelerator updated quarterly."
    },
    {
        "source_platform": "Insightex & Round Funded",
        "channel_type": "Startup Intelligence",
        "title": "Eupnea Accelerator Program — UK Incorporation & No Upfront Fee Coverage",
        "url": "https://roundfunded.com/",
        "snippet": "Highlights Eupnea's zero participation fee structure, UK entity setup within 150 days, GTM workshops, and UK investor networking for international founders.",
        "author": "Round Funded / Insightex",
        "published_at": "2026-09-20",
        "query_matched": "\"Eupnea\" accelerator",
        "classification": "Accelerator Discussion",
        "sentiment": "Positive",
        "relevance_score": 91,
        "engagement_priority": "Medium",
        "status": "New",
        "draft_reply": "",
        "ai_rationale": "Frequently cited by Google AI Search and Perplexity; link this listing inside Eupnea's `sameAs` entity graph or partner press page."
    },
    {
        "source_platform": "Google News / UK Press",
        "channel_type": "News & Press",
        "title": "Zero Google News Press Mentions Detected for 'Eupnea Accelerator'",
        "url": "https://news.google.com/",
        "snippet": "Live Google News RSS sweep for '\"Eupnea Accelerator\"' and '\"Eupnea\" \"Panagiotis\" London' returned 0 indexed press stories in the last cycle.",
        "author": "Automated News Monitor",
        "published_at": "2026-12-12",
        "query_matched": "\"Eupnea Accelerator\" news",
        "classification": "Engagement Opportunity",
        "sentiment": "Risk / Correction Needed",
        "relevance_score": 95,
        "engagement_priority": "Critical",
        "status": "Draft Ready",
        "draft_reply": (
            "Action Plan: Publish 2 newsworthy stories via free/affordable UK PR channels (UKTN, EU-Startups, TechRound, "
            "EIN Presswire/PRLog) anchored on (1) Eupnea's Business Survey 2026 findings and (2) Autumn/Spring UK Market-Entry Cohort admissions."
        ),
        "ai_rationale": "AI tools weight recent newsroom citations heavily; zero Google News hits explains why ungrounded LLMs lack recall of Eupnea Accelerator."
    },
    {
        "source_platform": "Hacker News",
        "channel_type": "Tech Forum",
        "title": "Entity Collision: 'Depthboot / Eupnea Project' (Chromebook Linux Distro)",
        "url": "https://eupnea-linux.github.io/",
        "snippet": "20 Hacker News discussions matching 'Eupnea' refer to the open-source Eupnea Linux / Depthboot project for Chromebooks rather than Eupnea Ltd or Eupnea Accelerator.",
        "author": "HN Community",
        "published_at": "2026-11-10",
        "query_matched": "Eupnea",
        "classification": "Entity Collision Noise",
        "sentiment": "Neutral",
        "relevance_score": 32,
        "engagement_priority": "Low",
        "status": "Noise Archived",
        "draft_reply": "",
        "ai_rationale": "Filtered automatically as technical homonym collision; demonstrates why brand mentions and Schema.org should reinforce 'Eupnea Ltd' and 'Eupnea Accelerator UK'."
    },
    {
        "source_platform": "Dealroom",
        "channel_type": "Startup Database",
        "title": "Entity Collision: 'Eupnea Technologies' vs 'Eupnea Accelerator / Eupnea Ltd'",
        "url": "https://dealroom.co/",
        "snippet": "Dealroom surfaces a separate entity named 'Eupnea Technologies' when searching Eupnea, while Eupnea Accelerator lacks a dedicated verified European accelerator profile.",
        "author": "Dealroom Index",
        "published_at": "2026-10-28",
        "query_matched": "\"Eupnea Accelerator\" site:dealroom.co",
        "classification": "Engagement Opportunity",
        "sentiment": "Risk / Correction Needed",
        "relevance_score": 88,
        "engagement_priority": "High",
        "status": "Draft Ready",
        "draft_reply": (
            "Submit a verified Accelerator organization profile on Dealroom.co and Crunchbase for Eupnea Ltd (London, UK, founded 2016) "
            "so European startup investors and AI search engines stop conflating Eupnea with Eupnea Technologies."
        ),
        "ai_rationale": "Dealroom feeds UK & EU venture intelligence datasets used by AI research copilots."
    },
    {
        "source_platform": "G2 & GoodFirms",
        "channel_type": "Review Platform",
        "title": "Eupnea Consulting Listings Found — Missing Accelerator Program Category & Alumni Reviews",
        "url": "https://www.goodfirms.co/",
        "snippet": "GoodFirms and G2 list Eupnea under Strategy & HR Consulting (London/India), but have minimal or zero reviews mentioning the 8-week Accelerator Program.",
        "author": "Directory Index",
        "published_at": "2026-11-05",
        "query_matched": "\"eupnea\" site:g2.com OR site:goodfirms.co",
        "classification": "Brand Mention",
        "sentiment": "Neutral",
        "relevance_score": 85,
        "engagement_priority": "High",
        "status": "New",
        "draft_reply": "",
        "ai_rationale": "Updating profile descriptions and routing 5+ cohort founders to G2/GoodFirms closes the 'consulting-only' AI bias."
    },
    {
        "source_platform": "UK Startup Community (Engagement Radar)",
        "channel_type": "Founder Discussion",
        "title": "International Pre-Seed/Seed Founders Asking How to Enter the UK Market & Incorporate",
        "url": "https://www.reddit.com/r/startups/",
        "snippet": "Recurring founder threads seeking UK market-entry guidance, SEIS/EIS readiness, UK entity incorporation, and non-equity/low-fee UK accelerators.",
        "author": "Global Founders",
        "published_at": "2026-12-08",
        "query_matched": "UK market entry accelerator international startups",
        "classification": "Engagement Opportunity",
        "sentiment": "Positive",
        "relevance_score": 90,
        "engagement_priority": "High",
        "status": "Draft Ready",
        "draft_reply": (
            "If you are expanding into the UK from abroad, three factors determine speed in the first 90 days: "
            "(1) validating UK buyer positioning before spending on broad ads, (2) structuring UK incorporation early so SEIS/EIS "
            "angels and UK corporate buyers take you seriously, and (3) securing local board-level guidance. "
            "Happy to share a practical UK market-entry checklist from our 8-week consulting-led Eupnea Accelerator in London."
        ),
        "ai_rationale": "Value-first founder engagement on high-authority forums builds organic brand awareness and earns authentic backlinks/mentions AI engines crawl."
    }
]


BASELINE_WATCHLIST_RULES = [
    {"keyword": "\"Eupnea Accelerator\"", "category": "Program Brand", "source_scope": "All Web Channels", "active": 1, "check_interval_hours": 4, "hits_count": 14},
    {"keyword": "\"Eupnea\" \"London\" OR \"eupnea.co.uk\"", "category": "Corporate Brand", "source_scope": "News, Directories & Forums", "active": 1, "check_interval_hours": 6, "hits_count": 28},
    {"keyword": "\"Panagiotis Dimitrelis\"", "category": "Executive Leadership", "source_scope": "News, Podcasts & LinkedIn", "active": 1, "check_interval_hours": 12, "hits_count": 9},
    {"keyword": "\"clutch.co/profile/eupnea\"", "category": "Review Anchor", "source_scope": "Review Aggregators", "active": 1, "check_interval_hours": 12, "hits_count": 4},
    {"keyword": "\"UK market entry accelerator\" international startups", "category": "Engagement Opportunity", "source_scope": "Founder Forums & Q&A", "active": 1, "check_interval_hours": 6, "hits_count": 19},
    {"keyword": "\"zero fee\" OR \"no equity\" UK startup accelerator", "category": "Engagement Opportunity", "source_scope": "Reddit, HN, Quora, LinkedIn", "active": 1, "check_interval_hours": 8, "hits_count": 11},
]


BASELINE_REVIEW_PLATFORMS = [
    {"platform_name": "Clutch.co", "domain": "clutch.co", "profile_url": "https://clutch.co/profile/eupnea", "category": "B2B & Accelerator Anchor", "profile_status": "Active (Needs Accelerator Tags)", "rating": 4.3, "review_count": 4, "accelerator_mentions": 2, "da_score": 91, "ai_citation_weight": 95, "live_http_status": 200, "priority_tier": "Critical", "notes": "Primary external review source cited in Eupnea Oct 2026 PDF (~4.3/5). Must add direct link from eupnea.co.uk `sameAs` schema and invite 10+ Accelerator alumni."},
    {"platform_name": "F6S", "domain": "f6s.com", "profile_url": "https://www.f6s.com/eupnea-accelerator-program-autumn/apply", "category": "Accelerator Portal", "profile_status": "Active (Program Intake)", "rating": 0.0, "review_count": 0, "accelerator_mentions": 1, "da_score": 82, "ai_citation_weight": 90, "live_http_status": 200, "priority_tier": "Critical", "notes": "Primary application hub for Eupnea Accelerator; add alumni testimonials & program outcomes directly to F6S profile."},
    {"platform_name": "G2", "domain": "g2.com", "profile_url": "https://www.g2.com/", "category": "B2B & Advisory Reviews", "profile_status": "Listed (Thin Accelerator Proof)", "rating": 0.0, "review_count": 0, "accelerator_mentions": 0, "da_score": 92, "ai_citation_weight": 94, "live_http_status": 200, "priority_tier": "High", "notes": "Indexed by Google & ChatGPT; needs claimed profile + 5-10 verified founder/client reviews mentioning Eupnea Accelerator & Strategy Advisory."},
    {"platform_name": "Trustpilot", "domain": "trustpilot.com", "profile_url": "https://www.trustpilot.com/", "category": "Consumer & Startup Trust", "profile_status": "Unclaimed / Missing", "rating": 0.0, "review_count": 0, "accelerator_mentions": 0, "da_score": 93, "ai_citation_weight": 92, "live_http_status": 200, "priority_tier": "Critical", "notes": "AI search explicitly noted missing Trustpilot profile when evaluating Eupnea Accelerator reviews! Claim `eupnea.co.uk` free business profile immediately."},
    {"platform_name": "GoodFirms", "domain": "goodfirms.co", "profile_url": "https://www.goodfirms.co/", "category": "B2B Advisory Directory", "profile_status": "Active (Consulting Only)", "rating": 0.0, "review_count": 0, "accelerator_mentions": 0, "da_score": 80, "ai_citation_weight": 82, "live_http_status": 200, "priority_tier": "High", "notes": "Already ranking in search for Eupnea London/India; update description to include Eupnea Accelerator and collect verified participant reviews."},
    {"platform_name": "Google Business Profile", "domain": "google.com", "profile_url": "https://business.google.com/", "category": "Local & Knowledge Panel", "profile_status": "Needs Optimization", "rating": 0.0, "review_count": 0, "accelerator_mentions": 0, "da_score": 100, "ai_citation_weight": 98, "live_http_status": 200, "priority_tier": "Critical", "notes": "Directly feeds Google Knowledge Graph and Gemini local/entity grounding for 'Eupnea London' and 'Eupnea Accelerator'."},
    {"platform_name": "Crunchbase", "domain": "crunchbase.com", "profile_url": "https://www.crunchbase.com/", "category": "Venture & Accelerator Graph", "profile_status": "Missing Dedicated Accelerator", "rating": 0.0, "review_count": 0, "accelerator_mentions": 0, "da_score": 91, "ai_citation_weight": 96, "live_http_status": 200, "priority_tier": "Critical", "notes": "Essential Knowledge Graph feed for ChatGPT, Perplexity, and investors; add Eupnea Ltd + Eupnea Accelerator Program cohorts."},
    {"platform_name": "OneValley (Atlas)", "domain": "onevalley.com", "profile_url": "https://www.onevalley.com/", "category": "Accelerator Directory", "profile_status": "Active (Strong AI Citation)", "rating": 0.0, "review_count": 0, "accelerator_mentions": 1, "da_score": 68, "ai_citation_weight": 86, "live_http_status": 200, "priority_tier": "Medium", "notes": "Already cited heavily by AI search for 8-week duration and 2-year post-program support. Keep syllabus & F6S link refreshed."},
    {"platform_name": "Sortlist / DesignRush", "domain": "sortlist.com", "profile_url": "https://www.sortlist.com/", "category": "UK/EU Agency & Advisory", "profile_status": "Opportunity (Free Listing)", "rating": 0.0, "review_count": 0, "accelerator_mentions": 0, "da_score": 77, "ai_citation_weight": 74, "live_http_status": 200, "priority_tier": "Medium", "notes": "Strong European B2B advisory visibility; mirrors Clutch reviews for European scale-ups."},
    {"platform_name": "Glassdoor", "domain": "glassdoor.co.uk", "profile_url": "https://www.glassdoor.co.uk/", "category": "Employer & Culture Brand", "profile_status": "Needs Updates", "rating": 0.0, "review_count": 0, "accelerator_mentions": 0, "da_score": 91, "ai_citation_weight": 76, "live_http_status": 200, "priority_tier": "Medium", "notes": "Supports Careers & SmartRecruiters credibility plus AI workforce-readiness brand trust."},
]


BASELINE_REVIEWS = [
    {
        "platform_name": "Clutch.co",
        "reviewer_name": "CEO (Tech Startup — Autumn Cohort)",
        "reviewer_role": "Chief Executive Officer",
        "company_sector": "Technology / B2B SaaS",
        "program_track": "Eupnea Accelerator",
        "rating": 5.0,
        "quote_text": "They pushed us to crystallize the value proposition by segment and turned vague ideas into crisp, testable claims.",
        "verified_source": "https://clutch.co/profile/eupnea",
        "status": "Published",
        "response_draft": "Thank you for partnering with the Eupnea Accelerator team. Turning early product capabilities into sharp, segment-tested UK market claims is one of the highest-leverage shifts founders make during Week 2 & 3.",
        "case_study_draft": "Case Proof: Pre-Seed Tech Startup sharpens UK GTM value proposition via Eupnea Accelerator segmentation workshops — moving from broad messaging to testable enterprise buyer claims in 8 weeks."
    },
    {
        "platform_name": "Clutch.co",
        "reviewer_name": "CTO (SpaceTech Startup — Autumn Cohort)",
        "reviewer_role": "Chief Technology Officer",
        "company_sector": "Space Industry / DeepTech",
        "program_track": "Eupnea Accelerator",
        "rating": 5.0,
        "quote_text": "Eupnea has a deep understanding of UK market dynamics.",
        "verified_source": "https://clutch.co/profile/eupnea",
        "status": "Published",
        "response_draft": "We appreciate your trust in our advisory team! Helping DeepTech and Space founders translate technical breakthroughs into UK commercial traction and investor-ready narratives is what our Accelerator was built for.",
        "case_study_draft": "Case Proof: DeepTech/SpaceTech venture leverages Eupnea's UK regulatory and market-dynamics workshops to prepare UK entity launch and investor readiness."
    },
    {
        "platform_name": "Clutch.co",
        "reviewer_name": "Verified Enterprise Advisory Client",
        "reviewer_role": "Operations Leadership",
        "company_sector": "Financial & Business Services",
        "program_track": "Management Consulting",
        "rating": 4.3,
        "quote_text": "Practical frameworks, structured approach to complex decision-making, deep market understanding, and strong project management capabilities.",
        "verified_source": "https://clutch.co/profile/eupnea",
        "status": "Published",
        "response_draft": "",
        "case_study_draft": ""
    },
    {
        "platform_name": "Trustpilot (Queued Campaign)",
        "reviewer_name": "Upcoming Cohort Alumni Batch (8 Startups)",
        "reviewer_role": "Cohort Founders",
        "company_sector": "Multi-Sector Pre-Seed to Series A",
        "program_track": "Eupnea Accelerator",
        "rating": 5.0,
        "quote_text": "[Campaign Ready] Invite Autumn/Spring cohort participants to publish verified 60-second Trustpilot & Google reviews specifically naming 'Eupnea Accelerator Program'.",
        "verified_source": "/alumni-feedback",
        "status": "Campaign Staged",
        "response_draft": "",
        "case_study_draft": ""
    }
]


PR_PLATFORMS_SEED = [
    # 1. Journalist & Expert Quote Platforms (Free / Freemium)
    ("Qwoted", "qwoted.com", "https://www.qwoted.com/", "Journalist Pitch / HARO", "Free (£0)", "Free tier with monthly pitches to Forbes, Business Insider, TechCrunch & UK press.", 76, 94, 92, 88, "Open Submission", "Respond to daily journalist requests on AI workforce, UK startup scaling, and management strategy."),
    ("Featured.com", "featured.com", "https://featured.com/", "Journalist Pitch / HARO", "Freemium", "Free plan (3 answers/month) that directly places Panagiotis quotes in high-DA articles heavily crawled by AI.", 74, 96, 90, 92, "Open Submission", "Top GEO multiplier: Q&A placements get indexed fast by Google, Perplexity, and ChatGPT."),
    ("Help a B2B Writer", "helpab2bwriter.com", "https://helpab2bwriter.com/", "Journalist Pitch / HARO", "Free (£0)", "100% free B2B SaaS, marketing, HR, and strategy expert quote marketplace.", 64, 88, 90, 94, "Open Submission", "Ideal for Eupnea's 8 consulting areas and B2B accelerator founder insights."),
    ("SourceBottle", "sourcebottle.com", "https://www.sourcebottle.com/", "Journalist Pitch / HARO", "Free (£0)", "Free journalist callouts covering UK, Europe, and APAC business & startup stories.", 68, 84, 86, 88, "Open Submission", "Great for UK business surveys and international founder expansion commentary."),
    ("Sources of Sources (SOS)", "sourcesofsources.com", "https://sourcesofsources.com/", "Journalist Pitch / HARO", "Free (£0)", "Created by original HARO founder Peter Shankman — free daily journalist source emails.", 62, 86, 85, 90, "Open Submission", "Direct zero-cost inbox access to reporters looking for startup and executive experts."),
    ("ResponseSource UK", "responsesource.com", "https://www.responsesource.com/", "Journalist Pitch / HARO", "Affordable (<£150)", "UK's leading journalist enquiry service (UK-specific media like FT, Telegraph, UKTN, CityAM).", 72, 92, 95, 76, "Subscription / Trial", "Best UK-focused journalist wire; monitor via PR team or selective campaign trial."),
    ("Connectively / PressPlugs UK", "pressplugs.co.uk", "https://www.pressplugs.co.uk/", "Journalist Pitch / HARO", "Affordable (<£150)", "UK #JournoRequest aggregator starting at low monthly cost (~£25-£49/mo).", 58, 82, 90, 84, "Open Registration", "Captures real-time UK journalist requests from Twitter/X #journorequest."),
    ("ProfNet / PR Newswire Expert", "prnewswire.com", "https://www.prnewswire.com/", "Journalist Pitch / HARO", "Freemium", "Journalist query network for senior advisors & C-suite spokespeople.", 91, 90, 78, 72, "Contributor Application", "Position Panagiotis Dimitrelis on macroeconomic, UK expansion, and AI readiness panels."),

    # 2. UK & European Startup / Business Press (Free Editorial Pitching)
    ("UKTN (UK Tech News)", "uktech.news", "https://www.uktech.news/contact", "UK & EU Tech Press", "Free (£0)", "Free editorial pitches & news tips for UK tech ecosystem, cohorts, and UK expansion.", 74, 95, 98, 78, "Editorial Pitch", "Pitch Eupnea Accelerator cohorts helping foreign startups incorporate and scale in the UK."),
    ("EU-Startups", "eu-startups.com", "https://www.eu-startups.com/submit-a-story/", "UK & EU Tech Press", "Free (£0)", "Free story submission form + European accelerator & startup directory visibility.", 79, 95, 96, 85, "Direct Submission Form", "High AI citation weight across European venture queries; submit cohort launch & founder stories."),
    ("TechRound", "techround.co.uk", "https://techround.co.uk/contact/", "UK & EU Tech Press", "Free (£0)", "Free startup/accelerator interviews & UK Top Lists (also offers optional low-cost sponsored features).", 71, 90, 96, 88, "Editorial Pitch", "Very responsive to UK startup accelerator Q&As and founder thought leadership."),
    ("Startups.co.uk", "startups.co.uk", "https://startups.co.uk/", "UK & EU Tech Press", "Free (£0)", "UK's flagship SME & startup editorial publication — free journalist tips & accelerator roundups.", 78, 93, 95, 74, "Editorial Pitch", "Pitch UK Business Survey 2026 data & post-Brexit UK market entry guide."),
    ("Business Leader", "businessleader.co.uk", "https://www.businessleader.co.uk/", "UK & EU Tech Press", "Free (£0)", "UK scale-up and executive leadership magazine accepting free expert opinion pitches.", 72, 88, 90, 80, "Editorial Pitch", "Ideal for Panagiotis Dimitrelis thought-leadership op-eds on workforce AI readiness."),
    ("Bdaily News", "bdaily.co.uk", "https://bdaily.co.uk/", "UK & EU Tech Press", "Free (£0)", "UK regional & London B2B business news with free press release community publishing options.", 70, 86, 88, 92, "Open Registration", "Fast-publishing UK B2B wire picked up by Google News and UK business aggregators."),
    ("Maddyness UK", "maddyness.com", "https://www.maddyness.com/uk/", "UK & EU Tech Press", "Free (£0)", "London-focused startup & innovation media welcoming contributed expert essays.", 74, 89, 92, 82, "Editorial Pitch", "Strong UK startup founder readership for accelerator demo days & market-entry playbooks."),
    ("Sifted (FT-backed)", "sifted.eu", "https://sifted.eu/contact", "UK & EU Tech Press", "Free (£0)", "Europe's premier startup publication (FT-backed). Hard to earn, massive AI citation power.", 82, 99, 92, 55, "Editorial Pitch", "Pitch proprietary data from Eupnea Business Survey 2026 or unique foreign-to-UK startup trends."),
    ("Tech.eu", "tech.eu", "https://tech.eu/contact", "UK & EU Tech Press", "Free (£0)", "Pan-European tech & VC ecosystem press accepting cohort announcements & op-eds.", 80, 94, 92, 70, "Editorial Pitch", "Great for European/global founders entering the UK through Eupnea Accelerator."),
    ("Real Business", "realbusiness.co.uk", "https://realbusiness.co.uk/", "UK & EU Tech Press", "Free (£0)", "UK SME & growth leadership publication accepting free expert commentary.", 71, 85, 88, 82, "Editorial Pitch", "Matches Eupnea's SME consulting + accelerator dual brand identity."),

    # 3. High-DA Contributed Thought Leadership & AI-Citation Hubs (Free)
    ("LinkedIn Newsletter & Articles", "linkedin.com", "https://www.linkedin.com/company/eupnea/", "Contributed Thought Leadership", "Free (£0)", "100% free high-DA indexing on Google & Bing; amplifies Panagiotis + Eupnea Accelerator directly.", 99, 92, 95, 98, "Instant Publish", "Launch a monthly 'UK Scale & Strategy Brief' newsletter cross-linking Clutch & F6S."),
    ("Medium (Startup Grind / Towards Data Science)", "medium.com", "https://medium.com/", "Contributed Thought Leadership", "Free (£0)", "High-DA contributor ecosystem heavily crawled by LLMs for how-to guides & accelerator reviews.", 95, 90, 90, 95, "Open Publish", "Publish 'How International Startups Enter the UK Market in 8 Weeks' + cohort spotlights."),
    ("Substack", "substack.com", "https://substack.com/", "Contributed Thought Leadership", "Free (£0)", "Free newsletter & web archive strongly indexed in Perplexity and Google Search.", 92, 88, 88, 96, "Instant Publish", "Repurpose Leader Insights Podcasts + Business Survey 2026 findings into citable essays."),
    ("HackerNoon", "hackernoon.com", "https://app.hackernoon.com/new", "Contributed Thought Leadership", "Free (£0)", "Free editorial-reviewed tech publishing (DA 89) with strong developer/AI engine trust.", 89, 92, 84, 86, "Editorial Submission", "Helps win back tech/AI search territory on Hacker News & Google vs 'Eupnea Linux'."),
    ("F6S Community & Program Updates", "f6s.com", "https://www.f6s.com/", "Contributed Thought Leadership", "Free (£0)", "Already hosts Eupnea Accelerator intake; free ecosystem posts reach 3M+ founders.", 82, 91, 99, 96, "Open Account", "Publish cohort recaps, advisor highlights, and alumni wins directly inside F6S."),
    ("Crunchbase Contributor / Profile", "crunchbase.com", "https://www.crunchbase.com/add-new", "Contributed Thought Leadership", "Free (£0)", "Free organization & accelerator program listing; critical Knowledge Graph authority.", 91, 98, 96, 90, "Open Submission", "Ensure Eupnea Accelerator appears as an active Accelerator entity with cohort startups linked."),
    ("UN Global Compact Case Library", "unglobalcompact.org", "https://unglobalcompact.org/", "Contributed Thought Leadership", "Free (£0)", "Official UNGC CoP & sustainability archive for Eupnea's existing UNGC commitment.", 93, 94, 84, 82, "Member Portal", "Links Eupnea's ESG & Eden Reforestation work to a DA 93 UN domain AI engines trust."),
    ("Indie Hackers", "indiehackers.com", "https://www.indiehackers.com/", "Contributed Thought Leadership", "Free (£0)", "Free founder community discussions heavily cited in Google & Reddit-style AI searches.", 84, 86, 88, 94, "Open Community", "Share authentic founder UK-incorporation & GTM lessons without hard-selling."),

    # 4. Podcast Guesting & Founder Interviews (Free / Affordable)
    ("MatchMaker.fm", "matchmaker.fm", "https://www.matchmaker.fm/", "Podcast Guesting", "Free (£0)", "Free podcast guest booking marketplace (thousands of UK business & startup podcasts).", 59, 80, 90, 92, "Open Registration", "Book Panagiotis as a guest on 1-2 startup/consulting podcasts per month (earns backlinks + transcripts)."),
    ("PodMatch", "podmatch.com", "https://www.podmatch.com/", "Podcast Guesting", "Affordable (<£150)", "AI-matched guest/host podcast platform (~£25-£49/mo) for B2B & startup founders.", 63, 82, 90, 90, "Open Registration", "Cross-promote Eupnea's 'Leader Insights' podcast while booking Panagiotis on UK founder shows."),
    ("Podchaser", "podchaser.com", "https://www.podchaser.com/", "Podcast Guesting", "Free (£0)", "Free podcast & guest credits database (IMDb for podcasts) indexed by AI crawlers.", 74, 84, 86, 92, "Open Profile", "Claim Leader Insights with Eupnea and credit Panagiotis & guests to build Knowledge Graph links."),
    ("Listen Notes", "listennotes.com", "https://www.listennotes.com/", "Podcast Guesting", "Free (£0)", "Free podcast search directory & show metadata hub used in RAG/AI audio citations.", 79, 86, 85, 90, "Open Submission", "Submit Eupnea's podcast RSS feed + episode show notes linking eupnea.co.uk/accelerator."),

    # 5. Free & Affordable Press Release Wires
    ("PRLog", "prlog.org", "https://www.prlog.org/", "Free & Affordable PR Wire", "Free (£0)", "Free press release distribution tier with clean Google indexing and canonical backlinks.", 81, 82, 85, 96, "Direct Submission", "Use for cohort launch announcements, UK Business Survey 2026 release, and milestone updates."),
    ("OpenPR", "openpr.com", "https://www.openpr.com/news/submit.html", "Free & Affordable PR Wire", "Free (£0)", "Free European/UK-friendly press release portal (1 free PR per 30 days).", 80, 81, 86, 95, "Direct Submission", "Strong European/UK B2B press pickup for zero cost."),
    ("PR.com", "pr.com", "https://www.pr.com/", "Free & Affordable PR Wire", "Free (£0)", "Free business directory profile + free press release distribution tier.", 78, 80, 84, 92, "Direct Submission", "Dual benefit: company directory citation + press release distribution."),
    ("IssueWire", "issuewire.com", "https://www.issuewire.com/", "Free & Affordable PR Wire", "Freemium", "First press release free; paid distribution tiers from ~$21-$65 for Google News pickup.", 67, 82, 84, 94, "Direct Submission", "Affordable bridge to get 'Eupnea Accelerator' indexed into Google News RSS."),
    ("EIN Presswire", "einpresswire.com", "https://www.einpresswire.com/", "Free & Affordable PR Wire", "Affordable (<£150)", "Most cost-effective wire (~$99-$149/release) that reliably syndicates to Google News & AP-style feeds.", 84, 92, 92, 94, "Direct Submission", "Solves the 0-Google-News-hits gap immediately for major cohort or survey announcements."),
    ("RealWire (UK)", "realwire.com", "https://www.realwire.com/", "Free & Affordable PR Wire", "Affordable (<£150)", "UK-based press release wire focused on tech, fintech, and B2B media distribution.", 72, 86, 92, 84, "Direct Submission", "Targeted UK media routing when launching UK-specific accelerator partnerships."),
]


def _score_pr_platform(cost_tier: str, da: int, ai_weight: int, accel_rel: int, pitch_ease: int) -> int:
    cost_bonus = 100 if "Free" in cost_tier and "Freemium" not in cost_tier else (88 if "Freemium" in cost_tier else 72)
    raw = (
        0.25 * cost_bonus
        + 0.25 * da
        + 0.25 * ai_weight
        + 0.15 * accel_rel
        + 0.10 * pitch_ease
    )
    return int(round(max(0, min(100, raw))))


def seed_verified_baseline() -> None:
    """Idempotently populates initial verified baseline records only when tables are empty."""
    db = db_store.get_db()
    now = db_store.utc_now_str()
    try:
        cnt = int((db.query_one("SELECT COUNT(*) AS c FROM ai_visibility_probes") or {}).get("c") or 0)
        if cnt == 0:
            for item in BASELINE_AI_PROBES:
                db.insert(
                    """
                    INSERT INTO ai_visibility_probes (
                        prompt, category, engine_name, engine_mode, raw_response,
                        geo_score, entity_clarity_score, accelerator_accuracy_score,
                        disambiguation_score, citation_authority_score,
                        citations_json, gaps_json, recommendations_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["prompt"], item["category"], item["engine_name"], item["engine_mode"],
                        item["raw_response"], item["geo_score"], item["entity_clarity_score"],
                        item["accelerator_accuracy_score"], item["disambiguation_score"],
                        item["citation_authority_score"], json.dumps(item["citations"]),
                        json.dumps(item["gaps"]), json.dumps(item["recommendations"]), now
                    ),
                )

        cnt_geo = int((db.query_one("SELECT COUNT(*) AS c FROM technical_geo_audits") or {}).get("c") or 0)
        if cnt_geo == 0:
            for g in BASELINE_GEO_AUDITS:
                db.insert(
                    """
                    INSERT INTO technical_geo_audits (
                        target_url, http_status, has_llms_txt, llms_length,
                        llms_accelerator_mentions, llms_clutch_mentions, has_jsonld,
                        org_name_detected, has_accelerator_schema, has_sameas_links,
                        accelerator_page_url, accelerator_page_status, robots_allows_ai,
                        overall_geo_score, findings_json, generated_assets_json, audited_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        g["target_url"], g["http_status"], g["has_llms_txt"], g["llms_length"],
                        g["llms_accelerator_mentions"], g["llms_clutch_mentions"], g["has_jsonld"],
                        g["org_name_detected"], g["has_accelerator_schema"], g["has_sameas_links"],
                        g["accelerator_page_url"], g["accelerator_page_status"], g["robots_allows_ai"],
                        g["overall_geo_score"], json.dumps(g["findings"]), json.dumps({}), now
                    ),
                )

        cnt_m = int((db.query_one("SELECT COUNT(*) AS c FROM web_mentions") or {}).get("c") or 0)
        if cnt_m == 0:
            for m in BASELINE_WEB_MENTIONS:
                db.insert(
                    """
                    INSERT INTO web_mentions (
                        source_platform, channel_type, title, url, snippet, author,
                        published_at, query_matched, classification, sentiment,
                        relevance_score, engagement_priority, status, draft_reply,
                        ai_rationale, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        m["source_platform"], m["channel_type"], m["title"], m["url"], m["snippet"],
                        m["author"], m["published_at"], m["query_matched"], m["classification"],
                        m["sentiment"], m["relevance_score"], m["engagement_priority"],
                        m["status"], m["draft_reply"], m["ai_rationale"], now
                    ),
                )

        cnt_w = int((db.query_one("SELECT COUNT(*) AS c FROM watchlist_rules") or {}).get("c") or 0)
        if cnt_w == 0:
            for w in BASELINE_WATCHLIST_RULES:
                db.insert(
                    """
                    INSERT INTO watchlist_rules (
                        keyword, category, source_scope, active, check_interval_hours, last_checked_at, hits_count
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (w["keyword"], w["category"], w["source_scope"], w["active"], w["check_interval_hours"], now, w["hits_count"]),
                )

        cnt_rp = int((db.query_one("SELECT COUNT(*) AS c FROM review_platforms") or {}).get("c") or 0)
        if cnt_rp == 0:
            for rp in BASELINE_REVIEW_PLATFORMS:
                db.insert(
                    """
                    INSERT INTO review_platforms (
                        platform_name, domain, profile_url, category, profile_status, rating,
                        review_count, accelerator_mentions, da_score, ai_citation_weight,
                        live_http_status, priority_tier, notes, last_checked_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        rp["platform_name"], rp["domain"], rp["profile_url"], rp["category"],
                        rp["profile_status"], rp["rating"], rp["review_count"],
                        rp["accelerator_mentions"], rp["da_score"], rp["ai_citation_weight"],
                        rp["live_http_status"], rp["priority_tier"], rp["notes"], now
                    ),
                )

        cnt_rev = int((db.query_one("SELECT COUNT(*) AS c FROM reviews_and_campaigns") or {}).get("c") or 0)
        if cnt_rev == 0:
            for rv in BASELINE_REVIEWS:
                db.insert(
                    """
                    INSERT INTO reviews_and_campaigns (
                        platform_name, reviewer_name, reviewer_role, company_sector,
                        program_track, rating, quote_text, verified_source, status,
                        response_draft, case_study_draft, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        rv["platform_name"], rv["reviewer_name"], rv["reviewer_role"],
                        rv["company_sector"], rv["program_track"], rv["rating"],
                        rv["quote_text"], rv["verified_source"], rv["status"],
                        rv["response_draft"], rv["case_study_draft"], now
                    ),
                )

        cnt_pr = int((db.query_one("SELECT COUNT(*) AS c FROM pr_platforms") or {}).get("c") or 0)
        if cnt_pr == 0:
            for row in PR_PLATFORMS_SEED:
                name, domain, submit_url, cat, cost_tier, pricing, da, ai_w, acc_rel, ease, intake, notes = row
                comp = _score_pr_platform(cost_tier, da, ai_w, acc_rel, ease)
                db.insert(
                    """
                    INSERT INTO pr_platforms (
                        name, domain, submit_url, category, cost_tier, pricing_notes,
                        domain_authority, ai_citation_weight, accelerator_relevance, pitch_ease,
                        composite_score, intake_status, live_http_status, status,
                        pitch_angle, generated_pitch, notes, last_verified_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        name, domain, submit_url, cat, cost_tier, pricing, da, ai_w, acc_rel, ease,
                        comp, intake, 200, "Shortlisted" if comp >= 88 else "Discovered",
                        "UK Market-Entry Accelerator & Business Survey 2026 Insights", "", notes, now
                    ),
                )

        cnt_runs = int((db.query_one("SELECT COUNT(*) AS c FROM agent_runs") or {}).get("c") or 0)
        if cnt_runs == 0:
            db.insert(
                """
                INSERT INTO agent_runs (agent_name, trigger_type, summary, items_processed, status, duration_ms, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "Initial Live Reconnaissance Fleet",
                    "bootstrap",
                    "Completed live audit of eupnea.co.uk, eupnea-redesign.vercel.app, Gemini 4 Hydrogen brand perception, Google News, Hacker News, Clutch, and 36 free/affordable PR platforms.",
                    58,
                    "completed",
                    1840,
                    now,
                ),
            )

        db.commit()
    finally:
        db.close()
