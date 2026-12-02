import { useState } from 'react';

interface StageInfo {
  id: string;
  step: string;
  title: string;
  sla: string;
  summary: string;
  critical?: boolean;
}

const STAGES: StageInfo[] = [
  {
    id: 'psp',
    step: '01 · Entrada',
    title: 'Captura PSP & Webhook',
    sla: 'p95 18 ms',
    summary: 'Validação de assinatura HMAC, chave de idempotência e normalização PIX/TED/CIP.',
  },
  {
    id: 'risk',
    step: '02 · Scoring',
    title: 'Motor Antifraude & Regras',
    sla: 'p95 42 ms',
    summary: 'Cruza histórico de 14 meses, alteração recente de domicílio bancário e desvio de volume.',
  },
  {
    id: 'treasury',
    step: '03 · Decisão',
    title: 'Alçada Tesouraria (Pulso)',
    sla: 'Fila ativa · 2 pend.',
    summary: 'Aprovação automática abaixo do limiar de risco; triagem humana acima de 50 pts.',
    critical: true,
  },
  {
    id: 'bacen',
    step: '04 · Compensação',
    title: 'Liquidação SPI / STR / CIP',
    sla: 'p95 140 ms',
    summary: 'Envio final ao arranjo de pagamento com recibo imutável e conciliação contábil.',
  },
];

