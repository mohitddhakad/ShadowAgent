"""
Reinforcement Learning Agent, Training Pipeline & Evaluation Module.

Provides:
- Rule-based baseline defender (heuristic)
- Random baseline defender
- Stable-Baselines3 PPO training pipeline with atomic model persistence & progress callback
- Metadata tracking (hyperparameters, metrics, system versions)
- Model inference availability (predict_defense_action)
- Robust error handling and ephemeral storage documentation
- Empirical evaluation and comparative benchmarking (Phase 4)

Phase 4 evaluation design:
  - All defenders are evaluated on the SAME set of seeded episodes.
  - Evaluation seeds use the range [EVAL_SEED_BASE, EVAL_SEED_BASE + n_episodes) to
    guarantee separation from any training seed (default training seed is 42, which
    falls well outside this evaluation block).
  - The following metrics are computed consistently for every defender:
      mean_episode_reward        : mean total reward per episode
      std_episode_reward         : standard deviation of per-episode total reward
      attack_containment_rate    : fraction of episodes where >=1 attack was blocked
                                   (denominator = total episodes evaluated)
      critical_asset_breach_rate : fraction of episodes where the database was exfiltrated
                                   (denominator = total episodes evaluated)
      attack_detection_rate      : attacks_blocked / threats_generated across all episodes
                                   (denominator = total threats generated; 0.0 when no threats)
      false_positive_rate        : false_isolations / (actions_taken - passive_actions) across
                                   all episodes. Denominator = total non-passive defensive
                                   interventions issued by the agent. Defined as 0.0 when
                                   denominator is zero (no interventions issued).
      avg_actions_per_episode    : mean total steps per episode (every step is one action)
      mean_inference_latency_ms  : mean per-step wall-clock inference time in milliseconds,
                                   measured as time elapsed exclusively inside agent.predict().
                                   Does not include environment step time.
  - PPO is always run with deterministic=True (no exploration during evaluation).
  - Random defender uses a fixed per-episode seed so its action sequence is reproducible
    and fair across repeated evaluation runs.
"""

from __future__ import annotations

import json
import logging
import os
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import gymnasium as gym
import numpy as np
import stable_baselines3
from stable_baselines3 import PPO
from stable_baselines3.common.callbacks import BaseCallback
import torch

from .env import ACTION_NAMES, CyberDefenseEnv, NODE_LIST

logger = logging.getLogger("shadowagent.rl")

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
DEFAULT_MODEL_PATH = os.path.join(MODEL_DIR, "ppo_defense.zip")
DEFAULT_METADATA_PATH = os.path.join(MODEL_DIR, "model_metadata.json")

# Evaluation seeds start well above the default training seed (42) to
# guarantee no overlap between training and evaluation scenarios.
EVAL_SEED_BASE = 90_000


# ── Training Callback ─────────────────────────────────────────────────────────

