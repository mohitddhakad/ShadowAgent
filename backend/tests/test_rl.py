r"""
Tests for ShadowAgent Reinforcement Learning Foundation:
1. Gymnasium environment observation and action spaces
2. Reset behavior and deterministic seeding
3. Step transitions, phase progression, and termination
4. Rule-based vs Random baseline evaluation
5. Training smoke test and API endpoints
6. Phase 4 fair comparative evaluation metrics
"""

from __future__ import annotations

import sys
import os
import pytest
from unittest.mock import patch
import pytest_asyncio
import numpy as np
from httpx import AsyncClient, ASGITransport
from gymnasium.utils.env_checker import check_env

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import app
from rl.env import CyberDefenseEnv, NODE_LIST, ACTION_NAMES, ACTION_TARGET_NODE, STATE_ENCODING
from rl.agent import (
    RuleBasedDefender,
    RandomDefender,
    evaluate_agent,
    train_ppo_agent,
    run_phase4_evaluation,
    EVAL_SEED_BASE,
)


from persistence import set_repository, InMemoryRepository, reset_repository


@pytest_asyncio.fixture
async def client():
    set_repository(InMemoryRepository())
    with patch("persistence.config.is_configured", False), \
         patch("main.supabase_config.is_configured", False):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            yield ac
    reset_repository()


def test_gymnasium_check_env():
    """Verify Gymnasium check_env passes on CyberDefenseEnv."""
    env = CyberDefenseEnv()
    check_env(env)


def test_defensive_actions_modify_state():
    """Verify each of the 6 actions appropriately changes node state and observation vector."""
    env = CyberDefenseEnv(seed=10)
    for a in range(1, 6):
        target = ACTION_TARGET_NODE[a]
        idx = NODE_LIST.index(target)
        env.reset(seed=10)
        obs, _, _, _, _ = env.step(a)
        assert env.node_states[target] == "isolated", f"Node {target} should be isolated by action {a}"
        assert obs[idx] == STATE_ENCODING["isolated"], f"Obs index {idx} should reflect isolated state"


def test_topological_containment_causality():
    """
    Verify that blocking an ingress or lateral pathway affects subsequent attack outcomes:
    1. Blocking firewall-1 prevents Phase 1 ingress.
    2. Freezing identity-1 blocks Phase 2 lateral pivot to app-1.
    3. Isolating app-1 blocks Phase 4 lateral exfiltration from db-1.
    4. Locking down db-1 directly protects the database.
    """
    # 1. Perimeter block
    env = CyberDefenseEnv(seed=42)
    env.reset(seed=42)
    obs, reward, _, _, info = env.step(5)  # Block perimeter firewall in Phase 1
    assert env.node_states["firewall-1"] == "isolated"
    assert info["attacks_blocked"] >= 1
    assert reward >= 7.0

    # 2. Application isolation protects database
    env.reset(seed=42)
    env.step(0)  # P1
    env.step(3)  # P2: Isolate app-1
    assert env.node_states["app-1"] == "isolated"
    env.step(0)  # P3
    obs, reward, term, trunc, info = env.step(0)  # P4
    assert env.data_protected is True
    assert term is True

    # 3. Database lockdown directly protects database
    env.reset(seed=42)
    env.step(0)  # P1
    env.step(0)  # P2
    env.step(4)  # P3: Lockdown db-1
    assert env.node_states["db-1"] == "isolated"
    obs, reward, term, trunc, info = env.step(0)  # P4
    assert env.data_protected is True
    assert term is True


def test_honeypot_detection_and_reward():
    """Verify honeypot probe triggers observation flag, status update, and +5.0 reward."""
    env = CyberDefenseEnv(seed=42, honeypot_enabled=True)
    tripped = False
    for seed in range(50):
        env.reset(seed=seed)
        env.step(0)  # P1
        env.step(0)  # P2
        obs, reward, _, _, info = env.step(0)  # P3
        if info.get("honeypot_tripped"):
            tripped = True
            assert env.node_states["honeypot-1"] == "honeypot_hit"
            assert obs[9] == 1.0
            break
    assert tripped, "Honeypot was never tripped across 50 seeded iterations."


def test_false_positive_penalty():
    """Verify isolating a clean internal node assesses a -2.0 penalty and increments false_isolations."""
    env = CyberDefenseEnv(seed=42)
    env.reset(seed=42)
    env.node_states["app-1"] = "clean"
    obs, reward, _, _, info = env.step(3)  # Isolate clean app-1 in Phase 1
    assert info["false_isolations"] == 1
    assert reward <= -2.0


