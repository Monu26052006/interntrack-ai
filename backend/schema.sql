-- PostgreSQL / Supabase Schema for InternTrack AI Live Portal Sync

CREATE TABLE IF NOT EXISTS organizations (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  category TEXT NOT NULL,
  location TEXT,
  website TEXT,
  internship_page TEXT NOT NULL,
  last_checked TIMESTAMPTZ DEFAULT NOW(),
  status TEXT DEFAULT 'Active'
);

CREATE TABLE IF NOT EXISTS opportunities (
  id TEXT PRIMARY KEY,
  org_id TEXT REFERENCES organizations(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  domain TEXT NOT NULL,
  mode TEXT,
  stipend_display TEXT,
  open_date DATE,
  deadline DATE,
  official_url TEXT NOT NULL,
  status TEXT DEFAULT 'Open',
  content_hash TEXT,
  last_verified TIMESTAMPTZ DEFAULT NOW(),
  is_sample BOOLEAN DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS monitoring_logs (
  id SERIAL PRIMARY KEY,
  source_name TEXT NOT NULL,
  checked_at TIMESTAMPTZ DEFAULT NOW(),
  result TEXT NOT NULL,
  change_detected BOOLEAN DEFAULT FALSE
);
