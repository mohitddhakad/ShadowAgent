import React, { useState, useEffect, useCallback, useRef } from 'react';
import {
  BrainCircuit,
  Play,
  RotateCcw,
  CheckCircle2,
  AlertTriangle,
  Cpu,
  FileCode,
  Activity,
  BarChart2,
  Clock,
  Info,
  ChevronDown,
  ChevronUp,
} from 'lucide-react';
import type { RLStatus, Phase4Report, Phase4DefenderMetrics, TrainResponse, RLEvaluationSummary } from '../types';
import { api } from '../api';

// ── Colour palette ─────────────────────────────────────────────────────────────
const C = {
  bg: '#070a12',
  card: '#0d121f',
  cardBorder: '#1c2638',
  row: '#121929',
  cyan: '#06b6d4',
  sky: '#38bdf8',
  green: '#10b981',
  greenDim: '#0b261d',
  greenBorder: '#065f46',
  yellow: '#f59e0b',
  yellowDim: '#2e240a',
  yellowBorder: '#854d0e',
  red: '#ef4444',
  redDim: '#2d1216',
  redBorder: '#7f1d1d',
  orange: '#fb923c',
  purple: '#a78bfa',
  muted: '#64748b',
  dimText: '#94a3b8',
  text: '#f8fafc',
};

// ── Model status type ──────────────────────────────────────────────────────────
type ModelStatus = 'untrained' | 'training' | 'trained' | 'failed';

// ── Helper: simple bar chart (SVG) ────────────────────────────────────────────
interface BarChartProps {
  items: { label: string; value: number; color: string }[];
  maxValue?: number;
  unit?: string;
  height?: number;
}
const BarChart: React.FC<BarChartProps> = ({ items, maxValue, unit = '', height = 90 }) => {
  const max = maxValue ?? Math.max(...items.map((i) => i.value), 0.001);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
      {items.map((item) => {
        const pct = Math.round((item.value / max) * 100);
        return (
          <div key={item.label} style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <div style={{ width: 110, fontSize: 10, color: C.dimText, textAlign: 'right', flexShrink: 0 }}>
              {item.label}
            </div>
            <div
              style={{
                flex: 1,
                height: height / items.length - 2,
                background: '#1c2638',
                borderRadius: 3,
                overflow: 'hidden',
                minHeight: 14,
              }}
            >
              <div
                style={{
                  width: `${pct}%`,
                  height: '100%',
                  background: item.color,
                  borderRadius: 3,
                  transition: 'width 0.5s ease',
                }}
              />
            </div>
            <div style={{ width: 54, fontSize: 11, color: C.text, fontWeight: 600, textAlign: 'right', flexShrink: 0 }}>
              {typeof item.value === 'number' && unit === '%'
                ? `${(item.value * 100).toFixed(1)}%`
                : item.value.toFixed(2)}{unit !== '%' ? unit : ''}
            </div>
          </div>
        );
      })}
    </div>
  );
};

// ── Helper: stat cell ──────────────────────────────────────────────────────────
const StatCell: React.FC<{ label: string; value: React.ReactNode; color?: string }> = ({
  label, value, color = C.text,
}) => (
  <div style={{ background: C.row, padding: '10px 12px', borderRadius: 6, border: `1px solid ${C.cardBorder}` }}>
    <div style={{ fontSize: 10, color: C.muted, textTransform: 'uppercase', fontWeight: 700 }}>{label}</div>
    <div style={{ fontSize: 13, fontWeight: 700, color, marginTop: 3 }}>{value}</div>
  </div>
);

// ── Helper: section header ─────────────────────────────────────────────────────
const SectionHeader: React.FC<{ icon: React.ReactNode; title: string; subtitle?: string; badge?: React.ReactNode }> = ({
  icon, title, subtitle, badge,
}) => (
  <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', marginBottom: 14 }}>
    <div>
      <div style={{ fontSize: 14, fontWeight: 700, color: C.text, display: 'flex', alignItems: 'center', gap: 7 }}>
        {icon}{title}
      </div>
      {subtitle && <div style={{ fontSize: 11, color: C.muted, marginTop: 3 }}>{subtitle}</div>}
    </div>
    {badge}
  </div>
);

// ── Helper: status badge ───────────────────────────────────────────────────────
const ModelStatusBadge: React.FC<{ modelStatus: ModelStatus }> = ({ modelStatus }) => {
  const configs: Record<ModelStatus, { label: string; bg: string; color: string; border: string }> = {
    untrained: { label: 'UNTRAINED BASELINE', bg: C.yellowDim, color: C.yellow, border: C.yellowBorder },
    training:  { label: 'TRAINING…',          bg: '#0b1b30',   color: C.sky,    border: '#1e40af' },
    trained:   { label: 'TRAINED — READY',     bg: C.greenDim,  color: C.green,  border: C.greenBorder },
    failed:    { label: 'TRAINING FAILED',     bg: C.redDim,    color: C.red,    border: C.redBorder },
  };
  const cfg = configs[modelStatus];
  return (
    <span
      style={{
        fontSize: 10,
        fontWeight: 700,
        textTransform: 'uppercase',
        letterSpacing: '0.04em',
        background: cfg.bg,
        color: cfg.color,
        border: `1px solid ${cfg.border}`,
        padding: '3px 10px',
        borderRadius: 4,
      }}
    >
      {cfg.label}
    </span>
  );
};