class TrainingProgressCallback(BaseCallback):
    """
    Custom Stable-Baselines3 callback to record training statistics,
    episode reward trajectory, episode lengths, and protection outcomes.
    """

    def __init__(self, verbose: int = 0):
        super().__init__(verbose)
        self.episode_rewards: List[float] = []
        self.episode_lengths: List[int] = []
        self.current_ep_reward: float = 0.0
        self.current_ep_length: int = 0
        self.data_protected_history: List[bool] = []
        self.step_history: List[int] = []

    def _on_step(self) -> bool:
        rewards = self.locals.get("rewards")
        dones = self.locals.get("dones")
        infos = self.locals.get("infos")

        if rewards is not None and len(rewards) > 0:
            self.current_ep_reward += float(rewards[0])
            self.current_ep_length += 1

        if dones is not None and len(dones) > 0 and dones[0]:
            self.episode_rewards.append(round(self.current_ep_reward, 2))
            self.episode_lengths.append(self.current_ep_length)
            if infos and len(infos) > 0:
                self.data_protected_history.append(bool(infos[0].get("data_protected", True)))
            self.current_ep_reward = 0.0
            self.current_ep_length = 0
            self.step_history.append(self.num_timesteps)

        return True

    def get_summary(self) -> Dict[str, Any]:
        total_eps = len(self.episode_rewards)
        if total_eps == 0:
            return {
                "total_episodes": 0,
                "mean_episode_reward": 0.0,
                "std_episode_reward": 0.0,
                "recent_20_mean_reward": 0.0,
                "mean_episode_length": 0.0,
                "data_protection_success_rate": 0.0,
            }
        recent_eps = self.episode_rewards[-20:] if total_eps >= 20 else self.episode_rewards
        prot_count = sum(1 for p in self.data_protected_history if p)
        return {
            "total_episodes": total_eps,
            "mean_episode_reward": round(float(np.mean(self.episode_rewards)), 2),
            "std_episode_reward": round(float(np.std(self.episode_rewards)), 2),
            "recent_20_mean_reward": round(float(np.mean(recent_eps)), 2),
            "mean_episode_length": round(float(np.mean(self.episode_lengths)), 2),
            "data_protection_success_rate": round(float(prot_count / max(total_eps, 1)), 4),
        }


# ── Baseline Agents ───────────────────────────────────────────────────────────

class RuleBasedDefender:
    """
    Heuristic rule-based Blue Team agent.
    Acts on visible node states using fixed cybersecurity heuristics.
    """

    def predict(self, obs: np.ndarray, deterministic: bool = True) -> Tuple[int, None]:
        # obs indices: 0..8 node states, 9 honeypot, 10 phase
        honeypot_tripped = obs[9] > 0.5
        phase_normalized = obs[10]

        # Phase 3 or 4: Emergency database protection or isolation
        if phase_normalized >= 0.75 or honeypot_tripped:
            return 4, None  # LOCKDOWN_DATABASE

        # Phase 2: Lateral movement containment on app server
        if phase_normalized >= 0.50:
            return 3, None  # ISOLATE_APP_SERVER

        # Phase 1: Check workstation and identity states
        user_state = obs[1]      # user-1
        identity_state = obs[3]  # identity-1

        if user_state >= 0.25:
            return 1, None  # ISOLATE_WORKSTATION
        if identity_state >= 0.25:
            return 2, None  # FREEZE_IDENTITY_SESSION

        return 0, None  # PASSIVE_MONITOR


class RandomDefender:
    """Random action baseline agent for empirical grounding."""

    def __init__(self, action_space: Any) -> None:
        self.action_space = action_space

    def predict(self, obs: np.ndarray, deterministic: bool = True) -> Tuple[int, None]:
        return int(self.action_space.sample()), None


# ── Evaluation ────────────────────────────────────────────────────────────────

