-- =============================================================================
-- MIGRATION: Add activity column to room table in Supabase PostgreSQL
-- Safe and idempotent migration script
-- =============================================================================

DO $$ 
BEGIN
    IF NOT EXISTS (
        SELECT 1 
        FROM information_schema.columns 
        WHERE table_schema = 'public' 
          AND table_name = 'room' 
          AND column_name = 'activity'
    ) THEN
        ALTER TABLE room ADD COLUMN activity VARCHAR(150) DEFAULT '';
        RAISE NOTICE 'Column activity added to table room successfully.';
    ELSE
        RAISE NOTICE 'Column activity already exists on table room.';
    END IF;
END $$;

-- Update existing rooms where activity is empty to have a sensible default based on room_name
UPDATE room 
SET activity = CASE 
    WHEN room_name IS NOT NULL AND room_name != '' THEN room_name 
    ELSE 'مسابقة الكلمة الذهبية' 
END 
WHERE activity IS NULL OR activity = '';

-- Create an index for quick lookup by activity
CREATE INDEX IF NOT EXISTS idx_room_activity ON room(activity);
