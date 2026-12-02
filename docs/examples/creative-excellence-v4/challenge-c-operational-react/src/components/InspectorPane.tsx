import { formatBRL, type SettlementItem } from '../data/settlements';

interface Props {
  item: SettlementItem;
  onApprove: (id: string) => void;
  onHold: (id: string) => void;
  onCloseMobile?: () => void;
}

const STATUS_LABEL: Record<SettlementItem['status'], string> = {
  review: 'Em revisão',
  approved: 'Aprovado',
  held: 'Retido',
};

export function InspectorContent({ item, onApprove, onHold, onCloseMobile }: Props) {
  return (
    <>
      <div>
        <div className="insp-head">
          <div style={{ minWidth: 0 }}>
            <span className="insp-id">{item.id} · {item.rail}</span>
            <h2 className="insp-title">{item.merchant}</h2>
          </div>
          {onCloseMobile ? (
            <button type="button" className="m-icon-btn" onClick={onCloseMobile} aria-label="Fechar detalhes">
              Fechar
            </button>
          ) : (
            <span className={`status-badge status-${item.status}`}>{STATUS_LABEL[item.status]}</span>
          )}
        </div>

        <div className="insp-amount">{formatBRL(item.amountCents)}</div>
        <p className="insp-note">{item.note}</p>

        <div className="kv-grid">
          <div className="kv-item">
            <span>Score de Risco</span>
            <strong style={{ color: item.riskScore >= 70 ? 'var(--danger)' : item.riskScore >= 45 ? 'var(--warn)' : 'var(--ok)' }}>
              {item.riskScore} / 100
            </strong>
          </div>
          <div className="kv-item">
            <span>Latência</span>
            <strong>{item.latencyMs === null ? '—' : `${item.latencyMs} ms`}</strong>
          </div>
          <div className="kv-item">
            <span>Categoria</span>
            <strong>{item.category}</strong>
          </div>
          <div className="kv-item">
            <span>Atualizado</span>
            <strong>{item.updatedAt}</strong>
          </div>
        </div>

        <ul className="timeline" aria-label="Linha do tempo da liquidação">
          {item.steps.map((st) => (
            <li key={st.label}>
              <span className="tl-left">
                <span className={`tl-dot tl-${st.state}`} aria-hidden="true" />
                {st.label}
              </span>
              <span className="mono-quiet">{st.time}</span>
            </li>
          ))}
        </ul>
      </div>

      <div className="insp-actions">
        <button type="button" className="act-btn approve" onClick={() => onApprove(item.id)}>
          Aprovar ordem
        </button>
        <button type="button" className="act-btn hold" onClick={() => onHold(item.id)}>
          Reter p/ análise
        </button>
      </div>
    </>
  );
}