def evaluate_agent(
    agent: Any,
    env: CyberDefenseEnv,
    n_episodes: int = 100,
    seed_offset: int = EVAL_SEED_BASE,
    deterministic: bool = True,
) -> Dict[str, Any]:
    """
    Empirically evaluate an agent policy over n_episodes under identical seeded conditions.

    Metric definitions (consistent across all three defenders):
      mean_episode_reward        : mean of per-episode cumulative reward.
      std_episode_reward         : standard deviation of per-episode cumulative reward.
      attack_containment_rate    : episodes where attacks_blocked >= 1 / total episodes.
      critical_asset_breach_rate : episodes where data_protected == False / total episodes.
      attack_detection_rate      : sum(attacks_blocked) / sum(threats_generated).
                                   0.0 when threats_generated == 0.
      false_positive_rate        : sum(false_isolations) / sum(defensive_interventions).
                                   Denominator = steps where agent chose a non-passive
                                   action (action != 0). 0.0 when denominator == 0.
      avg_actions_per_episode    : mean total steps per episode.
      mean_inference_latency_ms  : mean per-step wall-clock time (ms) inside agent.predict()
                                   only; environment step time is excluded.

    PPO is always called with deterministic=True (no exploration noise during evaluation).
    The random defender's action_space is seeded per-episode for reproducibility.

    Args:
        agent           : Any object with a predict(obs, deterministic) -> (action, _) method.
        env             : CyberDefenseEnv instance.
        n_episodes      : Number of independent evaluation episodes. Default 100.
        seed_offset     : Base seed; episode i uses seed_offset + i.
                          Default EVAL_SEED_BASE (90_000) ensures separation from training seeds.
        deterministic   : Passed to agent.predict(). Should always be True for fair comparison.

    Returns:
        dict with all metric fields defined above.
    """
    rewards: List[float] = []
    episode_lengths: List[int] = []
    data_protected_list: List[bool] = []
    per_ep_blocked: List[int] = []
    per_ep_threats: List[int] = []
    per_ep_false_iso: List[int] = []
    per_ep_interventions: List[int] = []
    latency_samples: List[float] = []  # per-step inference latency in ms

    for ep in range(n_episodes):
        ep_seed = seed_offset + ep

        # Seed the random defender's action_space for reproducibility
        if hasattr(agent, "action_space") and hasattr(agent.action_space, "seed"):
            agent.action_space.seed(ep_seed)

        obs, _ = env.reset(seed=ep_seed)
        ep_reward = 0.0
        ep_steps = 0
        ep_interventions = 0
        terminated = False
        truncated = False

        while not (terminated or truncated):
            # Measure inference latency (predict only — not env.step)
            t0 = time.perf_counter()
            action, _ = agent.predict(obs, deterministic=deterministic)
            t1 = time.perf_counter()
            latency_samples.append((t1 - t0) * 1000.0)  # convert to ms

            action_int = int(action)
            if action_int != 0:  # non-passive intervention
                ep_interventions += 1

            obs, reward, terminated, truncated, info = env.step(action_int)
            ep_reward += reward
            ep_steps += 1

        rewards.append(ep_reward)
        episode_lengths.append(ep_steps)
        data_protected_list.append(bool(info.get("data_protected", False)))
        per_ep_blocked.append(int(info.get("attacks_blocked", 0)))
        per_ep_threats.append(int(info.get("threats_generated", 0)))
        per_ep_false_iso.append(int(info.get("false_isolations", 0)))
        per_ep_interventions.append(ep_interventions)

    # ── Aggregate metrics ─────────────────────────────────────────────────────
    n = max(n_episodes, 1)
    total_blocked_agg = sum(per_ep_blocked)
    total_threats_agg = sum(per_ep_threats)
    total_false_iso_agg = sum(per_ep_false_iso)
    total_interventions_agg = sum(per_ep_interventions)

    mean_reward = round(float(np.mean(rewards)), 4) if rewards else 0.0
    std_reward = round(float(np.std(rewards)), 4) if rewards else 0.0

    # attack_containment_rate: fraction of episodes where >=1 attack was blocked
    containment_rate = round(
        float(sum(1 for b in per_ep_blocked if b >= 1) / n), 4
    )

    # critical_asset_breach_rate: fraction of episodes where data was exfiltrated
    breach_rate = round(
        float(sum(1 for p in data_protected_list if not p) / n), 4
    )

    # attack_detection_rate: total attacks blocked / total threats generated
    # denominator is total threats generated across all episodes
    attack_detection_rate = round(
        float(total_blocked_agg / max(total_threats_agg, 1)), 4
    )

    # false_positive_rate: false isolations / non-passive interventions
    # denominator is total non-passive actions taken by the agent
    false_positive_rate = round(
        float(total_false_iso_agg / max(total_interventions_agg, 1)), 4
    )

    avg_actions_per_episode = round(float(np.mean(episode_lengths)), 4)

    mean_inference_latency_ms = round(
        float(np.mean(latency_samples)) if latency_samples else 0.0, 4
    )

    return {
        "episodes_evaluated": n_episodes,
        # Core reward
        "mean_episode_reward": mean_reward,
        "std_episode_reward": std_reward,
        # Defense effectiveness
        "attack_containment_rate": containment_rate,
        "critical_asset_breach_rate": breach_rate,
        "attack_detection_rate": attack_detection_rate,
        # False positive analysis
        "false_positive_rate": false_positive_rate,
        "false_positive_rate_denominator": "non_passive_interventions",
        # Activity
        "avg_actions_per_episode": avg_actions_per_episode,
        # Latency
        "mean_inference_latency_ms": mean_inference_latency_ms,
        # Raw counts for transparency
        "_raw": {
            "total_attacks_blocked": total_blocked_agg,
            "total_threats_generated": total_threats_agg,
            "total_false_isolations": total_false_iso_agg,
            "total_non_passive_interventions": total_interventions_agg,
            "data_protected_episodes": sum(1 for p in data_protected_list if p),
            "data_breached_episodes": sum(1 for p in data_protected_list if not p),
        },
        # Backward compat fields (used by existing metadata / frontend)
        "data_protection_rate": round(
            float(sum(1 for p in data_protected_list if p) / n), 4
        ),
        "avg_attacks_blocked": round(float(total_blocked_agg / n), 4),
        "avg_false_isolations": round(float(total_false_iso_agg / n), 4),
    }


