import { useEffect, useMemo, useRef, useState } from 'react';
import {
  formatBRL,
  HOURLY_SERIES,
  INITIAL_SETTLEMENTS,
  STRESS_ITEMS,
  type SettlementItem,
  type SettlementStatus,
} from './data/settlements';
import { FlowDiagram } from './components/FlowDiagram';
import { InspectorContent } from './components/InspectorPane';

const STATUS_LABEL: Record<SettlementStatus, string> = {
  review: 'Revisão',
  approved: 'Aprovado',
  held: 'Retido',
};

export default function App() {
  const [items, setItems] = useState<SettlementItem[]>(INITIAL_SETTLEMENTS);
  const [view, setView] = useState<'queue' | 'flow'>('queue');
  const [filter, setFilter] = useState<'all' | SettlementStatus>('all');
  const [query, setQuery] = useState('');
  const [activeId, setActiveId] = useState<string>(INITIAL_SETTLEMENTS[0].id);
  const [selectedIds, setSelectedIds] = useState<string[]>([]);
  const [theme, setTheme] = useState<'light' | 'dark'>('light');
  const [stress, setStress] = useState(false);
  const [gatewayError, setGatewayError] = useState(false);
  const [mobileSheetOpen, setMobileSheetOpen] = useState(false);
  const searchRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  const allItems = useMemo(() => (stress ? [...STRESS_ITEMS, ...items] : items), [stress, items]);

  const visible = useMemo(() => {
    const q = query.trim().toLowerCase();
    return allItems.filter((it) => {
      if (filter !== 'all' && it.status !== filter) return false;
      if (q && !`${it.merchant} ${it.id} ${it.category} ${it.rail}`.toLowerCase().includes(q)) return false;
      return true;
    });
  }, [allItems, filter, query]);

  const activeItem = useMemo(
    () => visible.find((x) => x.id === activeId) ?? visible[0] ?? allItems[0],
    [visible, activeId, allItems]
  );

  const counts = useMemo(() => {
    const review = allItems.filter((x) => x.status === 'review').length;
    const approved = allItems.filter((x) => x.status === 'approved').length;
    const held = allItems.filter((x) => x.status === 'held').length;
    const totalCents = allItems.reduce((sum, x) => sum + x.amountCents, 0);
    return { review, approved, held, totalCents };
  }, [allItems]);

  function toggleSelect(id: string) {
    setSelectedIds((prev) => (prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]));
  }

  function updateStatus(ids: string[], nextStatus: SettlementStatus) {
    setItems((prev) =>
      prev.map((it) =>
        ids.includes(it.id)
          ? {
              ...it,
              status: nextStatus,
              updatedAt: 'agora',
              steps: it.steps.map((s, idx) =>
                nextStatus === 'approved'
                  ? { ...s, state: 'done', time: idx >= 2 ? 'Aprovado' : s.time }
                  : idx >= 2
                    ? { ...s, state: 'blocked', time: 'Retido' }
                    : s
              ),
            }
          : it
      )
    );
    setSelectedIds((prev) => prev.filter((id) => !ids.includes(id)));
  }

  // Fine-pointer desktop keyboard shortcuts (/, j, k, x, Esc) — never advertised on touch mobile
  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      if (view !== 'queue') return;
      const target = e.target as HTMLElement | null;
      const inInput = target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA');
      if (e.key === '/' && !inInput) {
        e.preventDefault();
        searchRef.current?.focus();
        return;
      }
      if (e.key === 'Escape') {
        if (inInput) searchRef.current?.blur();
        else setSelectedIds([]);
        setMobileSheetOpen(false);
        return;
      }
      if (inInput || visible.length === 0) return;
      const idx = visible.findIndex((x) => x.id === activeItem?.id);
      if (e.key === 'j') {
        const next = visible[Math.min(visible.length - 1, Math.max(0, idx + 1))];
        if (next) setActiveId(next.id);
      } else if (e.key === 'k') {
        const prev = visible[Math.max(0, idx - 1)];
        if (prev) setActiveId(prev.id);
      } else if (e.key === 'x' && activeItem) {
        toggleSelect(activeItem.id);
      }
    }
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [view, visible, activeItem]);

  // Sparkline polyline points
  const maxVol = Math.max(...HOURLY_SERIES.map((d) => d.volume));
  const sparkPts = HOURLY_SERIES.map((d, i) => {
    const x = 4 + (i / (HOURLY_SERIES.length - 1)) * 70;
    const y = 22 - (d.volume / maxVol) * 18;
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(' ');

  return (
    <div className={`app-shell ${view === 'flow' ? 'flow-view' : ''}`}>
      {/* Mobile-First Top Bar (<= 960px) — Clean thumb controls, zero desktop keyboard chrome */}
      <header className="mobile-topbar">
        <span className="brand-id">
          <span className="brand-mark">P</span>
          Pulso
        </span>
        <div className="mobile-nav-pills">
          <button
            type="button"
            className={`m-icon-btn ${view === 'queue' ? 'active' : ''}`}
            onClick={() => setView('queue')}
          >
            Fila ({counts.review})
          </button>
          <button
            type="button"
            className={`m-icon-btn ${view === 'flow' ? 'active' : ''}`}
            onClick={() => setView('flow')}
          >
            Fluxo
          </button>
          <button
            type="button"
            className="m-icon-btn"
            onClick={() => setTheme((t) => (t === 'light' ? 'dark' : 'light'))}
            aria-label="Alternar tema claro e escuro"
          >
            {theme === 'light' ? 'Escuro' : 'Claro'}
          </button>
        </div>
      </header>

      {/* Desktop Left Sidebar */}
      <aside className="sidebar" aria-label="Navegação da tesouraria">
        <div>
          <div className="brand-lockup">
            <span className="brand-id">
              <span className="brand-mark">P</span>
              Pulso · Tesouraria
            </span>
            <span className="env-badge">SPI OK</span>
          </div>

          <div className="nav-group">
            <span className="nav-label">Operação</span>
            <button
              type="button"
              className={`nav-btn ${view === 'queue' && filter === 'all' ? 'active' : ''}`}
              onClick={() => { setView('queue'); setFilter('all'); }}
            >
              <span>Fila de liquidação</span>
              <span className="nav-count">{allItems.length}</span>
            </button>
            <button
              type="button"
              className={`nav-btn ${view === 'queue' && filter === 'review' ? 'active' : ''}`}
              onClick={() => { setView('queue'); setFilter('review'); }}
            >
              <span>Pendentes revisão</span>
              <span className="nav-count">{counts.review}</span>
            </button>
            <button
              type="button"
              className={`nav-btn ${view === 'queue' && filter === 'held' ? 'active' : ''}`}
              onClick={() => { setView('queue'); setFilter('held'); }}
            >
              <span>Retidos p/ risco</span>
              <span className="nav-count">{counts.held}</span>
            </button>
            <button
              type="button"
              className={`nav-btn ${view === 'flow' ? 'active' : ''}`}
              onClick={() => setView('flow')}
            >
              <span>Fluxo &amp; latência</span>
              <span className="nav-count">4 nós</span>
            </button>
          </div>
        </div>

        <div className="sidebar-footer">
          <button
            type="button"
            className="tool-btn"
            aria-pressed={stress}
            onClick={() => setStress((s) => !s)}
          >
            <span>Teste break-ui</span>
            <span className="nav-count">{stress ? 'ON' : 'OFF'}</span>
          </button>
          <button
            type="button"
            className="tool-btn"
            aria-pressed={gatewayError}
            onClick={() => setGatewayError((g) => !g)}
          >
            <span>Simular falha SPI</span>
            <span className="nav-count">{gatewayError ? 'ON' : 'OFF'}</span>
          </button>
          <button
            type="button"
            className="tool-btn"
            onClick={() => setTheme((t) => (t === 'light' ? 'dark' : 'light'))}
          >
            <span>Aparência</span>
            <span className="nav-count">{theme === 'light' ? 'Claro' : 'Escuro'}</span>
          </button>
        </div>
      </aside>

      {/* Main Workspace */}
      <main className="workspace">
        <div className="top-header">
          <div className="title-block">
            <h1>{view === 'queue' ? 'Liquidação & Triagem de Risco' : 'Arquitetura de Liquidação'}</h1>
            <p className="title-sub">
              Janela operacional ativa · {counts.review} em revisão, {counts.approved} liquidadas hoje
            </p>
          </div>

          <div className="telemetry-strip" aria-label="Resumo compacto do turno">
            <div className="metric-pair">
              <span>Volume janela</span>
              <strong>{formatBRL(counts.totalCents)}</strong>
            </div>
            <div className="metric-pair">
              <span>Aprovação</span>
              <strong style={{ color: 'var(--ok)' }}>94,2%</strong>
            </div>
            <svg className="sparkline-svg" viewBox="0 0 78 26" role="img" aria-label="Tendência horária de liquidação">
              <polyline fill="none" stroke="var(--ok)" strokeWidth="1.75" strokeLinecap="round" strokeLinejoin="round" points={sparkPts} />
            </svg>
          </div>
        </div>

        {gatewayError && (
          <div className="error-banner" role="alert">
            <span>Degradação intermitente no nó CIP-Boleto (latência &gt; 900 ms). Ordens PIX seguem operando normalmente.</span>
            <button type="button" className="retry-btn" onClick={() => setGatewayError(false)}>
              Reconectar
            </button>
          </div>
        )}

        {view === 'flow' ? (
          <FlowDiagram />
        ) : (
          <>
            <div className="toolbar">
              <div className="pills" role="group" aria-label="Filtrar fila por status">
                {(
                  [
                    ['all', `Todos (${allItems.length})`],
                    ['review', `Revisão (${counts.review})`],
                    ['approved', `Aprovados (${counts.approved})`],
                    ['held', `Retidos (${counts.held})`],
                  ] as const
                ).map(([key, label]) => (
                  <button
                    key={key}
                    type="button"
                    className="pill"
                    aria-pressed={filter === key}
                    onClick={() => setFilter(key)}
                  >
                    {label}
                  </button>
                ))}
              </div>

              <div className="toolbar-right" style={{ display: 'flex', alignItems: 'center', gap: 10, flex: '0 1 auto' }}>
                <span className="kbd-hint" aria-hidden="true">
                  <span className="kbd">j</span><span className="kbd">k</span> · <span className="kbd">x</span>
                </span>
                <div className="search-wrap">
                  <input
                    ref={searchRef}
                    className="search-input"
                    type="search"
                    value={query}
                    onChange={(e) => setQuery(e.target.value)}
                    placeholder="Buscar lojista ou ID…"
                    aria-label="Buscar ordens na fila"
                  />
                  <span className="kbd-hint"><span className="kbd">/</span></span>
                </div>
              </div>
            </div>

            {visible.length === 0 ? (
              <div className="empty-state">
                <strong>Nenhuma liquidação encontrada para este filtro.</strong>
                <span>Limpe a busca ou volte para todos os status para inspecionar a fila completa.</span>
                <button
                  type="button"
                  className="act-btn"
                  style={{ padding: '0 16px' }}
                  onClick={() => { setFilter('all'); setQuery(''); }}
                >
                  Limpar filtros
                </button>
              </div>
            ) : (
              <>
                {/* Desktop Scannable Operational Table */}
                <div className="table-container">
                  <table className="queue-table">
                    <thead>
                      <tr>
                        <th style={{ width: 42 }} aria-label="Seleção" />
                        <th style={{ width: '38%' }}>Lojista / Ordem</th>
                        <th className="num" style={{ width: 152 }}>Valor</th>
                        <th style={{ width: 108 }}>Risco</th>
                        <th className="num" style={{ width: 82 }}>Latência</th>
                        <th style={{ width: 112 }}>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {visible.map((item) => {
                        const checked = selectedIds.includes(item.id);
                        const isActive = activeItem?.id === item.id;
                        const riskColor =
                          item.riskScore >= 70 ? 'var(--danger)' : item.riskScore >= 45 ? 'var(--warn)' : 'var(--ok)';
                        return (
                          <tr
                            key={item.id}
                            className={`queue-row ${isActive ? 'active' : ''}`}
                            onClick={() => setActiveId(item.id)}
                          >
                            <td onClick={(e) => e.stopPropagation()}>
                              <button
                                type="button"
                                role="checkbox"
                                aria-checked={checked}
                                aria-label={`Selecionar ${item.merchant}`}
                                className="check-btn"
                                onClick={() => toggleSelect(item.id)}
                              >
                                {checked ? '✓' : ''}
                              </button>
                            </td>
                            <td>
                              <div className="merchant-cell">
                                <span className="avatar" style={{ background: item.avatarBg }} aria-hidden="true">
                                  {item.initials}
                                </span>
                                <div className="merchant-text">
                                  <span className="merchant-name" title={item.merchant}>{item.merchant}</span>
                                  <span className="merchant-sub">{item.id} · {item.rail} · {item.updatedAt}</span>
                                </div>
                              </div>
                            </td>
                            <td className="num">
                              <span className="amount-val">{formatBRL(item.amountCents)}</span>
                            </td>
                            <td>
                              <div className="risk-cell">
                                <span className="risk-track" aria-hidden="true">
                                  <span className="risk-fill" style={{ width: `${item.riskScore}%`, background: riskColor }} />
                                </span>
                                <span className="mono-quiet">{item.riskScore}</span>
                              </div>
                            </td>
                            <td className="num">
                              <span className="mono-quiet">
                                {item.latencyMs === null ? '—' : `${item.latencyMs} ms`}
                              </span>
                            </td>
                            <td>
                              <span className={`status-badge status-${item.status}`}>
                                {STATUS_LABEL[item.status]}
                              </span>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>

                {/* Purpose-Built Mobile Touch Card List (< 960px) — Zero Keyboard Hints */}
                <div className="mobile-list" aria-label="Fila de liquidação mobile">
                  {visible.map((item) => {
                    const checked = selectedIds.includes(item.id);
                    const riskColor =
                      item.riskScore >= 70 ? 'var(--danger)' : item.riskScore >= 45 ? 'var(--warn)' : 'var(--ok)';
                    return (
                      <article key={item.id} className={`m-card ${checked ? 'selected' : ''}`}>
                        <div className="m-card-top">
                          <div className="merchant-cell">
                            <span className="avatar" style={{ background: item.avatarBg }} aria-hidden="true">
                              {item.initials}
                            </span>
                            <div className="merchant-text">
                              <span className="merchant-name">{item.merchant}</span>
                              <span className="merchant-sub">{item.rail} · {item.updatedAt}</span>
                            </div>
                          </div>
                          <span className={`status-badge status-${item.status}`}>
                            {STATUS_LABEL[item.status]}
                          </span>
                        </div>

                        <div className="m-card-mid">
                          <span className="amount-val" style={{ fontSize: 16 }}>{formatBRL(item.amountCents)}</span>
                          <span className="mono-quiet" style={{ color: riskColor }}>
                            Risco {item.riskScore}/100 · {item.latencyMs === null ? '—' : `${item.latencyMs} ms`}
                          </span>
                        </div>

                        <div className="m-card-actions">
                          <button
                            type="button"
                            role="checkbox"
                            aria-checked={checked}
                            aria-label={`Selecionar ${item.merchant}`}
                            className="m-select-tap"
                            onClick={() => toggleSelect(item.id)}
                          >
                            {checked ? '✓' : '+'}
                          </button>
                          <button
                            type="button"
                            className="m-inspect-btn"
                            onClick={() => { setActiveId(item.id); setMobileSheetOpen(true); }}
                          >
                            Inspecionar &amp; decidir →
                          </button>
                        </div>
                      </article>
                    );
                  })}
                </div>
              </>
            )}

            {selectedIds.length > 0 && (
              <div className="bulk-bar" role="region" aria-label="Ações em lote">
                <span style={{ fontWeight: 600, fontSize: 13 }}>
                  {selectedIds.length} {selectedIds.length === 1 ? 'ordem selecionada' : 'ordens selecionadas'}
                </span>
                <div className="bulk-actions">
                  <button type="button" className="bulk-btn solid" onClick={() => updateStatus(selectedIds, 'approved')}>
                    Aprovar
                  </button>
                  <button type="button" className="bulk-btn" onClick={() => updateStatus(selectedIds, 'held')}>
                    Reter
                  </button>
                  <button type="button" className="bulk-btn" onClick={() => setSelectedIds([])}>
                    Limpar
                  </button>
                </div>
              </div>
            )}
          </>
        )}
      </main>

      {/* Desktop Integrated Flush Inspector Pane */}
      {view === 'queue' && activeItem && (
        <aside className="inspector desktop-only" aria-label="Inspetor da ordem selecionada">
          <InspectorContent
            item={activeItem}
            onApprove={(id) => updateStatus([id], 'approved')}
            onHold={(id) => updateStatus([id], 'held')}
          />
        </aside>
      )}

      {/* Mobile Tactile Bottom Sheet Inspector */}
      {mobileSheetOpen && activeItem && (
        <>
          <div className="sheet-backdrop" onClick={() => setMobileSheetOpen(false)} aria-hidden="true" />
          <section className="mobile-sheet" role="dialog" aria-modal="true" aria-label={`Detalhes de ${activeItem.merchant}`}>
            <div className="sheet-handle" aria-hidden="true" />
            <InspectorContent
              item={activeItem}
              onApprove={(id) => { updateStatus([id], 'approved'); setMobileSheetOpen(false); }}
              onHold={(id) => { updateStatus([id], 'held'); setMobileSheetOpen(false); }}
              onCloseMobile={() => setMobileSheetOpen(false)}
            />
          </section>
        </>
      )}
    </div>
  );
}