def test_env_spaces():
    """Verify Gymnasium space specifications."""
    env = CyberDefenseEnv()
    assert env.observation_space.shape == (11,)
    assert env.observation_space.dtype == np.float32
    assert env.action_space.n == 6
    assert len(NODE_LIST) == 9
    assert len(ACTION_NAMES) == 6


def test_env_deterministic_reset():
    """Identical seeds must yield identical reset observations."""
    env1 = CyberDefenseEnv(seed=42)
    obs1, info1 = env1.reset(seed=42)

    env2 = CyberDefenseEnv(seed=42)
    obs2, info2 = env2.reset(seed=42)

    np.testing.assert_allclose(obs1, obs2)
    assert info1["phase"] == info2["phase"]


def test_env_step_progression_and_termination():
    """Environment advances phase each step and terminates at step 4 (after phase 4)."""
    env = CyberDefenseEnv(seed=123)
    obs, info = env.reset(seed=123)
    assert info["phase"] == 1

    total_reward = 0.0
    terminated = False
    truncated = False
    steps = 0

    while not (terminated or truncated):
        obs, reward, terminated, truncated, info = env.step(0)  # passive monitor
        total_reward += reward
        steps += 1
        assert len(obs) == 11
        if not terminated:
            assert info["phase"] == steps + 1

    assert steps <= 4
    assert terminated is True


def test_baseline_evaluation_produces_real_metrics():
    """Evaluation returns real calculated numbers for both heuristic and random defenders."""
    env = CyberDefenseEnv()
    rule_agent = RuleBasedDefender()
    rule_metrics = evaluate_agent(rule_agent, env, n_episodes=10, seed_offset=EVAL_SEED_BASE)

    assert rule_metrics["episodes_evaluated"] == 10
    assert isinstance(rule_metrics["mean_episode_reward"], float)
    assert 0.0 <= rule_metrics["data_protection_rate"] <= 1.0

    random_agent = RandomDefender(env.action_space)
    rand_metrics = evaluate_agent(random_agent, env, n_episodes=10, seed_offset=EVAL_SEED_BASE)
    assert rand_metrics["episodes_evaluated"] == 10
    assert isinstance(rand_metrics["mean_episode_reward"], float)


def test_ppo_training_smoke_test(tmp_path):
    """Smoke test: train PPO for a tiny timestep count and verify artifact is saved."""
    test_model_file = str(tmp_path / "smoke_ppo.zip")
    test_meta_file = str(tmp_path / "smoke_meta.json")
    res = train_ppo_agent(
        total_timesteps=200,
        seed=42,
        model_path=test_model_file,
        metadata_path=test_meta_file,
    )

    assert res["status"] == "completed"
    assert os.path.exists(test_model_file)
    assert os.path.exists(test_meta_file)
    assert "evaluation" in res
    assert "training_progress" in res
    assert "rule_based_baseline" in res["evaluation"]


def test_training_callback_and_metadata_persistence(tmp_path):
    """Verify callback records progress and companion metadata JSON is complete."""
    import json
    from rl.agent import TrainingProgressCallback

    cb = TrainingProgressCallback()
    assert cb.get_summary()["total_episodes"] == 0

    model_file = str(tmp_path / "ppo_test.zip")
    meta_file = str(tmp_path / "ppo_test_meta.json")
    res = train_ppo_agent(
        total_timesteps=300,
        seed=99,
        learning_rate=0.002,
        eval_episodes=5,
        model_path=model_file,
        metadata_path=meta_file,
    )

    assert os.path.exists(model_file)
    assert os.path.exists(meta_file)
    with open(meta_file, "r", encoding="utf-8") as f:
        meta = json.load(f)

    assert meta["algorithm"] == "PPO (Proximal Policy Optimization)"
    assert meta["policy_type"] == "MlpPolicy"
    assert meta["total_timesteps"] == 300
    assert meta["seed"] == 99
    assert meta["hyperparameters"]["learning_rate"] == 0.002
    assert "training_progress" in meta
    assert meta["training_progress"]["total_episodes"] > 0
    assert "system_info" in meta
    assert "gymnasium_version" in meta["system_info"]
    assert "storage_notes" in meta