# ── Training ──────────────────────────────────────────────────────────────────

def train_ppo_agent(
    total_timesteps: int = 5000,
    seed: int = 42,
    learning_rate: float = 0.001,
    eval_episodes: int = 20,
    model_path: str = DEFAULT_MODEL_PATH,
    metadata_path: str = DEFAULT_METADATA_PATH,
) -> Dict[str, Any]:
    """
    Train a Stable-Baselines3 PPO policy on CyberDefenseEnv with atomic persistence.

    Guarantees:
    - Uses MlpPolicy on CyberDefenseEnv.
    - Progress tracked via TrainingProgressCallback.
    - Saves to temporary file first, verifies artifact can be loaded and run inference.
    - Only overwrites previous model if training and validation succeeded.
    - Companion metadata JSON saved alongside model artifact.
    - Errors are captured and reported clearly without destroying existing artifacts.
    """
    if total_timesteps < 100:
        raise ValueError(f"total_timesteps must be >= 100, got {total_timesteps}")

    target_dir = os.path.dirname(model_path)
    os.makedirs(target_dir, exist_ok=True)

    started_at = datetime.now(timezone.utc).isoformat()
    start_clock = time.perf_counter()

    env = CyberDefenseEnv(seed=seed)
    callback = TrainingProgressCallback()

    model = PPO(
        policy="MlpPolicy",
        env=env,
        learning_rate=learning_rate,
        n_steps=64,
        batch_size=32,
        gamma=0.95,
        verbose=0,
        seed=seed,
    )

    temp_model_path = os.path.join(target_dir, f".tmp_ppo_{uuid.uuid4().hex[:8]}.zip")

    try:
        # 1. Train model
        model.learn(total_timesteps=total_timesteps, callback=callback)
        end_clock = time.perf_counter()
        completed_at = datetime.now(timezone.utc).isoformat()
        duration_sec = round(end_clock - start_clock, 2)

        # 2. Save to temporary staging artifact
        model.save(temp_model_path)

        # 3. Validate temporary artifact integrity (check size, load, inference test)
        if not os.path.exists(temp_model_path) or os.path.getsize(temp_model_path) == 0:
            raise RuntimeError("Training produced an empty or missing model artifact.")

        verification_env = CyberDefenseEnv(seed=seed)
        loaded_model = PPO.load(temp_model_path, env=verification_env)
        test_obs, _ = verification_env.reset(seed=seed)
        test_action, _ = loaded_model.predict(test_obs, deterministic=True)
        if not verification_env.action_space.contains(int(test_action)):
            raise RuntimeError(f"Trained model produced invalid action: {test_action}")

        # 4. Atomic swap: replace production model file safely
        os.replace(temp_model_path, model_path)

        # 5. Run post-training empirical evaluation against heuristic baselines
        eval_results = evaluate_policy_against_baseline(
            model_path=model_path,
            n_episodes=eval_episodes,
        )

        # 6. Save companion model metadata JSON
        metadata = {
            "status": "ready",
            "algorithm": "PPO (Proximal Policy Optimization)",
            "policy_type": "MlpPolicy",
            "total_timesteps": total_timesteps,
            "seed": seed,
            "hyperparameters": {
                "learning_rate": learning_rate,
                "gamma": 0.95,
                "n_steps": 64,
                "batch_size": 32,
            },
            "environment": {
                "name": "CyberDefenseEnv",
                "observation_space": "Box(11,) in [0.0, 1.0]",
                "action_space": "Discrete(6)",
            },
            "system_info": {
                "gymnasium_version": gym.__version__,
                "stable_baselines3_version": stable_baselines3.__version__,
                "torch_version": torch.__version__,
            },
            "saved_artifact": os.path.basename(model_path),
            "model_size_bytes": os.path.getsize(model_path),
            "started_at": started_at,
            "completed_at": completed_at,
            "duration_seconds": duration_sec,
            "training_progress": callback.get_summary(),
            "evaluation": eval_results,
            "storage_notes": (
                "Model artifact and metadata are stored on the local filesystem. "
                "Ephemeral cloud hosts (such as Render free tier) reset the local filesystem upon container restarts "
                "unless backed by a persistent volume."
            ),
        }

        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2)

        # 7. Persist training metadata to database / active repository
        training_id = str(uuid.uuid4())
        metadata["id"] = training_id
        db_persisted = False
        try:
            from persistence import get_repository
            repo = get_repository()
            db_persisted = repo.save_rl_training_run({
                "id": training_id,
                "algorithm": "PPO (Proximal Policy Optimization)",
                "policy_type": "MlpPolicy",
                "total_timesteps": total_timesteps,
                "seed": seed,
                "hyperparameters": metadata["hyperparameters"],
                "training_progress": callback.get_summary(),
                "saved_artifact": os.path.basename(model_path),
                "duration_seconds": duration_sec,
                "status": "completed",
                "metadata": metadata,
                "started_at": started_at,
                "completed_at": completed_at,
            })
            if eval_results:
                eval_id = str(uuid.uuid4())
                repo.save_rl_evaluation({
                    "id": eval_id,
                    "training_run_id": training_id,
                    "phase": "Post-Training Benchmark Evaluation",
                    "evaluation_config": eval_results.get("evaluation_config", {}),
                    "comparison_table": [],
                    "detailed_results": eval_results,
                    "rl_model_loaded": True,
                    "duration_seconds": None,
                    "started_at": completed_at,
                })
        except Exception as exc:
            logger.warning("[RL Persistence] Could not persist training run to repository: %s", exc)

        return {
            "id": training_id,
            "status": "completed",
            "algorithm": "PPO (Proximal Policy Optimization)",
            "policy_type": "MlpPolicy",
            "total_timesteps": total_timesteps,
            "seed": seed,
            "saved_path": os.path.basename(model_path),
            "started_at": started_at,
            "completed_at": completed_at,
            "duration_seconds": duration_sec,
            "training_progress": callback.get_summary(),
            "evaluation": eval_results,
            "storage_type": "atomic_local_filesystem",
            "metadata_saved": True,
            "db_persisted": db_persisted,
        }

    except Exception as exc:
        if os.path.exists(temp_model_path):
            try:
                os.remove(temp_model_path)
            except Exception:
                pass
        logger.error("[RL Training] PPO training or artifact validation failed: %s", exc)
        raise RuntimeError(f"PPO training failed: {exc}") from exc


