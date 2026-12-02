import { useRef, useState } from 'react';
import type { Severity } from '../data/incidents';
import { CloseIcon } from './Icons';

interface MobileFilterSheetProps {
  open: boolean;
  severity: Severity | 'all';
  onChangeSeverity: (s: Severity | 'all') => void;
  onClose: () => void;
}

function rubberband(overshoot: number, dim = 240, c = 0.55) {
  return (overshoot * dim * c) / (dim + c * Math.abs(overshoot));
}

function project(vPxPerSec: number, decel = 0.996) {
  return (vPxPerSec / 1000) * decel / (1 - decel);
}

export function MobileFilterSheet({ open, severity, onChangeSeverity, onClose }: MobileFilterSheetProps) {
  const [dragY, setDragY] = useState(0);
  const [swiping, setSwiping] = useState(false);
  const startYRef = useRef(0);
  const historyRef = useRef<{ y: number; t: number }[]>([]);

  if (!open) return null;

  function onPointerDown(e: React.PointerEvent<HTMLDivElement>) {
    e.currentTarget.setPointerCapture(e.pointerId);
    setSwiping(true);
    startYRef.current = e.clientY;
    historyRef.current = [{ y: e.clientY, t: performance.now() }];
  }

  function onPointerMove(e: React.PointerEvent<HTMLDivElement>) {
    if (!swiping) return;
    const raw = e.clientY - startYRef.current;
    // Rubber-band when pulled upward past 0; 1:1 tracking downward
    const next = raw < 0 ? rubberband(raw) : raw;
    setDragY(next);
    historyRef.current.push({ y: e.clientY, t: performance.now() });
    if (historyRef.current.length > 5) historyRef.current.shift();
  }

  function onPointerUp() {
    if (!swiping) return;
    setSwiping(false);
    let vy = 0;
    const h = historyRef.current;
    if (h.length >= 2) {
      const dt = Math.max(8, h[h.length - 1].t - h[0].t);
      vy = ((h[h.length - 1].y - h[0].y) / dt) * 1000;
    }
    const projected = dragY + project(vy);
    setDragY(0);
    if (projected > 110 || dragY > 110) {
      onClose();
    }
  }

  const backdropAlpha = Math.max(0.08, 0.45 * (1 - Math.max(0, dragY) / 300));
  const options: { id: Severity | 'all'; label: string }[] = [
    { id: 'all', label: 'Todas as severidades' },
    { id: 'critical', label: 'Crítico (SLA em risco)' },
    { id: 'degraded', label: 'Degradado (observação)' },
    { id: 'healthy', label: 'Nominal (saudável)' },
  ];

  return (
    <div className="sheet-backdrop" style={{ backgroundColor: `rgba(10, 12, 16, ${backdropAlpha.toFixed(2)})` }} onClick={onClose}>
      <div
        className={`mobile-sheet ${swiping ? 'is-swiping' : ''}`}
        role="dialog"
        aria-modal="true"
        aria-label="Filtros operacionais"
        style={{ transform: `translate3d(0, ${dragY.toFixed(1)}px, 0)` }}
        onClick={(e) => e.stopPropagation()}
        onPointerDown={onPointerDown}
        onPointerMove={onPointerMove}
        onPointerUp={onPointerUp}
        onPointerCancel={onPointerUp}
      >
        <div className="sheet-handle" aria-hidden="true" />
        <div className="sheet-header">
          <strong>Filtrar fila</strong>
          <button type="button" className="icon-btn" aria-label="Fechar filtros" onClick={onClose}>
            <CloseIcon />
          </button>
        </div>
        <div className="sheet-options">
          {options.map((opt) => (
            <button
              key={opt.id}
              type="button"
              className={`sheet-opt ${severity === opt.id ? 'is-selected' : ''}`}
              onClick={() => {
                onChangeSeverity(opt.id);
                onClose();
              }}
            >
              <span>{opt.label}</span>
              {severity === opt.id && <span className="sheet-dot" aria-hidden="true" />}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
