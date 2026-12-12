"""
Persistent Relational Storage Layer for Eupnea Brand, AI Visibility & Reputation Platform.
Supports PostgreSQL (isolated schema `brand_reputation_p6` via DATABASE_URL / BRAND_DATABASE_URL)
with automatic local SQLite fallback (WAL mode) for local execution.
"""

import json
import os
import sqlite3
from datetime import datetime
from typing import Any, Dict, List, Optional, Sequence

try:
    import psycopg2
    import psycopg2.extras
    HAS_PSYCOPG2 = True
except Exception:
    HAS_PSYCOPG2 = False

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("BRAND_DB_PATH") or os.path.join(BASE_DIR, "eupnea_brand_reputation.db")
PG_SCHEMA = "brand_reputation_p6"


def utc_now_str() -> str:
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def get_pg_dsn() -> str:
    for env_name in ("BRAND_DATABASE_URL", "DATABASE_URL", "POSTGRES_URL", "POSTGRESQL_URL"):
        dsn = (os.environ.get(env_name) or "").strip()
        if dsn:
            if dsn.startswith("postgres://"):
                dsn = "postgresql://" + dsn[len("postgres://"):]
            return dsn
    return ""


def is_postgres_active() -> bool:
    return bool(get_pg_dsn() and HAS_PSYCOPG2)


def get_storage_info() -> Dict[str, Any]:
    pg = is_postgres_active()
    return {
        "engine": "postgresql" if pg else "sqlite",
        "schema": PG_SCHEMA if pg else "main",
        "persistent": pg,
        "postgres_connected": pg,
    }


class UnifiedDB:
    """Thin dual-backend SQL wrapper (PostgreSQL schema `brand_reputation_p6` or local SQLite)."""

    def __init__(self) -> None:
        self.pg_dsn = get_pg_dsn()
        self.is_pg = bool(self.pg_dsn and HAS_PSYCOPG2)
        if self.is_pg:
            self.conn = psycopg2.connect(self.pg_dsn, connect_timeout=10)
            with self.conn.cursor() as cur:
                cur.execute(f"CREATE SCHEMA IF NOT EXISTS {PG_SCHEMA};")
                cur.execute(f"SET search_path TO {PG_SCHEMA}, public;")
            self.conn.commit()
        else:
            self.conn = sqlite3.connect(DB_PATH, timeout=30.0)
            self.conn.row_factory = sqlite3.Row
            self.conn.execute("PRAGMA journal_mode=WAL;")
            self.conn.execute("PRAGMA foreign_keys=ON;")

    def _adapt(self, sql: str) -> str:
        return sql.replace("?", "%s") if self.is_pg else sql

    def execute(self, sql: str, params: Sequence[Any] = ()) -> None:
        q = self._adapt(sql)
        if self.is_pg:
            with self.conn.cursor() as cur:
                cur.execute(q, tuple(params))
        else:
            self.conn.execute(q, tuple(params))

    def insert(self, sql: str, params: Sequence[Any] = ()) -> int:
        if self.is_pg:
            q = self._adapt(sql).rstrip().rstrip(";") + " RETURNING id;"
            with self.conn.cursor() as cur:
                cur.execute(q, tuple(params))
                row = cur.fetchone()
                return int(row[0]) if row else 0
        cur = self.conn.execute(sql, tuple(params))
        return int(cur.lastrowid)

    def query_all(self, sql: str, params: Sequence[Any] = ()) -> List[Dict[str, Any]]:
        q = self._adapt(sql)
        if self.is_pg:
            with self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(q, tuple(params))
                return [dict(r) for r in cur.fetchall()]
        rows = self.conn.execute(q, tuple(params)).fetchall()
        return [dict(r) for r in rows]

    def query_one(self, sql: str, params: Sequence[Any] = ()) -> Optional[Dict[str, Any]]:
        q = self._adapt(sql)
        if self.is_pg:
            with self.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                cur.execute(q, tuple(params))
                row = cur.fetchone()
                return dict(row) if row else None
        row = self.conn.execute(q, tuple(params)).fetchone()
        return dict(row) if row else None

    def commit(self) -> None:
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()


def get_db() -> UnifiedDB:
    return UnifiedDB()