# ── Inference Availability ───────────────────────────────────────────────────

def predict_defense_action(
    obs: np.ndarray,
    deterministic: bool = True,
    model_path: Optional[str] = DEFAULT_MODEL_PATH,
) -> Tuple[int, str]:
    """
    Make trained model available for inference after training, with heuristic fallback.
    Returns (action_index, policy_source).
    """
    target_path = model_path or DEFAULT_MODEL_PATH
    if os.path.exists(target_path):
        try:
            env = CyberDefenseEnv()
            model = PPO.load(target_path, env=env)
            action, _ = model.predict(obs, deterministic=deterministic)
            return int(action), "ppo_trained_agent"
        except Exception as exc:
            logger.warning("[RL Inference] Failed to run inference with PPO model (%s), falling back to RuleBasedDefender", exc)

    rule_agent = RuleBasedDefender()
    action, _ = rule_agent.predict(obs, deterministic=deterministic)
    return int(action), "rule_based_baseline"


# ── Comparative Benchmark ─────────────────────────────────────────────────────

def evaluate_policy_against_baseline(
    model_path: Optional[str] = DEFAULT_MODEL_PATH,
    n_episodes: int = 100,
    seed_offset: int = EVAL_SEED_BASE,
) -> Dict[str, Any]:
    """
    Compare RL agent, Rule-Based Defender, and Random Baseline under identical seeds.

    All three defenders are evaluated on the exact same set of seeded episodes:
    episodes i = 0..n_episodes-1 each use seed = seed_offset + i.

    The default seed_offset (EVAL_SEED_BASE = 90_000) ensures evaluation seeds
    are completely disjoint from any training scenario (training seed = 42 by default).

    Args:
        model_path  : Path to ppo_defense.zip. Evaluated only if the file exists.
        n_episodes  : Number of evaluation episodes per defender. Default 100.
        seed_offset : Base seed for the evaluation block.

    Returns:
        dict with keys: rule_based_baseline, random_baseline, rl_trained_agent,
        rl_model_loaded, evaluation_config.
    """
    env = CyberDefenseEnv()
    results: Dict[str, Any] = {}

    eval_kwargs = {"n_episodes": n_episodes, "seed_offset": seed_offset, "deterministic": True}

    # 1. Rule-Based Defender
    rule_agent = RuleBasedDefender()
    results["rule_based_baseline"] = evaluate_agent(rule_agent, env, **eval_kwargs)

    # 2. Random Defender (seeded per-episode via action_space.seed inside evaluate_agent)
    random_agent = RandomDefender(env.action_space)
    results["random_baseline"] = evaluate_agent(random_agent, env, **eval_kwargs)

    # 3. Trained RL Agent (deterministic=True — no exploration)
    target_path = model_path or DEFAULT_MODEL_PATH
    if os.path.exists(target_path):
        try:
            rl_model = PPO.load(target_path, env=env)
            results["rl_trained_agent"] = evaluate_agent(rl_model, env, **eval_kwargs)
            results["rl_model_loaded"] = True
        except Exception as exc:
            results["rl_trained_agent"] = None
            results["rl_model_loaded"] = False
            results["rl_error"] = str(exc)
    else:
        results["rl_trained_agent"] = None
        results["rl_model_loaded"] = False

    # Attach evaluation configuration for transparency
    results["evaluation_config"] = {
        "n_episodes_per_defender": n_episodes,
        "seed_range": f"{seed_offset} to {seed_offset + n_episodes - 1}",
        "evaluation_seed_base": seed_offset,
        "ppo_deterministic": True,
        "metric_definitions": {
            "attack_containment_rate": "episodes with attacks_blocked >= 1 / total episodes",
            "critical_asset_breach_rate": "episodes with data breach / total episodes",
            "attack_detection_rate": "total attacks_blocked / total threats_generated",
            "false_positive_rate": "total false_isolations / total non-passive interventions (action != 0)",
            "avg_actions_per_episode": "mean episode length in steps",
            "mean_inference_latency_ms": "mean wall-clock time (ms) inside agent.predict() per step",
        },
    }

    return results


