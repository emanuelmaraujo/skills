import { useState } from 'react';
import { BUCKET_SERIES, type Severity } from '../data/incidents';

interface LatencySparklineProps {
  activeSeverity: Severity | 'all';
  onSelectSeverity: (sev: Severity | 'all') => void;
}

export function LatencySparkline({ activeSeverity, onSelectSeverity }: LatencySparklineProps) {
  const [hovered, setHovered] = useState<number | null>(null);
  const maxVal = Math.max(...BUCKET_SERIES.map((d) => d.value));

  return (
    <div className="viz-card">
      <div className="viz-head">
        <div>
          <span className="viz-label">Pressão por hora (clique para filtrar severidade)</span>
          <strong className="viz-reading">
            {hovered !== null
              ? `${BUCKET_SERIES[hovered].label} · índice ${BUCKET_SERIES[hovered].value} (${BUCKET_SERIES[hovered].severity})`
              : 'Pico 11h · índice 88 (crítico)'}
          </strong>
        </div>
        {activeSeverity !== 'all' && (
          <button type="button" className="text-reset" onClick={() => onSelectSeverity('all')}>
            Limpar filtro
          </button>
        )}
      </div>

      <div className="viz-bars" role="group" aria-label="Distribuição horária clicável">
        {BUCKET_SERIES.map((bar, idx) => {
          const pct = Math.max(12, Math.round((bar.value / maxVal) * 100));
          const dimmed = activeSeverity !== 'all' && activeSeverity !== bar.severity;
          return (
            <button
              key={bar.label}
              type="button"
              className={`viz-bar-col ${dimmed ? 'is-dimmed' : ''}`}
              onMouseEnter={() => setHovered(idx)}
              onMouseLeave={() => setHovered(null)}
              onClick={() => onSelectSeverity(activeSeverity === bar.severity ? 'all' : bar.severity)}
              aria-label={`${bar.label}: índice ${bar.value}, severidade ${bar.severity}`}
            >
              <span className="viz-bar-track">
                <span className={`viz-bar-fill sev-${bar.severity}`} style={{ height: `${pct}%` }} />
              </span>
              <span className="viz-bar-lbl">{bar.label}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