def init_schema() -> None:
    db = get_db()
    pk = "SERIAL PRIMARY KEY" if db.is_pg else "INTEGER PRIMARY KEY AUTOINCREMENT"
    statements = [
        f"""
        CREATE TABLE IF NOT EXISTS ai_visibility_probes (
            id {pk},
            prompt TEXT NOT NULL,
            category TEXT DEFAULT 'Brand Narrative',
            engine_name TEXT NOT NULL,
            engine_mode TEXT DEFAULT 'Parametric LLM',
            raw_response TEXT NOT NULL,
            geo_score INTEGER DEFAULT 0,
            entity_clarity_score INTEGER DEFAULT 0,
            accelerator_accuracy_score INTEGER DEFAULT 0,
            disambiguation_score INTEGER DEFAULT 0,
            citation_authority_score INTEGER DEFAULT 0,
            citations_json TEXT DEFAULT '[]',
            gaps_json TEXT DEFAULT '[]',
            recommendations_json TEXT DEFAULT '[]',
            created_at TEXT NOT NULL
        )
        """,
        f"""
        CREATE TABLE IF NOT EXISTS technical_geo_audits (
            id {pk},
            target_url TEXT NOT NULL,
            http_status INTEGER DEFAULT 0,
            has_llms_txt INTEGER DEFAULT 0,
            llms_length INTEGER DEFAULT 0,
            llms_accelerator_mentions INTEGER DEFAULT 0,
            llms_clutch_mentions INTEGER DEFAULT 0,
            has_jsonld INTEGER DEFAULT 0,
            org_name_detected TEXT DEFAULT '',
            has_accelerator_schema INTEGER DEFAULT 0,
            has_sameas_links INTEGER DEFAULT 0,
            accelerator_page_url TEXT DEFAULT '',
            accelerator_page_status INTEGER DEFAULT 0,
            robots_allows_ai INTEGER DEFAULT 0,
            overall_geo_score INTEGER DEFAULT 0,
            findings_json TEXT DEFAULT '[]',
            generated_assets_json TEXT DEFAULT '{{}}',
            audited_at TEXT NOT NULL
        )
        """,
        f"""
        CREATE TABLE IF NOT EXISTS web_mentions (
            id {pk},
            source_platform TEXT NOT NULL,
            channel_type TEXT DEFAULT 'Web Search',
            title TEXT NOT NULL,
            url TEXT NOT NULL,
            snippet TEXT DEFAULT '',
            author TEXT DEFAULT '',
            published_at TEXT DEFAULT '',
            query_matched TEXT DEFAULT '',
            classification TEXT DEFAULT 'Brand Mention',
            sentiment TEXT DEFAULT 'Neutral',
            relevance_score INTEGER DEFAULT 50,
            engagement_priority TEXT DEFAULT 'Medium',
            status TEXT DEFAULT 'New',
            draft_reply TEXT DEFAULT '',
            ai_rationale TEXT DEFAULT '',
            updated_at TEXT NOT NULL
        )
        """,
        f"""
        CREATE TABLE IF NOT EXISTS watchlist_rules (
            id {pk},
            keyword TEXT NOT NULL,
            category TEXT DEFAULT 'Brand',
            source_scope TEXT DEFAULT 'All Web Channels',
            active INTEGER DEFAULT 1,
            check_interval_hours INTEGER DEFAULT 6,
            last_checked_at TEXT DEFAULT '',
            hits_count INTEGER DEFAULT 0
        )
        """,
        f"""
        CREATE TABLE IF NOT EXISTS review_platforms (
            id {pk},
            platform_name TEXT NOT NULL,
            domain TEXT NOT NULL,
            profile_url TEXT NOT NULL,
            category TEXT DEFAULT 'B2B Advisory',
            profile_status TEXT DEFAULT 'Active',
            rating REAL DEFAULT 0.0,
            review_count INTEGER DEFAULT 0,
            accelerator_mentions INTEGER DEFAULT 0,
            da_score INTEGER DEFAULT 70,
            ai_citation_weight INTEGER DEFAULT 70,
            live_http_status INTEGER DEFAULT 200,
            priority_tier TEXT DEFAULT 'High',
            notes TEXT DEFAULT '',
            last_checked_at TEXT NOT NULL
        )
        """,
        f"""
        CREATE TABLE IF NOT EXISTS reviews_and_campaigns (
            id {pk},
            platform_name TEXT NOT NULL,
            reviewer_name TEXT NOT NULL,
            reviewer_role TEXT DEFAULT '',
            company_sector TEXT DEFAULT '',
            program_track TEXT DEFAULT 'Eupnea Accelerator',
            rating REAL DEFAULT 5.0,
            quote_text TEXT NOT NULL,
            verified_source TEXT DEFAULT '',
            status TEXT DEFAULT 'Published',
            response_draft TEXT DEFAULT '',
            case_study_draft TEXT DEFAULT '',
            created_at TEXT NOT NULL
        )
        """,
        f"""
        CREATE TABLE IF NOT EXISTS pr_platforms (
            id {pk},
            name TEXT NOT NULL,
            domain TEXT NOT NULL,
            submit_url TEXT NOT NULL,
            category TEXT NOT NULL,
            cost_tier TEXT NOT NULL,
            pricing_notes TEXT DEFAULT '',
            domain_authority INTEGER DEFAULT 70,
            ai_citation_weight INTEGER DEFAULT 75,
            accelerator_relevance INTEGER DEFAULT 80,
            pitch_ease INTEGER DEFAULT 75,
            composite_score INTEGER DEFAULT 78,
            intake_status TEXT DEFAULT 'Open Submission',
            live_http_status INTEGER DEFAULT 200,
            status TEXT DEFAULT 'Discovered',
            pitch_angle TEXT DEFAULT '',
            generated_pitch TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            last_verified_at TEXT NOT NULL
        )
        """,
        f"""
        CREATE TABLE IF NOT EXISTS agent_runs (
            id {pk},
            agent_name TEXT NOT NULL,
            trigger_type TEXT DEFAULT 'manual',
            summary TEXT NOT NULL,
            items_processed INTEGER DEFAULT 0,
            status TEXT DEFAULT 'completed',
            duration_ms INTEGER DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """,
        f"""
        CREATE TABLE IF NOT EXISTS brand_settings (
            setting_key TEXT PRIMARY KEY,
            setting_value TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """,
        f"""
        CREATE TABLE IF NOT EXISTS orchestration_agents (
            agent_id TEXT PRIMARY KEY,
            codename TEXT NOT NULL,
            division TEXT NOT NULL,
            role_title TEXT NOT NULL,
            job_brief TEXT NOT NULL,
            target_scope TEXT NOT NULL,
            browser_profile TEXT NOT NULL,
            engine_mode TEXT DEFAULT 'browser-use + HTTP',
            status TEXT DEFAULT 'READY',
            tasks_completed INTEGER DEFAULT 0,
            findings_count INTEGER DEFAULT 0,
            last_action TEXT DEFAULT '',
            last_evidence TEXT DEFAULT '',
            duration_ms INTEGER DEFAULT 0,
            last_run_at TEXT DEFAULT ''
        )
        """,
        f"""
        CREATE TABLE IF NOT EXISTS training_optimization_runs (
            id {pk},
            engine_stack TEXT NOT NULL,
            github_sources_json TEXT DEFAULT '[]',
            iterations_executed INTEGER DEFAULT 1,
            baseline_score REAL DEFAULT 0.0,
            optimized_score REAL DEFAULT 0.0,
            agents_optimized INTEGER DEFAULT 50,
            new_github_pr_added INTEGER DEFAULT 0,
            division_metrics_json TEXT DEFAULT '{{}}',
            trace_log_json TEXT DEFAULT '[]',
            created_at TEXT NOT NULL
        )
        """,
    ]
    try:
        for stmt in statements:
            db.execute(stmt)
        db.commit()
    finally:
        db.close()