def run_phase4_evaluation(
    n_episodes: int = 100,
    seed_offset: int = EVAL_SEED_BASE,
    model_path: Optional[str] = DEFAULT_MODEL_PATH,
) -> Dict[str, Any]:
    """
    Phase 4 fair comparative evaluation entry point.

    Evaluates Rule-Based Defender, Random Defender, and Trained PPO Defender
    across the same n_episodes seeded scenarios. Generates a structured report
    with all metric definitions, raw counts, and a summary comparison table.

    Args:
        n_episodes  : Independent evaluation episodes per defender. Default 100.
        seed_offset : Base seed for the evaluation block.
        model_path  : Path to ppo_defense.zip.

    Returns:
        Full evaluation report dict.
    """
    started_at = datetime.now(timezone.utc).isoformat()
    t0 = time.perf_counter()

    benchmark = evaluate_policy_against_baseline(
        model_path=model_path,
        n_episodes=n_episodes,
        seed_offset=seed_offset,
    )

    duration_sec = round(time.perf_counter() - t0, 2)

    # Build a summary comparison table for quick inspection
    comparison_rows = []
    for key, label in [
        ("rule_based_baseline", "Rule-Based Defender"),
        ("random_baseline", "Random Defender"),
        ("rl_trained_agent", "Trained PPO Defender"),
    ]:
        m = benchmark.get(key)
        if m is None:
            continue
        comparison_rows.append({
            "defender": label,
            "policy_type": (
                "Heuristic (state-rule)" if key == "rule_based_baseline"
                else "Stochastic (uniform random)" if key == "random_baseline"
                else "Deep RL (PPO MlpPolicy)"
            ),
            "mean_episode_reward": m.get("mean_episode_reward"),
            "std_episode_reward": m.get("std_episode_reward"),
            "attack_containment_rate": m.get("attack_containment_rate"),
            "critical_asset_breach_rate": m.get("critical_asset_breach_rate"),
            "attack_detection_rate": m.get("attack_detection_rate"),
            "false_positive_rate": m.get("false_positive_rate"),
            "avg_actions_per_episode": m.get("avg_actions_per_episode"),
            "mean_inference_latency_ms": m.get("mean_inference_latency_ms"),
        })

    eval_id = str(uuid.uuid4())
    report = {
        "id": eval_id,
        "phase": "Phase 4 — Fair Comparative Evaluation",
        "started_at": started_at,
        "duration_seconds": duration_sec,
        "evaluation_config": benchmark.get("evaluation_config", {}),
        "comparison_table": comparison_rows,
        "detailed_results": {
            "rule_based_baseline": benchmark.get("rule_based_baseline"),
            "random_baseline": benchmark.get("random_baseline"),
            "rl_trained_agent": benchmark.get("rl_trained_agent"),
        },
        "rl_model_loaded": benchmark.get("rl_model_loaded", False),
        "rl_error": benchmark.get("rl_error"),
    }

    # Persist evaluation report to active repository (Supabase / In-Memory)
    try:
        from persistence import get_repository
        repo = get_repository()
        repo.save_rl_evaluation(report)
    except Exception as exc:
        logger.warning("[RL Persistence] Failed to save evaluation report to repository: %s", exc)

    # Persist backup copy to local disk for offline / disk inspection
    try:
        evals_dir = os.path.join(os.path.dirname(__file__), "evaluations")
        os.makedirs(evals_dir, exist_ok=True)
        eval_slug = started_at.replace(":", "-").replace(".", "-")
        local_eval_path = os.path.join(evals_dir, f"eval_{eval_slug}_{eval_id[:8]}.json")
        with open(local_eval_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2)
    except Exception as exc:
        logger.warning("[RL Persistence] Failed to save evaluation to local disk: %s", exc)

    return report