// ── Metric definition tooltip component ───────────────────────────────────────
const MetricInfo: React.FC<{ text: string }> = ({ text }) => {
  const [show, setShow] = useState(false);
  return (
    <span style={{ position: 'relative', display: 'inline-flex', alignItems: 'center' }}>
      <Info
        size={11}
        color={C.muted}
        style={{ cursor: 'pointer', marginLeft: 4 }}
        onMouseEnter={() => setShow(true)}
        onMouseLeave={() => setShow(false)}
      />
      {show && (
        <span
          style={{
            position: 'absolute',
            bottom: '100%',
            left: 0,
            background: '#1e293b',
            border: `1px solid ${C.cardBorder}`,
            borderRadius: 5,
            padding: '6px 10px',
            fontSize: 10,
            color: C.dimText,
            whiteSpace: 'nowrap',
            zIndex: 100,
            boxShadow: '0 4px 16px rgba(0,0,0,0.6)',
          }}
        >
          {text}
        </span>
      )}
    </span>
  );
};

function pct(v: number | undefined) {
  return v !== undefined ? `${(v * 100).toFixed(1)}%` : '—';
}
function num2(v: number | undefined) {
  return v !== undefined ? v.toFixed(2) : '—';
}

// ── Main component ─────────────────────────────────────────────────────────────
export const RLDefenseView: React.FC = () => {
  // ── State ──────────────────────────────────────────────────────────────────
  const [status, setStatus] = useState<RLStatus | null>(null);
  const [modelStatus, setModelStatus] = useState<ModelStatus>('untrained');
  const [trainingResult, setTrainingResult] = useState<TrainResponse | null>(null);
  const [trainingError, setTrainingError] = useState<string | null>(null);

  const [phase4Report, setPhase4Report] = useState<Phase4Report | null>(null);
  const [savedEvaluations, setSavedEvaluations] = useState<RLEvaluationSummary[]>([]);
  const [evaluating, setEvaluating] = useState<boolean>(false);
  const [evalError, setEvalError] = useState<string | null>(null);
  const [evalNotice, setEvalNotice] = useState<string | null>(null);

  const [timesteps, setTimesteps] = useState<number>(5000);
  const [seed, setSeed] = useState<number>(42);
  const [evalEpisodes, setEvalEpisodes] = useState<number>(100);

  const [showEnvSpec, setShowEnvSpec] = useState<boolean>(false);
  const [loadingStatus, setLoadingStatus] = useState<boolean>(true);

  const trainingAbortRef = useRef<boolean>(false);

  // ── Fetch RL status & saved evaluations ────────────────────────────────────
  const fetchStatus = useCallback(async () => {
    setLoadingStatus(true);
    try {
      const data = await api.getRLStatus();
      setStatus(data);
      setModelStatus((prev) => {
        if (prev === 'training') return prev;
        if (data.model_load_error) {
          setTrainingError(`Model load verification failed: ${data.model_load_error}`);
          return 'failed';
        }
        if (data.model_trained && data.model_loaded !== false) {
          return 'trained';
        }
        return prev === 'failed' ? 'failed' : 'untrained';
      });

      // Retrieve saved evaluations from database
      try {
        const evals = await api.listRLEvaluations(10);
        setSavedEvaluations(evals);
        // Automatically load most recent evaluation if none currently displayed
        if (evals.length > 0) {
          setPhase4Report((current) => {
            if (current) return current;
            api.getRLEvaluation(evals[0].id).then(setPhase4Report).catch(() => {});
            return null;
          });
        }
      } catch {
        // non-fatal if evaluations table is empty or offline
      }
    } catch {
      // non-fatal; leave existing status
    } finally {
      setLoadingStatus(false);
    }
  }, []);

  const handleLoadEvaluation = async (evalId: string) => {
    try {
      setEvaluating(true);
      const report = await api.getRLEvaluation(evalId);
      setPhase4Report(report);
      setEvalNotice(`Loaded evaluation from database: ID ${report.id || evalId}`);
    } catch (err: unknown) {
      setEvalError(err instanceof Error ? err.message : 'Failed to load evaluation.');
    } finally {
      setEvaluating(false);
    }
  };

  useEffect(() => {
    fetchStatus();
  }, [fetchStatus]);

  // ── Training ───────────────────────────────────────────────────────────────
  const handleTrain = async () => {
    setModelStatus('training');
    setTrainingError(null);
    setTrainingResult(null);
    trainingAbortRef.current = false;

    try {
      const res = await api.trainRL({ total_timesteps: timesteps, seed });
      if (trainingAbortRef.current) return;
      setTrainingResult(res as unknown as TrainResponse);
      setModelStatus('trained');
      await fetchStatus();
    } catch (err: unknown) {
      if (trainingAbortRef.current) return;
      const msg = err instanceof Error ? err.message : 'Training failed.';
      setTrainingError(msg);
      setModelStatus('failed');
    }
  };

  // ── Phase 4 Evaluation ─────────────────────────────────────────────────────
  const handleEvaluate = useCallback(async () => {
    setEvaluating(true);
    setEvalError(null);
    setEvalNotice(null);
    try {
      const report = await api.evaluatePhase4(evalEpisodes);
      setPhase4Report(report);
      if (report.rl_model_loaded) {
        setModelStatus('trained');
      } else if (report.rl_error) {
        setEvalError(`Trained model failed to load: ${report.rl_error}`);
      }
      setEvalNotice(
        `Evaluation complete — ${report.evaluation_config.n_episodes_per_defender} episodes per defender, ` +
        `seeds ${report.evaluation_config.seed_range}. Duration: ${report.duration_seconds}s.`
      );
    } catch (err: unknown) {
      setEvalError(err instanceof Error ? err.message : 'Evaluation failed.');
    } finally {
      setEvaluating(false);
    }
  }, [evalEpisodes]);

  // ── Derived metadata display ───────────────────────────────────────────────
  const md = status?.metadata as Record<string, unknown> | null | undefined;
  const trainingProgress = (md?.training_progress ?? trainingResult?.training_progress) as Record<string, unknown> | undefined;
  const metaTimesteps = (md?.total_timesteps ?? trainingResult?.total_timesteps) as number | undefined;
  const metaSeed = (md?.seed ?? trainingResult?.seed) as number | undefined;
  const metaCompletedAt = (md?.completed_at ?? trainingResult?.completed_at) as string | undefined;
  const metaDuration = (md?.duration_seconds ?? trainingResult?.duration_seconds) as number | undefined;
  const metaHyperparams = md?.hyperparameters as Record<string, unknown> | undefined;

  // ── Render helpers ─────────────────────────────────────────────────────────
  const defenderLabels: Record<string, string> = {
    rule_based_baseline: 'Rule-Based',
    random_baseline: 'Random',
    rl_trained_agent: 'PPO',
  };
  const defenderColors: Record<string, string> = {
    rule_based_baseline: C.sky,
    random_baseline: C.muted,
    rl_trained_agent: C.green,
  };

  function getDefenderMetrics(key: string): Phase4DefenderMetrics | null {
    return phase4Report?.detailed_results?.[key as keyof typeof phase4Report.detailed_results] ?? null;
  }

  // ── Charts data ────────────────────────────────────────────────────────────
  const defenderKeys = ['rule_based_baseline', 'random_baseline', 'rl_trained_agent'];

  function chartItems(metricKey: keyof Phase4DefenderMetrics) {
    return defenderKeys.map((k) => {
      const m = getDefenderMetrics(k);
      return {
        label: defenderLabels[k],
        value: m ? (m[metricKey] as number) : 0,
        color: defenderColors[k],
      };
    });
  }

  // ── Comparison table ───────────────────────────────────────────────────────
  const compareRows = phase4Report?.comparison_table ?? [];

  return (
    <div
      style={{
        padding: 24,
        display: 'flex',
        flexDirection: 'column',
        gap: 20,
        height: '100%',
        overflowY: 'auto',
        boxSizing: 'border-box',
        background: C.bg,
      }}
    >
      {/* ── Header banner ──────────────────────────────────────────────────── */}
      <div
        style={{
          background: C.card,
          border: `1px solid ${C.cardBorder}`,
          borderLeft: `4px solid ${C.sky}`,
          borderRadius: 8,
          padding: '14px 18px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          flexWrap: 'wrap',
          gap: 12,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <BrainCircuit size={22} color={C.sky} />
          <div>
            <div style={{ fontSize: 14, fontWeight: 700, color: C.text }}>
              RL Defense Lab — Gymnasium + Stable-Baselines3 (PPO)
            </div>
            <div style={{ fontSize: 11, color: C.dimText, marginTop: 2 }}>
              Autonomous Blue Team agent trained in an isolated discrete Markov Decision Process. Educational simulation only — no real networks.
            </div>
          </div>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <span style={{ fontSize: 10, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.04em', background: '#0b261d', color: C.green, border: `1px solid ${C.greenBorder}`, padding: '3px 8px', borderRadius: 4 }}>
            EXPERIMENTAL
          </span>
          <span style={{ fontSize: 10, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.04em', background: C.row, color: C.dimText, border: `1px solid ${C.cardBorder}`, padding: '3px 8px', borderRadius: 4 }}>
            NO REAL NETWORKS
          </span>
        </div>
      </div>

      {/* ── MODEL STATUS & TRAINING CONTROLS ──────────────────────────────── */}
      <div style={{ background: C.card, border: `1px solid ${C.cardBorder}`, borderRadius: 8, padding: 20 }}>
        <SectionHeader
          icon={<Cpu size={15} color={C.cyan} />}
          title="Model Status & Training"
          subtitle="Train a PPO policy on the CyberDefenseEnv. The model artifact is saved locally after successful validation."
          badge={<ModelStatusBadge modelStatus={modelStatus} />}
        />

        {/* Model artifact info */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(140px, 1fr))', gap: 10, marginBottom: 16 }}>
          <StatCell label="Algorithm" value="PPO (MlpPolicy)" color={C.sky} />
          <StatCell
            label="Artifact File"
            value={<code style={{ fontSize: 11 }}>{status?.model_details?.file ?? 'ppo_defense.zip'}</code>}
          />
          <StatCell
            label="Size on Disk"
            value={
              loadingStatus ? '…' :
              status?.model_details ? `${status.model_details.size_kb} KB` : '—'
            }
            color={status?.model_details ? C.green : C.muted}
          />
          <StatCell
            label="Last Trained"
            value={
              metaCompletedAt
                ? new Date(metaCompletedAt).toLocaleString()
                : status?.model_details?.last_modified
                  ? new Date(status.model_details.last_modified).toLocaleString()
                  : '—'
            }
            color={C.dimText}
          />
        </div>

        {/* Training configuration */}
        <div
          style={{
            background: C.row,
            border: `1px solid ${C.cardBorder}`,
            borderRadius: 6,
            padding: '12px 14px',
            marginBottom: 14,
          }}
        >
          <div style={{ fontSize: 11, fontWeight: 700, color: C.dimText, textTransform: 'uppercase', marginBottom: 10 }}>
            Training Configuration
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 16, alignItems: 'flex-end' }}>
            <label style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
              <span style={{ fontSize: 10, color: C.muted }}>Total Timesteps</span>
              <input
                type="number"
                min={200}
                max={500000}
                step={1000}
                value={timesteps}
                disabled={modelStatus === 'training'}
                onChange={(e) => setTimesteps(Math.max(200, parseInt(e.target.value) || 5000))}
                style={{
                  background: '#0a0f1a',
                  border: `1px solid ${C.cardBorder}`,
                  borderRadius: 5,
                  color: C.text,
                  fontSize: 13,
                  fontWeight: 600,
                  padding: '6px 10px',
                  width: 130,
                  outline: 'none',
                }}
              />
            </label>
            <label style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
              <span style={{ fontSize: 10, color: C.muted }}>Random Seed</span>
              <input
                type="number"
                min={0}
                max={99999}
                value={seed}
                disabled={modelStatus === 'training'}
                onChange={(e) => setSeed(Math.max(0, parseInt(e.target.value) || 42))}
                style={{
                  background: '#0a0f1a',
                  border: `1px solid ${C.cardBorder}`,
                  borderRadius: 5,
                  color: C.text,
                  fontSize: 13,
                  fontWeight: 600,
                  padding: '6px 10px',
                  width: 100,
                  outline: 'none',
                }}
              />
            </label>
            <div style={{ fontSize: 10, color: C.muted, maxWidth: 280, lineHeight: 1.5, alignSelf: 'center' }}>
              <strong style={{ color: C.dimText }}>Note:</strong> Training runs synchronously on the backend ({timesteps.toLocaleString()} steps ≈ {Math.max(5, Math.round(timesteps / 300))}–{Math.round(timesteps / 100)}s). Keep tab open until complete.
            </div>
          </div>
        </div>

        {/* Action buttons */}
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <button
            onClick={handleTrain}
            disabled={modelStatus === 'training'}
            style={{
              background: modelStatus === 'training' ? '#0a3d2a' : C.green,
              color: '#070a12',
              border: 'none',
              borderRadius: 6,
              padding: '9px 18px',
              fontSize: 12,
              fontWeight: 700,
              cursor: modelStatus === 'training' ? 'not-allowed' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: 7,
              opacity: modelStatus === 'training' ? 0.8 : 1,
            }}
          >
            {modelStatus === 'training'
              ? <Activity size={13} />
              : <Play size={13} fill="#070a12" />}
            <span>{modelStatus === 'training' ? `Training PPO (${timesteps.toLocaleString()} steps)…` : 'Train PPO Agent'}</span>
          </button>

          <button
            onClick={fetchStatus}
            disabled={loadingStatus}
            style={{
              background: C.row,
              border: `1px solid ${C.cardBorder}`,
              color: C.dimText,
              borderRadius: 6,
              padding: '9px 14px',
              fontSize: 12,
              fontWeight: 600,
              cursor: loadingStatus ? 'not-allowed' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: 6,
            }}
          >
            <RotateCcw size={12} />
            Refresh Status
          </button>
        </div>

        {/* Training error */}
        {trainingError && (
          <div
            style={{
              marginTop: 14,
              background: C.redDim,
              border: `1px solid ${C.redBorder}`,
              borderRadius: 6,
              padding: '10px 14px',
              fontSize: 12,
              color: '#f87171',
              display: 'flex',
              alignItems: 'flex-start',
              gap: 8,
            }}
          >
            <AlertTriangle size={14} style={{ marginTop: 1, flexShrink: 0 }} />
            <div>
              <strong>Training Failed:</strong> {trainingError}
            </div>
          </div>
        )}
      </div>

      {/* ── TRAINING PROGRESS & METADATA (shown after training) ───────────── */}
      {(trainingResult || (modelStatus === 'trained' && metaTimesteps)) && (
        <div style={{ background: C.card, border: `1px solid ${C.cardBorder}`, borderRadius: 8, padding: 20 }}>
          <SectionHeader
            icon={<Activity size={15} color={C.green} />}
            title="Training Metrics"
            subtitle="Statistics recorded by the TrainingProgressCallback during the last training run. Distinct from evaluation metrics."
          />
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(140px, 1fr))', gap: 10, marginBottom: 14 }}>
            <StatCell label="Total Timesteps" value={metaTimesteps?.toLocaleString() ?? '—'} color={C.sky} />
            <StatCell label="Seed" value={metaSeed ?? '—'} color={C.dimText} />
            <StatCell label="Duration" value={metaDuration !== undefined ? `${metaDuration}s` : '—'} color={C.dimText} />
            <StatCell
              label="Training Episodes"
              value={trainingProgress ? (trainingProgress.total_episodes as number) : '—'}
              color={C.dimText}
            />
            <StatCell
              label="Mean Ep Reward (train)"
              value={trainingProgress ? (trainingProgress.mean_episode_reward as number).toFixed(2) : '—'}
              color={C.green}
            />
            <StatCell
              label="Recent 20 Mean Reward"
              value={trainingProgress ? (trainingProgress.recent_20_mean_reward as number).toFixed(2) : '—'}
              color={C.cyan}
            />
            <StatCell
              label="Mean Ep Length"
              value={trainingProgress ? (trainingProgress.mean_episode_length as number).toFixed(1) : '—'}
              color={C.dimText}
            />
            <StatCell
              label="Data Protection Rate (train)"
              value={
                trainingProgress
                  ? `${((trainingProgress.data_protection_success_rate as number) * 100).toFixed(1)}%`
                  : '—'
              }
              color={C.yellow}
            />
          </div>

          {/* Hyperparameters */}
          {metaHyperparams && (
            <div style={{ fontSize: 11, color: C.muted, display: 'flex', gap: 16, flexWrap: 'wrap' }}>
              <span>lr: <code style={{ color: C.dimText }}>{String(metaHyperparams.learning_rate)}</code></span>
              <span>γ: <code style={{ color: C.dimText }}>{String(metaHyperparams.gamma)}</code></span>
              <span>n_steps: <code style={{ color: C.dimText }}>{String(metaHyperparams.n_steps)}</code></span>
              <span>batch: <code style={{ color: C.dimText }}>{String(metaHyperparams.batch_size)}</code></span>
            </div>
          )}

          <div style={{ marginTop: 10, fontSize: 10, color: C.muted, lineHeight: 1.5 }}>
            ⚠️ Training metrics are computed <em>during</em> learning (with exploration). They differ from evaluation metrics which are computed <em>after</em> training with <code>deterministic=True</code>.
          </div>
        </div>
      )}

      {/* ── EVALUATE BASELINES ─────────────────────────────────────────────── */}
      <div style={{ background: C.card, border: `1px solid ${C.cardBorder}`, borderRadius: 8, padding: 20 }}>
        <SectionHeader
          icon={<BarChart2 size={15} color={C.purple} />}
          title="Comparative Evaluation"
          subtitle="Evaluate all three defenders over identical seeded episodes. Evaluation seeds are separated from training seeds (base 90,000+)."
          badge={
            phase4Report
              ? (
                <span style={{ fontSize: 10, color: C.muted }}>
                  <Clock size={10} style={{ display: 'inline', marginRight: 3 }} />
                  {new Date(phase4Report.started_at).toLocaleString()}
                </span>
              )
              : undefined
          }
        />

        {/* Eval config row */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: 16, alignItems: 'flex-end', marginBottom: 14 }}>
          <label style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
            <span style={{ fontSize: 10, color: C.muted }}>Episodes per Defender</span>
            <input
              type="number"
              min={10}
              max={500}
              step={10}
              value={evalEpisodes}
              disabled={evaluating}
              onChange={(e) => setEvalEpisodes(Math.max(10, parseInt(e.target.value) || 100))}
              style={{
                background: '#0a0f1a',
                border: `1px solid ${C.cardBorder}`,
                borderRadius: 5,
                color: C.text,
                fontSize: 13,
                fontWeight: 600,
                padding: '6px 10px',
                width: 100,
                outline: 'none',
              }}
            />
          </label>

          <button
            onClick={handleEvaluate}
            disabled={evaluating}
            style={{
              background: evaluating ? '#1e1535' : '#6d28d9',
              color: '#f8fafc',
              border: 'none',
              borderRadius: 6,
              padding: '9px 18px',
              fontSize: 12,
              fontWeight: 700,
              cursor: evaluating ? 'not-allowed' : 'pointer',
              display: 'flex',
              alignItems: 'center',
              gap: 7,
              opacity: evaluating ? 0.75 : 1,
            }}
          >
            {evaluating ? <Activity size={13} /> : <BarChart2 size={13} />}
            <span>{evaluating ? `Evaluating (${evalEpisodes} episodes × 3 defenders)…` : 'Evaluate Baselines'}</span>
          </button>

          {phase4Report && !evaluating && (
            <div style={{ fontSize: 11, color: C.muted, display: 'flex', gap: 10, alignItems: 'center', flexWrap: 'wrap' }}>
              <span>
                {phase4Report.evaluation_config.n_episodes_per_defender} ep/defender ·
                seeds {phase4Report.evaluation_config.seed_range} ·
                {phase4Report.duration_seconds}s
              </span>
              {phase4Report.id && (
                <span style={{ fontFamily: 'monospace', fontSize: 10, background: '#1c2638', padding: '2px 6px', borderRadius: 4, color: C.sky }}>
                  ID: {phase4Report.id.slice(0, 8)}
                </span>
              )}
            </div>
          )}

          {savedEvaluations.length > 1 && !evaluating && (
            <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: 6 }}>
              <span style={{ fontSize: 10, color: C.muted }}>Saved Runs:</span>
              <select
                value={phase4Report?.id ?? ''}
                onChange={(e) => handleLoadEvaluation(e.target.value)}
                style={{
                  background: '#0a0f1a',
                  border: `1px solid ${C.cardBorder}`,
                  borderRadius: 4,
                  color: C.dimText,
                  fontSize: 11,
                  padding: '5px 8px',
                  outline: 'none',
                }}
              >
                {savedEvaluations.map((ev) => (
                  <option key={ev.id} value={ev.id}>
                    {new Date(ev.started_at).toLocaleString()} ({ev.n_episodes} ep)
                  </option>
                ))}
              </select>
            </div>
          )}
        </div>

        {/* Eval success notice */}
        {evalNotice && !evalError && (
          <div style={{ marginBottom: 14, background: C.greenDim, border: `1px solid ${C.greenBorder}`, borderRadius: 6, padding: '9px 14px', fontSize: 12, color: '#34d399', display: 'flex', alignItems: 'center', gap: 8 }}>
            <CheckCircle2 size={14} /> {evalNotice}
          </div>
        )}

        {/* Eval error */}
        {evalError && (
          <div style={{ marginBottom: 14, background: C.redDim, border: `1px solid ${C.redBorder}`, borderRadius: 6, padding: '9px 14px', fontSize: 12, color: '#f87171', display: 'flex', alignItems: 'flex-start', gap: 8 }}>
            <AlertTriangle size={14} style={{ marginTop: 1, flexShrink: 0 }} />
            <div><strong>Evaluation Failed:</strong> {evalError}</div>
          </div>
        )}

        {/* PPO not loaded warning */}
        {phase4Report && !phase4Report.rl_model_loaded && (
          <div style={{ marginBottom: 14, background: C.yellowDim, border: `1px solid ${C.yellowBorder}`, borderRadius: 6, padding: '9px 14px', fontSize: 12, color: C.yellow, display: 'flex', alignItems: 'flex-start', gap: 8 }}>
            <AlertTriangle size={14} style={{ marginTop: 1, flexShrink: 0 }} />
            <div>
              PPO model artifact not found or failed to load — PPO column shows no data.
              {phase4Report.rl_error && <span> Backend: <em>{phase4Report.rl_error}</em></span>}
              {' '}Train the agent first to include PPO in the comparison.
            </div>
          </div>
        )}

        {/* ── Comparison Table ─────────────────────────────────────────────── */}
        {phase4Report && (
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: 12 }}>
              <thead>
                <tr style={{ background: C.row, borderBottom: `1px solid ${C.cardBorder}` }}>
                  {[
                    { label: 'Defender', w: '14%' },
                    { label: 'Policy Type', w: '14%' },
                    { label: <>Mean Reward<MetricInfo text="Mean cumulative reward per episode (higher = better)" /></>, w: '10%' },
                    { label: <>Reward Std<MetricInfo text="Standard deviation of per-episode reward" /></>, w: '8%' },
                    { label: <>Containment Rate<MetricInfo text="Episodes where ≥1 attack was blocked / total episodes" /></>, w: '10%' },
                    { label: <>Breach Rate<MetricInfo text="Episodes with critical DB exfiltration / total episodes (lower = better)" /></>, w: '9%' },
                    { label: <>Detection Rate<MetricInfo text="Total attacks blocked / total threats generated" /></>, w: '10%' },
                    { label: <>FP Rate<MetricInfo text="False isolations / total non-passive interventions (lower = better)" /></>, w: '8%' },
                    { label: <>Avg Steps<MetricInfo text="Mean episode length in steps" /></>, w: '8%' },
                    { label: <>Latency (ms)<MetricInfo text="Mean per-step agent.predict() wall-clock time (ms)" /></>, w: '9%' },
                  ].map((col, i) => (
                    <th
                      key={i}
                      style={{
                        padding: '10px 12px',
                        color: C.muted,
                        fontSize: 10,
                        textTransform: 'uppercase',
                        fontWeight: 700,
                        textAlign: i < 2 ? 'left' : 'right',
                        width: col.w,
                        whiteSpace: 'nowrap',
                      }}
                    >
                      {col.label}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {compareRows.map((row, i) => {
                  const isRL = row.defender.includes('PPO');
                  const isRandom = row.defender.includes('Random');
                  const rowBg = isRL ? '#0b192e18' : 'transparent';
                  const nameColor = isRL ? C.green : isRandom ? C.muted : C.sky;
                  const hasData = !isRL || phase4Report.rl_model_loaded;

                  const cells: { value: string; color?: string }[] = hasData
                    ? [
                        { value: num2(row.mean_episode_reward), color: (row.mean_episode_reward ?? 0) >= 0 ? C.green : C.red },
                        { value: `±${num2(row.std_episode_reward)}` },
                        { value: pct(row.attack_containment_rate), color: C.cyan },
                        { value: pct(row.critical_asset_breach_rate), color: (row.critical_asset_breach_rate ?? 0) > 0.5 ? C.red : C.dimText },
                        { value: pct(row.attack_detection_rate), color: C.green },
                        { value: pct(row.false_positive_rate), color: (row.false_positive_rate ?? 0) > 0.3 ? C.red : C.dimText },
                        { value: num2(row.avg_actions_per_episode) },
                        { value: num2(row.mean_inference_latency_ms), color: C.yellow },
                      ]
                    : Array(8).fill({ value: 'No model' });

                  return (
                    <tr key={i} style={{ borderBottom: `1px solid #141b2a`, background: rowBg }}>
                      <td style={{ padding: '11px 12px', fontWeight: 700, color: nameColor }}>{row.defender}</td>
                      <td style={{ padding: '11px 12px', color: C.dimText, fontSize: 11 }}>{row.policy_type}</td>
                      {cells.map((c, ci) => (
                        <td key={ci} style={{ padding: '11px 12px', textAlign: 'right', fontWeight: 600, color: c.color ?? C.dimText }}>
                          {c.value}
                        </td>
                      ))}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        {!phase4Report && !evaluating && (
          <div style={{ textAlign: 'center', padding: '32px 0', color: C.muted, fontSize: 13 }}>
            Click <strong style={{ color: C.text }}>Evaluate Baselines</strong> to run a fair head-to-head comparison.
          </div>
        )}

        {evaluating && (
          <div style={{ textAlign: 'center', padding: '32px 0', color: C.dimText, fontSize: 13 }}>
            <Activity size={18} style={{ display: 'inline', marginRight: 8, verticalAlign: 'middle' }} />
            Running {evalEpisodes} episodes per defender against identical seeded scenarios…
          </div>
        )}
      </div>

      {/* ── EVALUATION CHARTS ──────────────────────────────────────────────── */}
      {phase4Report && phase4Report.comparison_table.length > 0 && (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: 16 }}>
          {/* Chart: Mean Episode Reward */}
          <div style={{ background: C.card, border: `1px solid ${C.cardBorder}`, borderRadius: 8, padding: 16 }}>
            <div style={{ fontSize: 12, fontWeight: 700, color: C.text, marginBottom: 10 }}>
              Mean Episode Reward
              <MetricInfo text="Higher is better. Training rewards (with exploration) differ from these evaluation rewards." />
            </div>
            <BarChart
              items={chartItems('mean_episode_reward')}
              maxValue={Math.max(...defenderKeys.map(k => Math.abs(getDefenderMetrics(k)?.mean_episode_reward ?? 0)), 1)}
            />
          </div>

          {/* Chart: Attack Containment Rate */}
          <div style={{ background: C.card, border: `1px solid ${C.cardBorder}`, borderRadius: 8, padding: 16 }}>
            <div style={{ fontSize: 12, fontWeight: 700, color: C.text, marginBottom: 10 }}>
              Attack Containment Rate
              <MetricInfo text="Fraction of episodes where at least one attack was blocked." />
            </div>
            <BarChart items={chartItems('attack_containment_rate')} maxValue={1} unit="%" />
          </div>

          {/* Chart: Critical Asset Breach Rate */}
          <div style={{ background: C.card, border: `1px solid ${C.cardBorder}`, borderRadius: 8, padding: 16 }}>
            <div style={{ fontSize: 12, fontWeight: 700, color: C.text, marginBottom: 10 }}>
              Critical Asset Breach Rate
              <MetricInfo text="Fraction of episodes with database exfiltration. Lower is better." />
            </div>
            <BarChart
              items={chartItems('critical_asset_breach_rate').map(i => ({ ...i, color: C.red }))}
              maxValue={1}
              unit="%"
            />
          </div>

          {/* Chart: Attack Detection Rate */}
          <div style={{ background: C.card, border: `1px solid ${C.cardBorder}`, borderRadius: 8, padding: 16 }}>
            <div style={{ fontSize: 12, fontWeight: 700, color: C.text, marginBottom: 10 }}>
              Attack Detection Rate
              <MetricInfo text="Total attacks blocked / total threats generated across all episodes." />
            </div>
            <BarChart items={chartItems('attack_detection_rate')} maxValue={1} unit="%" />
          </div>

          {/* Chart: False Positive Rate */}
          <div style={{ background: C.card, border: `1px solid ${C.cardBorder}`, borderRadius: 8, padding: 16 }}>
            <div style={{ fontSize: 12, fontWeight: 700, color: C.text, marginBottom: 10 }}>
              False Positive Rate
              <MetricInfo text="False isolations / total non-passive interventions. Lower is better." />
            </div>
            <BarChart
              items={chartItems('false_positive_rate').map(i => ({ ...i, color: C.orange }))}
              maxValue={1}
              unit="%"
            />
          </div>

          {/* Chart: Inference Latency */}
          <div style={{ background: C.card, border: `1px solid ${C.cardBorder}`, borderRadius: 8, padding: 16 }}>
            <div style={{ fontSize: 12, fontWeight: 700, color: C.text, marginBottom: 10 }}>
              Mean Inference Latency
              <MetricInfo text="Mean wall-clock time (ms) spent inside agent.predict() per step. Excludes environment step time." />
            </div>
            <BarChart
              items={chartItems('mean_inference_latency_ms').map(i => ({ ...i, color: C.yellow }))}
              unit=" ms"
            />
          </div>
        </div>
      )}

      {/* ── ENV SPECIFICATION (collapsible) ───────────────────────────────── */}
      <div style={{ background: C.card, border: `1px solid ${C.cardBorder}`, borderRadius: 8 }}>
        <button
          onClick={() => setShowEnvSpec(!showEnvSpec)}
          style={{
            width: '100%',
            background: 'none',
            border: 'none',
            cursor: 'pointer',
            padding: '14px 20px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
          }}
        >
          <div style={{ fontSize: 13, fontWeight: 700, color: C.text, display: 'flex', alignItems: 'center', gap: 7 }}>
            <FileCode size={15} color={C.sky} />
            Formal Environment MDP Specification
          </div>
          {showEnvSpec ? <ChevronUp size={15} color={C.muted} /> : <ChevronDown size={15} color={C.muted} />}
        </button>

        {showEnvSpec && (
          <div style={{ padding: '0 20px 18px', display: 'flex', flexDirection: 'column', gap: 10, fontSize: 11 }}>
            <div>
              <div style={{ color: C.muted, textTransform: 'uppercase', fontSize: 10, fontWeight: 700 }}>
                Observation Space: Box(11,) in [0.0, 1.0]
              </div>
              <div style={{ color: '#cbd5e1', marginTop: 3, lineHeight: 1.6 }}>
                Indices 0–8: Normalized security state of 9 network nodes (0.0 clean → 0.25 suspicious → 0.5 compromised → 0.75 isolated → 1.0 honeypot hit).<br />
                Index 9: Honeypot triggered flag (0.0 or 1.0). Index 10: Normalized attack phase (0.25 → 1.0).
              </div>
            </div>
            <div>
              <div style={{ color: C.muted, textTransform: 'uppercase', fontSize: 10, fontWeight: 700 }}>
                Action Space: Discrete(6)
              </div>
              <div style={{ color: C.dimText, marginTop: 3, lineHeight: 1.6 }}>
                0: Passive Monitor · 1: Isolate Workstation · 2: Freeze Identity Session · 3: Isolate App Server · 4: Lockdown Database · 5: Block Firewall
              </div>
            </div>
            <div>
              <div style={{ color: C.muted, textTransform: 'uppercase', fontSize: 10, fontWeight: 700 }}>
                Reward Function
              </div>
              <div style={{ color: C.dimText, marginTop: 3, lineHeight: 1.6 }}>
                +8.0 containment · +5.0 honeypot early-warning · −2.0 false positive · −10.0 database breach step penalty ·
                −0.2 step cost · +15.0 mission success bonus · −15.0 mission failure penalty
              </div>
            </div>
            <div>
              <div style={{ color: C.muted, textTransform: 'uppercase', fontSize: 10, fontWeight: 700 }}>Storage Notes</div>
              <div style={{ color: C.dimText, marginTop: 3, lineHeight: 1.6 }}>
                Artifacts saved to <code style={{ color: C.dimText }}>backend/rl/models/</code> via atomic swap. Ephemeral cloud hosts (Render free tier) may lose the file on container restart unless a persistent volume is attached.
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