def log_agent_run(agent_name: str, summary: str, items_processed: int = 0, trigger_type: str = "manual", status: str = "completed", duration_ms: int = 0) -> None:
    db = get_db()
    try:
        db.insert(
            """
            INSERT INTO agent_runs (agent_name, trigger_type, summary, items_processed, status, duration_ms, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (agent_name, trigger_type, summary, items_processed, status, duration_ms, utc_now_str()),
        )
        db.commit()
    finally:
        db.close()


def get_setting(key: str, default: str = "") -> str:
    db = get_db()
    try:
        row = db.query_one("SELECT setting_value FROM brand_settings WHERE setting_key = ?", (key,))
        return str(row["setting_value"]) if row else default
    finally:
        db.close()


def set_setting(key: str, value: str) -> None:
    db = get_db()
    now = utc_now_str()
    try:
        existing = db.query_one("SELECT setting_key FROM brand_settings WHERE setting_key = ?", (key,))
        if existing:
            db.execute("UPDATE brand_settings SET setting_value = ?, updated_at = ? WHERE setting_key = ?", (value, now, key))
        else:
            db.execute("INSERT INTO brand_settings (setting_key, setting_value, updated_at) VALUES (?, ?, ?)", (key, value, now))
        db.commit()
    finally:
        db.close()
