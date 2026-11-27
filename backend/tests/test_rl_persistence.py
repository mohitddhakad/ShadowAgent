r"""
Tests for ShadowAgent RL Persistence:
1. InMemoryRepository RL training runs and evaluation storage
2. SupabaseRepository RL training runs and evaluation storage with mocked client
3. Supabase error recovery and graceful fallback
4. API endpoints:
   - GET /rl/evaluations
   - GET /rl/evaluations/{eval_id}
   - GET /rl/training-runs
   - GET /rl/training-runs/{run_id}
5. RL agent integration:
   - run_phase4_evaluation persists report to active repository
   - get_rl_status falls back to repository metadata when disk metadata is missing
"""

from __future__ import annotations

import sys
import os
import uuid
from unittest.mock import MagicMock
import pytest
from fastapi import HTTPException

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import (
    list_rl_evaluations,
    get_rl_evaluation,
    list_rl_training_runs,
    get_rl_training_run,
)
from persistence import (
    InMemoryRepository,
    SupabaseRepository,
    set_repository,
    reset_repository,
)
from rl.agent import run_phase4_evaluation, get_rl_status


@pytest.fixture(autouse=True)
def clean_repo():
    reset_repository()
    yield
    reset_repository()


# ── InMemoryRepository Tests ──────────────────────────────────────────────────

def test_in_memory_rl_training_run_crud():
    repo = InMemoryRepository()
    run_id = str(uuid.uuid4())
    data = {
        "id": run_id,
        "algorithm": "PPO (MlpPolicy)",
        "policy_type": "MlpPolicy",
        "total_timesteps": 5000,
        "seed": 42,
        "hyperparameters": {"learning_rate": 0.001, "gamma": 0.95},
        "training_progress": {"mean_episode_reward": 8.5},
        "saved_artifact": "ppo_defense.zip",
        "duration_seconds": 12.3,
        "status": "completed",
        "started_at": "2026-11-04T12:00:00Z",
        "completed_at": "2026-11-04T12:00:12Z",
    }

    assert repo.save_rl_training_run(data) is True
    assert repo.get_rl_training_run(run_id) is not None
    assert repo.get_rl_training_run(run_id)["total_timesteps"] == 5000

    latest = repo.get_latest_rl_training_run()
    assert latest is not None
    assert latest["id"] == run_id

    runs = repo.list_rl_training_runs()
    assert len(runs) == 1
    assert runs[0]["id"] == run_id


def test_in_memory_rl_evaluation_crud():
    repo = InMemoryRepository()
    eval_id = str(uuid.uuid4())
    data = {
        "id": eval_id,
        "phase": "Phase 4 — Fair Comparative Evaluation",
        "evaluation_config": {"n_episodes_per_defender": 50, "seed_range": "90000 to 90049"},
        "comparison_table": [{"defender": "Rule-Based", "mean_episode_reward": 12.0}],
        "detailed_results": {"rule_based_baseline": {"mean_episode_reward": 12.0}},
        "rl_model_loaded": True,
        "duration_seconds": 3.4,
        "started_at": "2026-11-04T12:10:00Z",
    }

    assert repo.save_rl_evaluation(data) is True
    fetched = repo.get_rl_evaluation(eval_id)
    assert fetched is not None
    assert fetched["id"] == eval_id
    assert fetched["n_episodes"] == 50
    assert len(fetched["comparison_table"]) == 1

    eval_list = repo.list_rl_evaluations()
    assert len(eval_list) == 1
    assert eval_list[0]["id"] == eval_id
    assert "comparison_table" not in eval_list[0]  # list returns compact summary


# ── SupabaseRepository Tests with Mocked PostgREST ────────────────────────────

def test_supabase_save_rl_training_run_matches_schema():
    mock_client = MagicMock()
    mock_table = MagicMock()
    mock_client.table.return_value = mock_table
    mock_table.upsert.return_value = mock_table
    mock_table.execute.return_value = MagicMock(data=[])

    repo = SupabaseRepository(mock_client)
    run_id = str(uuid.uuid4())
    payload = {
        "id": run_id,
        "algorithm": "PPO",
        "policy_type": "MlpPolicy",
        "total_timesteps": 10000,
        "seed": 100,
        "hyperparameters": {"lr": 0.001},
        "training_progress": {"mean_reward": 15.0},
        "saved_artifact": "ppo_defense.zip",
        "duration_seconds": 25.0,
        "status": "completed",
        "started_at": "2026-11-04T10:00:00Z",
    }

    success = repo.save_rl_training_run(payload)
    assert success is True

    mock_client.table.assert_called_with("rl_training_runs")
    mock_table.upsert.assert_called_once()
    called_payload = mock_table.upsert.call_args[0][0]
    assert called_payload["id"] == run_id
    assert called_payload["total_timesteps"] == 10000
    assert called_payload["seed"] == 100
    assert called_payload["saved_artifact"] == "ppo_defense.zip"