def get_rl_status(
    model_path: str = DEFAULT_MODEL_PATH,
    metadata_path: str = DEFAULT_METADATA_PATH,
) -> Dict[str, Any]:
    """Return status, metadata, specifications, and storage strategy of the RL defense module."""
    model_exists = os.path.exists(model_path)
    model_info = None
    metadata = None

    if os.path.exists(metadata_path):
        try:
            with open(metadata_path, "r", encoding="utf-8") as f:
                metadata = json.load(f)
        except Exception:
            metadata = None

    # Fallback to database repository metadata if local metadata is missing (e.g. ephemeral restart)
    if metadata is None:
        try:
            from persistence import get_repository
            repo = get_repository()
            latest = repo.get_latest_rl_training_run()
            if latest and latest.get("metadata"):
                metadata = latest["metadata"]
        except Exception:
            pass

    model_loaded = False
    load_error = None
    if model_exists:
        stat = os.stat(model_path)
        try:
            # Verify artifact can be loaded and policy weights are valid
            PPO.load(model_path)
            model_loaded = True
        except Exception as exc:
            model_loaded = False
            load_error = str(exc)
            logger.warning("[RL Status] Found artifact at %s but load failed: %s", model_path, exc)

        model_info = {
            "file": os.path.basename(model_path),
            "size_kb": round(stat.st_size / 1024, 1),
            "last_modified": datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat(),
            "total_timesteps": metadata.get("total_timesteps") if metadata else None,
            "seed": metadata.get("seed") if metadata else None,
            "completed_at": metadata.get("completed_at") if metadata else None,
            "storage_type": "atomic_local_filesystem",
            "load_verified": model_loaded,
        }

    return {
        "status": "ready",
        "framework": "Gymnasium + Stable-Baselines3",
        "algorithm": "PPO (Proximal Policy Optimization)",
        "policy_type": "MlpPolicy",
        "model_trained": model_exists and model_loaded,
        "model_loaded": model_loaded,
        "model_load_error": load_error,
        "model_details": model_info,
        "metadata": metadata,
        "environment_spec": {
            "observation_space": "Box(11,) float in [0.0, 1.0]",
            "observation_description": [
                "0-8: Security status of 9 nodes (0.0: clean, 0.25: suspicious, 0.50: compromised, 0.75: isolated, 1.0: honeypot)",
                "9: Honeypot triggered flag (0.0 or 1.0)",
                "10: Attack phase progression (0.25 to 1.0)",
            ],
            "action_space": "Discrete(6)",
            "actions": ACTION_NAMES,
            "reward_function": {
                "containment_reward": "+8.0 for isolating an actively compromised or targeted asset",
                "honeypot_alert_reward": "+5.0 for early warning from decoy server",
                "false_positive_penalty": "-2.0 for isolating a clean non-targeted asset",
                "database_breach_penalty": "-10.0 for uncontained data access",
                "step_cost": "-0.2 latency penalty per action",
                "mission_terminal_bonus": "+15.0 if data protected at end of attack",
                "mission_terminal_penalty": "-15.0 if database exfiltrated",
            },
        },
        "storage_strategy": {
            "type": "atomic_local_filesystem",
            "artifact_path": model_path,
            "metadata_path": metadata_path,
            "limitations": [
                "Local filesystem storage is subject to container ephemerality (e.g. on Render free-tier, container resets wipe local disks).",
                "For permanent production persistence across reboots, mount a persistent cloud volume or upload to object storage (S3/Supabase Storage).",
            ],
        },
        "limitations": [
            "Discrete abstract state space — does not interface with physical packets or real networks.",
            "Attacker policy uses seeded stochastic transitions rather than an adversarial multi-agent game.",
            "Actions represent high-level containment abstractions rather than specific host agent commands.",
        ],
    }
