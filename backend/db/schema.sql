PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS members (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  member_id TEXT UNIQUE NOT NULL,
  first_name TEXT NOT NULL, last_name TEXT NOT NULL,
  birth_date TEXT NOT NULL, gender TEXT,
  address_line TEXT, city TEXT, state TEXT, postal_code TEXT, phone TEXT
);
CREATE TABLE IF NOT EXISTS providers (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  provider_id TEXT UNIQUE NOT NULL,
  first_name TEXT, last_name TEXT, org_name TEXT,
  specialty TEXT, npi TEXT, phone TEXT,
  address_line TEXT, city TEXT, state TEXT, postal_code TEXT
);
CREATE TABLE IF NOT EXISTS benefits (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  benefit_id TEXT UNIQUE NOT NULL,
  member_id TEXT NOT NULL,
  plan_name TEXT NOT NULL, coverage_start TEXT, coverage_end TEXT,
  deductible_amount REAL, oop_max REAL, copay_primary REAL, copay_specialist REAL,
  FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS benefit_categories ( code TEXT PRIMARY KEY, name TEXT NOT NULL );
CREATE TABLE IF NOT EXISTS benefit_items (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  benefit_id TEXT NOT NULL,
  category_code TEXT NOT NULL,
  copay REAL, coinsurance REAL, limit_text TEXT,
  FOREIGN KEY (benefit_id) REFERENCES benefits(benefit_id) ON DELETE CASCADE,
  FOREIGN KEY (category_code) REFERENCES benefit_categories(code) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS icd_codes ( code TEXT PRIMARY KEY, description TEXT );
CREATE TABLE IF NOT EXISTS cpt_codes ( code TEXT PRIMARY KEY, description TEXT );
CREATE TABLE IF NOT EXISTS claims (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  claim_id TEXT UNIQUE NOT NULL,
  member_id TEXT NOT NULL, provider_id TEXT NOT NULL,
  service_date TEXT NOT NULL,
  diagnosis_code TEXT, procedure_code TEXT,
  billed_amount REAL, allowed_amount REAL, member_responsibility REAL,
  status TEXT,
  FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE,
  FOREIGN KEY (provider_id) REFERENCES providers(provider_id) ON DELETE CASCADE,
  FOREIGN KEY (diagnosis_code) REFERENCES icd_codes(code),
  FOREIGN KEY (procedure_code) REFERENCES cpt_codes(code)
);
CREATE TABLE IF NOT EXISTS clinical_notes (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  note_id TEXT UNIQUE NOT NULL,
  member_id TEXT NOT NULL, provider_id TEXT NOT NULL,
  note_type TEXT NOT NULL, note_date TEXT NOT NULL,
  note_title TEXT, note_text TEXT NOT NULL,
  FOREIGN KEY (member_id) REFERENCES members(member_id) ON DELETE CASCADE,
  FOREIGN KEY (provider_id) REFERENCES providers(provider_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS chat_sessions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT UNIQUE NOT NULL, title TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS chat_messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT NOT NULL, role TEXT NOT NULL, content TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS session_memory (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  session_id TEXT NOT NULL, key TEXT NOT NULL, value TEXT NOT NULL,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  UNIQUE(session_id, key),
  FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS tool_cache (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  tool_name TEXT NOT NULL, args_json TEXT NOT NULL, result_json TEXT NOT NULL, created_at INTEGER NOT NULL,
  UNIQUE(tool_name, args_json)
);
CREATE INDEX IF NOT EXISTS idx_claims_member ON claims(member_id);
CREATE INDEX IF NOT EXISTS idx_claims_provider ON claims(provider_id);
