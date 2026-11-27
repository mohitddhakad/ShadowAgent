-- =============================================================================
-- ShadowAgent: RL Training Metadata and Evaluation History Schema Migration
-- Migration: 20261104000000_rl_metadata_and_evaluations.sql
-- =============================================================================
-- Description:
--   Adds two tables for persisting reinforcement learning lifecycle data:
--     1. public.rl_training_runs - Hyperparameters, progress, and artifact metadata
--     2. public.rl_evaluations   - Empirical evaluation benchmarks and comparison reports
--
-- Notes:
--   - Does NOT modify, truncate, or drop any existing simulation history tables
--     (simulation_runs, network_nodes, simulation_events).
--   - Safe to apply to existing databases (uses IF NOT EXISTS).
-- =============================================================================

-- 1. RL Training Runs Table
CREATE TABLE IF NOT EXISTS public.rl_training_runs (
    id                UUID PRIMARY KEY,
    algorithm         TEXT NOT NULL DEFAULT 'PPO (Proximal Policy Optimization)',
    policy_type       TEXT NOT NULL DEFAULT 'MlpPolicy',
    total_timesteps   INTEGER NOT NULL,
    seed              INTEGER NOT NULL,
    hyperparameters   JSONB NOT NULL DEFAULT '{}'::jsonb,
    training_progress JSONB NOT NULL DEFAULT '{}'::jsonb,
    saved_artifact    TEXT NOT NULL DEFAULT 'ppo_defense.zip',
    duration_seconds  DOUBLE PRECISION,
    status            TEXT NOT NULL DEFAULT 'completed',
    error_message     TEXT,
    metadata          JSONB NOT NULL DEFAULT '{}'::jsonb,
    started_at        TIMESTAMPTZ NOT NULL,
    completed_at      TIMESTAMPTZ,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Index for ordering training runs chronologically
CREATE INDEX IF NOT EXISTS idx_rl_training_runs_started_at 
    ON public.rl_training_runs (started_at DESC);

-- 2. RL Evaluations Table
CREATE TABLE IF NOT EXISTS public.rl_evaluations (
    id                UUID PRIMARY KEY,
    training_run_id   UUID REFERENCES public.rl_training_runs(id) ON DELETE SET NULL,
    phase             TEXT NOT NULL DEFAULT 'Phase 4 — Fair Comparative Evaluation',
    n_episodes        INTEGER NOT NULL DEFAULT 100,
    evaluation_config JSONB NOT NULL DEFAULT '{}'::jsonb,
    comparison_table  JSONB NOT NULL DEFAULT '[]'::jsonb,
    detailed_results  JSONB NOT NULL DEFAULT '{}'::jsonb,
    rl_model_loaded   BOOLEAN NOT NULL DEFAULT true,
    rl_error          TEXT,
    duration_seconds  DOUBLE PRECISION,
    started_at        TIMESTAMPTZ NOT NULL,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes for querying evaluations
CREATE INDEX IF NOT EXISTS idx_rl_evaluations_started_at 
    ON public.rl_evaluations (started_at DESC);

CREATE INDEX IF NOT EXISTS idx_rl_evaluations_training_run_id 
    ON public.rl_evaluations (training_run_id);

-- =============================================================================
-- Row Level Security (RLS)
-- Enables security boundaries matching existing simulation tables.
-- The Supabase Service Role key bypasses RLS for server-side operations.
-- =============================================================================
ALTER TABLE public.rl_training_runs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.rl_evaluations ENABLE ROW LEVEL SECURITY;

-- Allow read access for authenticated or anonymous clients if needed in the future:
-- CREATE POLICY "Allow read access to rl_training_runs" ON public.rl_training_runs FOR SELECT USING (true);
-- CREATE POLICY "Allow read access to rl_evaluations" ON public.rl_evaluations FOR SELECT USING (true);
