-- ============================================
-- Table: jobs
-- Description: Tracks every generation job with
--   its metadata, status, and cost totals.
-- ============================================

-- Step 1: Create the ENUM type for job status
CREATE TYPE job_status AS ENUM ('pending', 'processing', 'done', 'failed');

-- Step 2: Create the jobs table
CREATE TABLE IF NOT EXISTS jobs (
    job_id              UUID            PRIMARY KEY DEFAULT gen_random_uuid(),
    tags                TEXT[],
    description         TEXT,
    user_prompt         TEXT,
    image_description   TEXT,
    section_image_provided BOOLEAN      DEFAULT FALSE,
    status              job_status      DEFAULT 'pending',
    total_cost_usd      NUMERIC(12, 6)  DEFAULT 0,
    total_tokens        INTEGER         DEFAULT 0,
    system_prompt_version VARCHAR,
    created_at          TIMESTAMP       DEFAULT now(),
    updated_at          TIMESTAMP
);

-- Step 3: Create index on status for faster filtering
CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs (status);

-- Step 4: Create index on created_at for sorting
CREATE INDEX IF NOT EXISTS idx_jobs_created_at ON jobs (created_at DESC);