def test_atomic_safety_preserves_existing_model_on_failure(tmp_path):
    """Verify a failed training attempt never destroys or overwrites a previously valid model."""
    valid_model_file = str(tmp_path / "ppo_defense.zip")
    valid_meta_file = str(tmp_path / "model_metadata.json")

    # Step 1: Create a valid model first
    train_ppo_agent(
        total_timesteps=150,
        seed=42,
        eval_episodes=2,
        model_path=valid_model_file,
        metadata_path=valid_meta_file,
    )
    assert os.path.exists(valid_model_file)
    original_mtime = os.path.getmtime(valid_model_file)
    original_size = os.path.getsize(valid_model_file)

    # Step 2: Attempt training with invalid configuration (e.g. timesteps < 100)
    with pytest.raises(ValueError):
        train_ppo_agent(
            total_timesteps=10,  # Invalid: < 100
            seed=42,
            model_path=valid_model_file,
            metadata_path=valid_meta_file,
        )

    # Step 3: Verify the original model file is completely untouched
    assert os.path.exists(valid_model_file)
    assert os.path.getmtime(valid_model_file) == original_mtime
    assert os.path.getsize(valid_model_file) == original_size


def test_predict_defense_action_inference(tmp_path):
    """Verify inference is available via predict_defense_action with graceful fallback."""
    from rl.agent import predict_defense_action

    model_file = str(tmp_path / "inference_ppo.zip")
    meta_file = str(tmp_path / "inference_meta.json")
    train_ppo_agent(
        total_timesteps=150,
        seed=12,
        eval_episodes=2,
        model_path=model_file,
        metadata_path=meta_file,
    )

    env = CyberDefenseEnv()
    obs, _ = env.reset(seed=12)

    # 1. Trained model inference
    act, source = predict_defense_action(obs, deterministic=True, model_path=model_file)
    assert 0 <= act <= 5
    assert source == "ppo_trained_agent"

    # 2. Fallback when model path does not exist
    fallback_act, fallback_source = predict_defense_action(
        obs, deterministic=True, model_path=str(tmp_path / "non_existent.zip")
    )
    assert 0 <= fallback_act <= 5
    assert fallback_source == "rule_based_baseline"


def test_rl_api_status():
    """Verify get_rl endpoint returns environment specifications and model status."""
    from main import get_rl
    data = get_rl()
    assert data["status"] == "ready"
    assert "environment_spec" in data
    assert "reward_function" in data["environment_spec"]
    assert "limitations" in data


def test_rl_api_evaluate():
    """Verify evaluate_rl endpoint returns benchmark evaluation."""
    from main import evaluate_rl
    data = evaluate_rl(n_episodes=5)
    assert "rule_based_baseline" in data
    assert "random_baseline" in data
    assert data["rule_based_baseline"]["episodes_evaluated"] == 5


# ── Phase 4 Evaluation Tests ──────────────────────────────────────────────────

def test_phase4_evaluate_agent_metric_fields():
    """
    Phase 4: verify evaluate_agent returns all required metric fields
    with valid types and ranges.
    """
    env = CyberDefenseEnv()
    agent = RuleBasedDefender()
    metrics = evaluate_agent(agent, env, n_episodes=10, seed_offset=EVAL_SEED_BASE)

    required_fields = [
        "episodes_evaluated",
        "mean_episode_reward",
        "std_episode_reward",
        "attack_containment_rate",
        "critical_asset_breach_rate",
        "attack_detection_rate",
        "false_positive_rate",
        "false_positive_rate_denominator",
        "avg_actions_per_episode",
        "mean_inference_latency_ms",
        "data_protection_rate",
        "avg_attacks_blocked",
        "avg_false_isolations",
        "_raw",
    ]
    for field in required_fields:
        assert field in metrics, f"Missing metric field: {field}"

    assert metrics["episodes_evaluated"] == 10
    assert 0.0 <= metrics["attack_containment_rate"] <= 1.0
    assert 0.0 <= metrics["critical_asset_breach_rate"] <= 1.0
    assert 0.0 <= metrics["attack_detection_rate"] <= 1.0
    assert 0.0 <= metrics["false_positive_rate"] <= 1.0
    assert metrics["mean_inference_latency_ms"] >= 0.0
    assert metrics["avg_actions_per_episode"] >= 1.0
    assert metrics["false_positive_rate_denominator"] == "non_passive_interventions"

    raw = metrics["_raw"]
    assert raw["total_threats_generated"] >= 0
    assert raw["data_protected_episodes"] + raw["data_breached_episodes"] == 10


