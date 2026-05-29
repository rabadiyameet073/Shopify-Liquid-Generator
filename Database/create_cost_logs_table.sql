-- ============================================
-- Table: cost_logs
-- Description: Tracks per-step cost for every
--   AI API call in the pipeline.
-- Foreign Key: job_id → jobs.job_id (CASCADE)
-- ============================================

-- Step 1: Create the ENUM type for step names
CREATE TYPE step_type AS ENUM ('image_desc', 'vector_fetch', 'code_gen', 'diff_embed');

-- Step 2: Create the cost_logs table
CREATE TABLE IF NOT EXISTS cost_logs (
    log_id          UUID            PRIMARY KEY DEFAULT gen_random_uuid(),
    job_id          UUID            REFERENCES jobs(job_id) ON DELETE CASCADE,
    step            step_type,
    model           VARCHAR,
    input_tokens    INTEGER,
    output_tokens   INTEGER         DEFAULT 0,
    cost_usd        NUMERIC(12, 6),
    recorded_at     TIMESTAMP       DEFAULT now()
);

-- Step 3: Create index on job_id for faster lookups per job
CREATE INDEX IF NOT EXISTS idx_cost_logs_job_id ON cost_logs (job_id);

-- Step 4: Create index on step for filtering by pipeline step
CREATE INDEX IF NOT EXISTS idx_cost_logs_step ON cost_logs (step);