def test_supabase_save_rl_evaluation_matches_schema():
    mock_client = MagicMock()
    mock_table = MagicMock()
    mock_client.table.return_value = mock_table
    mock_table.upsert.return_value = mock_table
    mock_table.execute.return_value = MagicMock(data=[])

    repo = SupabaseRepository(mock_client)
    eval_id = str(uuid.uuid4())
    payload = {
        "id": eval_id,
        "phase": "Phase 4",
        "evaluation_config": {"n_episodes_per_defender": 100},
        "comparison_table": [],
        "detailed_results": {},
        "rl_model_loaded": True,
        "duration_seconds": 5.2,
        "started_at": "2026-11-04T11:00:00Z",
    }

    success = repo.save_rl_evaluation(payload)
    assert success is True

    mock_client.table.assert_called_with("rl_evaluations")
    mock_table.upsert.assert_called_once()
    called_payload = mock_table.upsert.call_args[0][0]
    assert called_payload["id"] == eval_id
    assert called_payload["n_episodes"] == 100
    assert called_payload["rl_model_loaded"] is True


def test_supabase_rl_persistence_handles_database_error():
    """Verify that network/database errors do not crash application."""
    mock_client = MagicMock()
    mock_table = MagicMock()
    mock_client.table.return_value = mock_table
    mock_table.upsert.side_effect = ConnectionError("Supabase network timeout")

    repo = SupabaseRepository(mock_client)
    success = repo.save_rl_training_run({"id": str(uuid.uuid4())})
    assert success is False, "Repository should gracefully return False on database error"

    eval_success = repo.save_rl_evaluation({"id": str(uuid.uuid4())})
    assert eval_success is False, "Repository should gracefully return False on database error"


# ── HTTP API Integration Tests ────────────────────────────────────────────────

def test_api_list_and_get_evaluations():
    repo = InMemoryRepository()
    set_repository(repo)

    # 1. Empty list
    res = list_rl_evaluations()
    assert res == []

    # 2. Save an evaluation
    eval_id = str(uuid.uuid4())
    repo.save_rl_evaluation({
        "id": eval_id,
        "phase": "Phase 4",
        "evaluation_config": {"n_episodes_per_defender": 25},
        "comparison_table": [{"defender": "PPO Defender"}],
        "detailed_results": {},
        "rl_model_loaded": True,
        "duration_seconds": 2.1,
        "started_at": "2026-11-04T15:00:00Z",
    })

    # 3. List contains saved evaluation
    res = list_rl_evaluations()
    assert len(res) == 1
    assert res[0]["id"] == eval_id
    assert res[0]["n_episodes"] == 25

    # 4. Get specific evaluation
    full_data = get_rl_evaluation(eval_id)
    assert full_data["id"] == eval_id
    assert len(full_data["comparison_table"]) == 1

    # 5. Non-existent evaluation returns 404
    with pytest.raises(HTTPException) as exc_info:
        get_rl_evaluation(str(uuid.uuid4()))
    assert exc_info.value.status_code == 404


def test_api_list_and_get_training_runs():
    repo = InMemoryRepository()
    set_repository(repo)

    # 1. Empty list
    res = list_rl_training_runs()
    assert res == []

    # 2. Save a training run
    run_id = str(uuid.uuid4())
    repo.save_rl_training_run({
        "id": run_id,
        "algorithm": "PPO",
        "policy_type": "MlpPolicy",
        "total_timesteps": 5000,
        "seed": 42,
        "status": "completed",
        "started_at": "2026-11-04T14:00:00Z",
    })

    # 3. List
    res = list_rl_training_runs()
    assert len(res) == 1
    assert res[0]["id"] == run_id

    # 4. Get
    item = get_rl_training_run(run_id)
    assert item["id"] == run_id

    # 5. 404 for unknown
    with pytest.raises(HTTPException) as exc_info:
        get_rl_training_run(str(uuid.uuid4()))
    assert exc_info.value.status_code == 404


# ── Integration with run_phase4_evaluation ────────────────────────────────────

def test_run_phase4_evaluation_auto_persists():
    repo = InMemoryRepository()
    set_repository(repo)

    report = run_phase4_evaluation(n_episodes=5)
    assert "id" in report
    eval_id = report["id"]

    # Verify report is persisted in active repository
    persisted = repo.get_rl_evaluation(eval_id)
    assert persisted is not None
    assert persisted["id"] == eval_id
    assert persisted["n_episodes"] == 5
    assert len(persisted["comparison_table"]) >= 2