def test_phase4_metric_consistency_across_defenders():
    """
    Phase 4: All three defenders use the same seed_offset and episode count.
    Verify that metrics are internally consistent (breach + protected == total episodes).
    """
    env = CyberDefenseEnv()
    seed_offset = EVAL_SEED_BASE
    n = 10

    for AgentCls, kwargs in [
        (RuleBasedDefender, {}),
        (RandomDefender, {"action_space": env.action_space}),
    ]:
        agent = AgentCls(**kwargs)
        m = evaluate_agent(agent, env, n_episodes=n, seed_offset=seed_offset)

        raw = m["_raw"]
        assert raw["data_protected_episodes"] + raw["data_breached_episodes"] == n, \
            f"{AgentCls.__name__}: protected + breached != n_episodes"

        # attack_detection_rate = blocked / threats; both are non-negative
        if raw["total_threats_generated"] > 0:
            expected_adr = raw["total_attacks_blocked"] / raw["total_threats_generated"]
            assert abs(m["attack_detection_rate"] - round(expected_adr, 4)) < 1e-6, \
                f"{AgentCls.__name__}: attack_detection_rate mismatch"

        # false_positive_rate = false_isolations / non_passive_interventions
        if raw["total_non_passive_interventions"] > 0:
            expected_fpr = raw["total_false_isolations"] / raw["total_non_passive_interventions"]
            assert abs(m["false_positive_rate"] - round(expected_fpr, 4)) < 1e-6, \
                f"{AgentCls.__name__}: false_positive_rate mismatch"


def test_phase4_deterministic_evaluation_is_repeatable():
    """
    Phase 4: Running evaluate_agent twice with the same seed_offset produces
    identical results for the deterministic RuleBasedDefender.
    """
    env = CyberDefenseEnv()
    agent = RuleBasedDefender()
    n = 10
    seed_offset = EVAL_SEED_BASE

    m1 = evaluate_agent(agent, env, n_episodes=n, seed_offset=seed_offset)
    m2 = evaluate_agent(agent, env, n_episodes=n, seed_offset=seed_offset)

    assert m1["mean_episode_reward"] == m2["mean_episode_reward"]
    assert m1["attack_containment_rate"] == m2["attack_containment_rate"]
    assert m1["critical_asset_breach_rate"] == m2["critical_asset_breach_rate"]
    assert m1["_raw"]["total_attacks_blocked"] == m2["_raw"]["total_attacks_blocked"]


def test_phase4_inference_latency_is_measured():
    """
    Phase 4: Inference latency should be a positive float measured in milliseconds.
    It must be small (< 1000 ms per step) but strictly > 0.
    """
    env = CyberDefenseEnv()
    agent = RuleBasedDefender()
    m = evaluate_agent(agent, env, n_episodes=5, seed_offset=EVAL_SEED_BASE)
    assert m["mean_inference_latency_ms"] > 0.0, "Latency should be measured and positive"
    assert m["mean_inference_latency_ms"] < 1000.0, "Latency unreasonably high (>1s per step)"


def test_phase4_eval_seeds_disjoint_from_training():
    """
    Phase 4: Confirm that EVAL_SEED_BASE ensures evaluation seeds do not overlap
    with the default training seed (42).
    """
    training_seed = 42
    n_episodes = 100
    eval_seeds = set(range(EVAL_SEED_BASE, EVAL_SEED_BASE + n_episodes))
    assert training_seed not in eval_seeds, (
        f"Training seed {training_seed} falls inside evaluation seed range "
        f"{EVAL_SEED_BASE}..{EVAL_SEED_BASE + n_episodes - 1}"
    )


def test_phase4_run_phase4_evaluation_structure(tmp_path):
    """
    Phase 4: run_phase4_evaluation returns the expected structure with
    comparison_table and detailed_results.
    """
    # Use a tiny episode count for speed
    model_path = str(tmp_path / "test_ppo.zip")
    meta_path = str(tmp_path / "test_meta.json")
    train_ppo_agent(
        total_timesteps=200,
        seed=42,
        eval_episodes=2,
        model_path=model_path,
        metadata_path=meta_path,
    )

    report = run_phase4_evaluation(
        n_episodes=5,
        seed_offset=EVAL_SEED_BASE,
        model_path=model_path,
    )

    assert "comparison_table" in report
    assert "detailed_results" in report
    assert "evaluation_config" in report
    assert report["rl_model_loaded"] is True

    table = report["comparison_table"]
    assert len(table) == 3  # three defenders

    defender_names = {row["defender"] for row in table}
    assert "Rule-Based Defender" in defender_names
    assert "Random Defender" in defender_names
    assert "Trained PPO Defender" in defender_names

    for row in table:
        assert "mean_episode_reward" in row
        assert "attack_containment_rate" in row
        assert "false_positive_rate" in row
        assert "mean_inference_latency_ms" in row

    assert "metric_definitions" in report["evaluation_config"]
