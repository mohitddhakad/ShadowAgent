"""
ShadowAgent Reinforcement Learning Foundation.
Autonomous Blue Team defense simulation using Gymnasium and Stable-Baselines3.
"""

from .env import CyberDefenseEnv
from .agent import (
    RuleBasedDefender,
    RandomDefender,
    train_ppo_agent,
    evaluate_agent,
    evaluate_policy_against_baseline,
    run_phase4_evaluation,
    get_rl_status,
    predict_defense_action,
    TrainingProgressCallback,
    DEFAULT_MODEL_PATH,
    DEFAULT_METADATA_PATH,
    EVAL_SEED_BASE,
)

__all__ = [
    "CyberDefenseEnv",
    "RuleBasedDefender",
    "RandomDefender",
    "train_ppo_agent",
    "evaluate_agent",
    "evaluate_policy_against_baseline",
    "run_phase4_evaluation",
    "get_rl_status",
    "predict_defense_action",
    "TrainingProgressCallback",
    "DEFAULT_MODEL_PATH",
    "DEFAULT_METADATA_PATH",
    "EVAL_SEED_BASE",
]
