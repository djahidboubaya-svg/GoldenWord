-- =============================================================================
-- GOLDENWORD (GAME-TV-SHOW) - SUPABASE POSTGRESQL PRODUCTION SCHEMA
-- =============================================================================
-- This migration script creates all necessary tables, constraints, indexes, 
-- and RLS policies for GoldenWord on Supabase PostgreSQL.
-- Safe to execute repeatedly (IDEMPOTENT).
-- =============================================================================

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- -----------------------------------------------------------------------------
-- 1. TABLE: institution (المؤسسات التربوية والثقافية)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS institution (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    type VARCHAR(50) NOT NULL DEFAULT 'educational',
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(120) DEFAULT '',
    role VARCHAR(50) NOT NULL DEFAULT 'teacher',
    validity_days INTEGER DEFAULT 10,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

ALTER TABLE institution ADD COLUMN IF NOT EXISTS validity_days INTEGER DEFAULT 10;

CREATE INDEX IF NOT EXISTS idx_institution_username ON institution(username);
CREATE INDEX IF NOT EXISTS idx_institution_type ON institution(type);

-- -----------------------------------------------------------------------------
-- 2. TABLE: quote (بنك المقولات والحكم التربوية)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS quote (
    id SERIAL PRIMARY KEY,
    text VARCHAR(500) NOT NULL,
    language VARCHAR(10) NOT NULL DEFAULT 'ar',
    category VARCHAR(50) NOT NULL DEFAULT 'عام',
    author VARCHAR(100) NOT NULL DEFAULT 'حكمة',
    age_group VARCHAR(20) DEFAULT 'kids',
    educational_level VARCHAR(100) DEFAULT 'التعليم المتوسط والابتدائي',
    is_active BOOLEAN DEFAULT TRUE,
    likes_count INTEGER DEFAULT 0,
    views_count INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_quote_language ON quote(language);
CREATE INDEX IF NOT EXISTS idx_quote_category ON quote(category);
CREATE INDEX IF NOT EXISTS idx_quote_active ON quote(is_active);

-- -----------------------------------------------------------------------------
-- 3. TABLE: room (غرف المسابقة وحالات التلفزة)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS room (
    id SERIAL PRIMARY KEY,
    room_code VARCHAR(10) UNIQUE NOT NULL,
    room_name VARCHAR(100) DEFAULT '',
    activity VARCHAR(150) DEFAULT '',
    quote VARCHAR(500) NOT NULL DEFAULT '',
    target_word VARCHAR(100) NOT NULL DEFAULT '',
    scrambled_letters VARCHAR(200) NOT NULL DEFAULT '',
    letter_order JSONB NOT NULL DEFAULT '{}'::jsonb,
    language VARCHAR(10) NOT NULL DEFAULT 'ar',
    institution VARCHAR(150) DEFAULT '',
    host_name VARCHAR(100) DEFAULT '',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

ALTER TABLE room ADD COLUMN IF NOT EXISTS activity VARCHAR(150) DEFAULT '';
ALTER TABLE room ADD COLUMN IF NOT EXISTS host_name VARCHAR(100) DEFAULT '';

CREATE INDEX IF NOT EXISTS idx_room_code ON room(room_code);
CREATE INDEX IF NOT EXISTS idx_room_institution ON room(institution);
CREATE INDEX IF NOT EXISTS idx_room_activity ON room(activity);
CREATE INDEX IF NOT EXISTS idx_room_host_name ON room(host_name);

-- -----------------------------------------------------------------------------
-- 4. TABLE: game (جلسات ومجموعات المسابقة التاريخية)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS game (
    id SERIAL PRIMARY KEY,
    language VARCHAR(10) NOT NULL DEFAULT 'ar',
    quote VARCHAR(500) NOT NULL DEFAULT '',
    target_word VARCHAR(100) NOT NULL,
    scrambled_letters VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------------------------------
-- 5. TABLE: player (المتسابقون المسجلون)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS player (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) DEFAULT '',
    game_id INTEGER REFERENCES game(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_player_game ON player(game_id);
CREATE INDEX IF NOT EXISTS idx_player_name ON player(name);

-- -----------------------------------------------------------------------------
-- 6. TABLE: answer (إجابات الفرق، الحسابات والنتائج)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS answer (
    id SERIAL PRIMARY KEY,
    player_id INTEGER REFERENCES player(id) ON DELETE CASCADE,
    game_id INTEGER REFERENCES game(id) ON DELETE CASCADE,
    room_code VARCHAR(10),
    submitted_word VARCHAR(100) NOT NULL,
    suggested_price INTEGER NOT NULL DEFAULT 0,
    calculated_price INTEGER NOT NULL DEFAULT 0,
    final_score INTEGER DEFAULT 0,
    is_valid BOOLEAN DEFAULT FALSE,
    uses_valid_letters BOOLEAN DEFAULT FALSE,
    language VARCHAR(10) DEFAULT 'ar',
    scrambled_letters VARCHAR(100) NOT NULL DEFAULT '',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    player_rank INTEGER,
    is_winner BOOLEAN DEFAULT FALSE,
    is_word_accepted BOOLEAN,
    is_price_correct BOOLEAN
);

CREATE INDEX IF NOT EXISTS idx_answer_room ON answer(room_code);
CREATE INDEX IF NOT EXISTS idx_answer_player ON answer(player_id);
CREATE INDEX IF NOT EXISTS idx_answer_winner ON answer(is_winner);

-- -----------------------------------------------------------------------------
-- 7. TABLE: system_settings (الإعدادات العامة وتتبع الاشتراك التجريبي 7 أيام)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS system_settings (
    key VARCHAR(100) PRIMARY KEY,
    value JSONB NOT NULL,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- -----------------------------------------------------------------------------
-- 8. TABLE: renewal_request (استمارات طلب تجديد تسجيل المؤسسة)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS renewal_request (
    id SERIAL PRIMARY KEY,
    institution_id INTEGER REFERENCES institution(id) ON DELETE SET NULL,
    institution_name VARCHAR(150) NOT NULL,
    host_name VARCHAR(100) DEFAULT '',
    email VARCHAR(120) DEFAULT '',
    requested_days INTEGER DEFAULT 10,
    message TEXT,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_renewal_status ON renewal_request(status);
CREATE INDEX IF NOT EXISTS idx_renewal_institution ON renewal_request(institution_name);

-- -----------------------------------------------------------------------------
-- 9. ROW LEVEL SECURITY (RLS) POLICIES
-- -----------------------------------------------------------------------------
-- Enable RLS on all tables
ALTER TABLE institution ENABLE ROW LEVEL SECURITY;
ALTER TABLE quote ENABLE ROW LEVEL SECURITY;
ALTER TABLE room ENABLE ROW LEVEL SECURITY;
ALTER TABLE game ENABLE ROW LEVEL SECURITY;
ALTER TABLE player ENABLE ROW LEVEL SECURITY;
ALTER TABLE answer ENABLE ROW LEVEL SECURITY;
ALTER TABLE system_settings ENABLE ROW LEVEL SECURITY;
ALTER TABLE renewal_request ENABLE ROW LEVEL SECURITY;

-- Allow full access to backend service role
DROP POLICY IF EXISTS "Backend service role full access on renewal_request" ON renewal_request;
CREATE POLICY "Backend service role full access on renewal_request" ON renewal_request
    FOR ALL TO service_role USING (true) WITH CHECK (true);

-- Allow full access to backend service role
DROP POLICY IF EXISTS "Backend service role full access on institution" ON institution;
CREATE POLICY "Backend service role full access on institution" ON institution
    FOR ALL TO service_role USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS "Backend service role full access on quote" ON quote;
CREATE POLICY "Backend service role full access on quote" ON quote
    FOR ALL TO service_role USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS "Backend service role full access on room" ON room;
CREATE POLICY "Backend service role full access on room" ON room
    FOR ALL TO service_role USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS "Backend service role full access on game" ON game;
CREATE POLICY "Backend service role full access on game" ON game
    FOR ALL TO service_role USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS "Backend service role full access on player" ON player;
CREATE POLICY "Backend service role full access on player" ON player
    FOR ALL TO service_role USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS "Backend service role full access on answer" ON answer;
CREATE POLICY "Backend service role full access on answer" ON answer
    FOR ALL TO service_role USING (true) WITH CHECK (true);

DROP POLICY IF EXISTS "Backend service role full access on system_settings" ON system_settings;
CREATE POLICY "Backend service role full access on system_settings" ON system_settings
    FOR ALL TO service_role USING (true) WITH CHECK (true);

-- Allow public read access to quotes, active rooms, and trial settings
DROP POLICY IF EXISTS "Public read access on active quotes" ON quote;
CREATE POLICY "Public read access on active quotes" ON quote
    FOR SELECT TO anon, authenticated USING (is_active = true);

DROP POLICY IF EXISTS "Public read access on rooms" ON room;
CREATE POLICY "Public read access on rooms" ON room
    FOR SELECT TO anon, authenticated USING (true);

DROP POLICY IF EXISTS "Public read access on public settings" ON system_settings;
CREATE POLICY "Public read access on public settings" ON system_settings
    FOR SELECT TO anon, authenticated USING (true);