export function FlowDiagram() {
  const [selectedId, setSelectedId] = useState<string>('treasury');
  const active = STAGES.find((s) => s.id === selectedId) ?? STAGES[2];

  return (
    <section className="flow-page" aria-label="Arquitetura adaptativa de liquidação">
      <div>
        <h2 style={{ margin: '0 0 6px', fontSize: 18, letterSpacing: '-0.015em' }}>
          Fluxo de Liquidação — Desktop Ortogonal &amp; Reflow Vertical Mobile
        </h2>
        <p style={{ margin: 0, color: 'var(--ink-secondary)', fontSize: 13.5, maxWidth: '66ch' }}>
          <strong>Conclusão:</strong> 94% das ordens liquidam em menos de 200 ms sem intervenção; apenas desvios acima de 50 pontos entram na fila manual do Pulso. No mobile, o diagrama reorganiza em fases verticais clicáveis em vez de impor rolagem horizontal de 920 px.
        </p>
      </div>

      {/* Desktop Orthogonal SVG Topology (>= 768px) */}
      <div className="flow-card flow-desktop">
        <svg viewBox="0 0 980 230" width="100%" role="img" aria-labelledby="flow-title flow-desc">
          <title id="flow-title">Arquitetura de liquidação Pulso em 4 estágios</title>
          <desc id="flow-desc">Diagrama ortogonal conectando Captura PSP, Motor Antifraude, Alçada Tesouraria e Compensação BACEN com retorno de revisão.</desc>
          <defs>
            <marker id="arr-ok" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
              <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="var(--ok)" />
            </marker>
            <marker id="arr-warn" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
              <path d="M 1 1.5 L 8.5 5 L 1 8.5 z" fill="var(--warn)" />
            </marker>
          </defs>

          {/* Edges first */}
          <g fill="none">
            <path d="M 218 86 L 268 86" stroke="var(--ok)" strokeWidth="1.8" markerEnd="url(#arr-ok)" />
            <path d="M 466 86 L 516 86" stroke="var(--warn)" strokeWidth="2" markerEnd="url(#arr-warn)" />
            <path d="M 714 86 L 764 86" stroke="var(--ok)" strokeWidth="1.8" markerEnd="url(#arr-ok)" />
            {/* Fast-path bypass above Treasury for low-risk settlements */}
            <path d="M 367 42 L 367 20 Q 367 14 373 14 L 856 14 Q 862 14 862 20 L 862 42" stroke="var(--ok)" strokeWidth="1.5" strokeDasharray="5 4" markerEnd="url(#arr-ok)" />
            <rect x="498" y="4" width="240" height="19" rx="3" fill="var(--bg-subtle)" />
            <text x="618" y="17" textAnchor="middle" fontFamily="IBM Plex Mono, monospace" fontSize="10.5" fill="var(--ok)">risco ≤ 50 · auto-liquidação (94%)</text>

            {/* Feedback loop below for held orders */}
            <path d="M 615 130 L 615 186 Q 615 192 609 192 L 373 192 Q 367 192 367 186 L 367 130" stroke="var(--warn)" strokeWidth="1.5" strokeDasharray="4 4" markerEnd="url(#arr-warn)" />
            <rect x="400" y="182" width="182" height="20" rx="3" fill="var(--bg-subtle)" />
            <text x="491" y="196" textAnchor="middle" fontFamily="IBM Plex Mono, monospace" fontSize="10.5" fill="var(--warn)">retido · recalibra regra</text>
          </g>

          {/* Nodes second */}
          {STAGES.map((stage, idx) => {
            const x = 20 + idx * 248;
            const isSel = stage.id === selectedId;
            return (
              <g key={stage.id} onClick={() => setSelectedId(stage.id)} style={{ cursor: 'pointer' }}>
                <rect
                  x={x}
                  y={42}
                  width={198}
                  height={88}
                  rx={8}
                  fill="var(--bg-canvas)"
                  stroke={stage.critical ? 'var(--warn)' : isSel ? 'var(--ok)' : 'var(--border-strong)'}
                  strokeWidth={isSel || stage.critical ? 2 : 1.2}
                />
                <text x={x + 14} y={64} fontFamily="IBM Plex Mono, monospace" fontSize="10" fill={stage.critical ? 'var(--warn)' : 'var(--ink-muted)'}>
                  {stage.step.toUpperCase()}
                </text>
                <text x={x + 14} y={86} fontFamily="Inter, sans-serif" fontSize="13" fontWeight="600" fill="var(--ink)">
                  {stage.title}
                </text>
                <text x={x + 14} y={112} fontFamily="IBM Plex Mono, monospace" fontSize="10.5" fill="var(--ink-secondary)">
                  {stage.sla}
                </text>
              </g>
            );
          })}
        </svg>

        <div style={{ marginTop: 14, paddingTop: 14, borderTop: '1px solid var(--border)', display: 'flex', justifyContent: 'space-between', gap: 16, flexWrap: 'wrap' }}>
          <div>
            <span style={{ fontFamily: 'var(--font-mono)', fontSize: 10.5, color: 'var(--ink-muted)' }}>ESTÁGIO SELECIONADO · {active.step}</span>
            <p style={{ margin: '4px 0 0', fontSize: 13.5 }}>{active.summary}</p>
          </div>
          <span style={{ fontFamily: 'var(--font-mono)', fontSize: 12, color: 'var(--ok)', alignSelf: 'center' }}>{active.sla}</span>
        </div>
      </div>

      {/* Genuine Mobile Vertical Phase Explorer (< 768px — ZERO horizontal SVG scrolling) */}
      <div className="flow-mobile" aria-label="Fases de liquidação em fluxo vertical mobile">
        {STAGES.map((stage, idx) => (
          <div key={stage.id}>
            <article className={`flow-phase-card ${stage.critical ? 'critical' : ''}`}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: 10.5, color: stage.critical ? 'var(--warn)' : 'var(--ink-muted)' }}>
                  {stage.step.toUpperCase()}
                </span>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: 11, fontWeight: 600 }}>{stage.sla}</span>
              </div>
              <strong style={{ fontSize: 14.5 }}>{stage.title}</strong>
              <p style={{ margin: 0, fontSize: 13, color: 'var(--ink-secondary)' }}>{stage.summary}</p>
            </article>
            {idx < STAGES.length - 1 && (
              <div className="flow-arrow-down" aria-hidden="true">
                {idx === 1 ? '↓ risco > 50 · triagem manual (ou auto-liquidação ≤ 50)' : '↓'}
              </div>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}
