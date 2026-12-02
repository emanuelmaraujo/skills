import { useEffect, useMemo, useRef, useState } from 'react';
import {
  EDGE_STRESS_INCIDENTS,
  NORMAL_INCIDENTS,
  type IncidentItem,
  type Severity,
} from './data/incidents';
import {
  BugStressIcon,
  CheckIcon,
  ChevronDownIcon,
  MoonSunIcon,
  SearchIcon,
  SlidersIcon,
} from './components/Icons';
import { LatencySparkline } from './components/LatencySparkline';
import { MobileFilterSheet } from './components/MobileFilterSheet';
import { TooltipButton } from './components/TooltipButton';

function formatCurrency(val: number | null): string {
  if (val === null) return '—';
  return val.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
}

function formatMs(val: number | null): string {
  if (val === null) return '—';
  return `${val.toLocaleString('pt-BR')} ms`;
}

const SEV_LABEL: Record<Severity, string> = {
  critical: 'Crítico',
  degraded: 'Degradado',
  healthy: 'Nominal',
};

export function App() {
  const [dark, setDark] = useState(false);
  const [stressMode, setStressMode] = useState(false);
  const [query, setQuery] = useState('');
  const [severity, setSeverity] = useState<Severity | 'all'>('all');
  const [selectedId, setSelectedId] = useState<string>('INC-4082');
  const [checkedIds, setCheckedIds] = useState<Set<string>>(new Set());
  const [popoverOpen, setPopoverOpen] = useState(false);
  const [sheetOpen, setSheetOpen] = useState(false);
  const [ackNotice, setAckNotice] = useState<string>('');
  const searchRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
  }, [dark]);

  const dataset = stressMode ? EDGE_STRESS_INCIDENTS : NORMAL_INCIDENTS;

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return dataset.filter((item) => {
      if (severity !== 'all' && item.severity !== severity) return false;
      if (!q) return true;
      return (
        item.service.toLowerCase().includes(q) ||
        item.id.toLowerCase().includes(q) ||
        item.owner.toLowerCase().includes(q) ||
        item.traceId.toLowerCase().includes(q)
      );
    });
  }, [dataset, query, severity]);

  const activeItem: IncidentItem | undefined =
    filtered.find((i) => i.id === selectedId) ?? filtered[0];

  // High-frequency keyboard triage (/, j, k, x, Esc) with zero animation latency
  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      const target = e.target as HTMLElement | null;
      const typing = target?.tagName === 'INPUT' || target?.tagName === 'TEXTAREA';
      if (e.key === '/' && !typing) {
        e.preventDefault();
        searchRef.current?.focus();
      } else if (e.key === 'Escape') {
        setPopoverOpen(false);
        setSheetOpen(false);
        if (typing) searchRef.current?.blur();
      } else if (!typing && filtered.length > 0) {
        const idx = Math.max(0, filtered.findIndex((i) => i.id === activeItem?.id));
        if (e.key === 'j' || e.key === 'ArrowDown') {
          e.preventDefault();
          setSelectedId(filtered[Math.min(filtered.length - 1, idx + 1)].id);
        } else if (e.key === 'k' || e.key === 'ArrowUp') {
          e.preventDefault();
          setSelectedId(filtered[Math.max(0, idx - 1)].id);
        } else if (e.key === 'x' && activeItem) {
          toggleCheck(activeItem.id);
        }
      }
    }
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [filtered, activeItem]);

  function toggleCheck(id: string) {
    setCheckedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  }

  const criticalCount = filtered.filter((i) => i.severity === 'critical').length;
  const knownCost = filtered.reduce((acc, i) => acc + (i.costImpactBrl ?? 0), 0);
  const missingCostCount = filtered.filter((i) => i.costImpactBrl === null).length;

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand-group">
          <div className="brand-badge" aria-hidden="true">P3</div>
          <div>
            <h1 className="brand-title">Pulso · Triage Operacional</h1>
            <div className="brand-sub">React 19 + Interface Craft V3 · Atalhos: / · j · k · x</div>
          </div>
        </div>

        <div className="toolbar">
          <div className="search-wrap">
            <SearchIcon size={15} />
            <input
              ref={searchRef}
              type="search"
              className="search-input"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Filtrar serviço, trace ou owner..."
              aria-label="Filtrar incidentes"
            />
            <span className="kbd-hint" aria-hidden="true">/</span>
          </div>

          <div className="seg-capsule" role="group" aria-label="Filtro de severidade">
            {(['all', 'critical', 'degraded', 'healthy'] as const).map((s) => (
              <button
                key={s}
                type="button"
                className={`seg-btn ${severity === s ? 'is-active' : ''}`}
                onClick={() => setSeverity(s)}
              >
                {s === 'all' ? 'Todos' : SEV_LABEL[s]}
              </button>
            ))}
          </div>

          <div className="popover-wrap desktop-popover">
            <button
              type="button"
              className="pill-btn"
              aria-expanded={popoverOpen}
              onClick={() => setPopoverOpen((v) => !v)}
            >
              <span>Visualização</span>
              <ChevronDownIcon />
            </button>
            {popoverOpen && (
              <div className="popover-menu" role="menu">
                <button
                  type="button"
                  className="popover-item"
                  role="menuitem"
                  onClick={() => {
                    setStressMode((v) => !v);
                    setPopoverOpen(false);
                  }}
                >
                  <span>Dados extremos (break-ui)</span>
                  <strong>{stressMode ? 'ON' : 'OFF'}</strong>
                </button>
                <button
                  type="button"
                  className="popover-item"
                  role="menuitem"
                  onClick={() => {
                    setDark((v) => !v);
                    setPopoverOpen(false);
                  }}
                >
                  <span>Alternar tema claro/escuro</span>
                  <strong>{dark ? 'Dark' : 'Light'}</strong>
                </button>
              </div>
            )}
          </div>

          <TooltipButton
            label={stressMode ? 'Voltar para fila normal' : 'Ativar stress-test (break-ui)'}
            active={stressMode}
            onClick={() => setStressMode((v) => !v)}
          >
            <BugStressIcon />
          </TooltipButton>

          <TooltipButton
            label={dark ? 'Tema claro (sombras 3-camadas)' : 'Tema escuro (elevação + anel 1px)'}
            onClick={() => setDark((v) => !v)}
          >
            <MoonSunIcon dark={dark} />
          </TooltipButton>

          <button
            type="button"
            className="icon-btn mobile-filter-btn"
            aria-label="Abrir filtros"
            onClick={() => setSheetOpen(true)}
          >
            <SlidersIcon />
          </button>
        </div>
      </header>

      <section className="metrics-strip" aria-label="Resumo operacional">
        <div className="kpi-cell">
          <span className="kpi-lbl">Incidentes críticos</span>
          <strong className="kpi-val" style={{ color: criticalCount > 0 ? 'var(--critical)' : undefined }}>
            {criticalCount}
          </strong>
          <span className="kpi-delta">de {filtered.length} visíveis na fila</span>
        </div>
        <div className="kpi-cell">
          <span className="kpi-lbl">Impacto financeiro apurado</span>
          <strong className="kpi-val">{formatCurrency(knownCost)}</strong>
          <span className="kpi-delta">{missingCostCount} item(ns) com valor ausente (—)</span>
        </div>
        <div className="kpi-cell">
          <span className="kpi-lbl">Estado de confirmação</span>
          <strong className="kpi-val">{checkedIds.size}</strong>
          <span className="kpi-delta">{ackNotice || 'Pressione x para selecionar linha'}</span>
        </div>
        <LatencySparkline activeSeverity={severity} onSelectSeverity={setSeverity} />
      </section>

      <main className="workspace">
        <section className="table-pane" aria-label="Fila de incidentes">
          <table className="data-table">
            <colgroup>
              <col style={{ width: '44px' }} />
              <col style={{ width: '104px' }} />
              <col style={{ width: '26%' }} />
              <col style={{ width: '116px' }} />
              <col style={{ width: '17%' }} />
              <col style={{ width: '104px' }} />
              <col style={{ width: '148px' }} />
            </colgroup>
            <thead>
              <tr>
                <th aria-label="Selecionar" />
                <th>ID</th>
                <th>Serviço / Trace</th>
                <th>Status</th>
                <th>Responsável</th>
                <th className="num">p95</th>
                <th className="num">Impacto</th>
              </tr>
            </thead>
            <tbody>
              {filtered.map((item) => {
                const isSelected = activeItem?.id === item.id;
                const isChecked = checkedIds.has(item.id);
                return (
                  <tr
                    key={item.id}
                    className={`data-row ${isSelected ? 'is-selected' : ''}`}
                    onClick={() => setSelectedId(item.id)}
                  >
                    <td onClick={(e) => e.stopPropagation()}>
                      <button
                        type="button"
                        className={`row-check ${isChecked ? 'is-checked' : ''}`}
                        aria-label={`Selecionar ${item.id}`}
                        aria-pressed={isChecked}
                        onClick={() => toggleCheck(item.id)}
                      >
                        {isChecked && <CheckIcon size={11} />}
                      </button>
                    </td>
                    <td style={{ fontFamily: 'var(--font-mono)', fontSize: '0.76rem' }}>{item.id}</td>
                    <td>
                      <span className="svc-main" title={item.service}>{item.service}</span>
                      <span className="svc-trace" title={item.traceId}>{item.traceId}</span>
                    </td>
                    <td>
                      <span className="sev-pill">
                        <span className={`sev-shape ${item.severity}`} aria-hidden="true" />
                        {SEV_LABEL[item.severity]}
                      </span>
                    </td>
                    <td>
                      <div className="owner-cell">
                        <span className="avatar-img" style={{ background: item.ownerHue }} aria-hidden="true">
                          {item.owner.slice(0, 2).toUpperCase()}
                        </span>
                        <span className="owner-name" title={item.owner}>{item.owner}</span>
                      </div>
                    </td>
                    <td className={`num ${item.p95Ms === null ? 'muted-null' : ''}`}>{formatMs(item.p95Ms)}</td>
                    <td className={`num ${item.costImpactBrl === null ? 'muted-null' : ''}`}>
                      {formatCurrency(item.costImpactBrl)}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>

          {/* Structured mobile card-rows */}
          <div className="mobile-list">
            {filtered.map((item) => (
              <button
                key={item.id}
                type="button"
                className={`mobile-row ${activeItem?.id === item.id ? 'is-selected' : ''}`}
                onClick={() => setSelectedId(item.id)}
              >
                <div className="m-top">
                  <span className="svc-main">{item.service}</span>
                  <span className="sev-pill">
                    <span className={`sev-shape ${item.severity}`} aria-hidden="true" />
                    {SEV_LABEL[item.severity]}
                  </span>
                </div>
                <div className="m-metrics">
                  <span>{item.id}</span>
                  <span>p95: {formatMs(item.p95Ms)}</span>
                  <span>{formatCurrency(item.costImpactBrl)}</span>
                </div>
              </button>
            ))}
          </div>
        </section>

        <aside className="inspector" aria-label="Inspetor do incidente selecionado">
          {activeItem ? (
            <div className="insp-card">
              <div className="insp-inner">
                <span className="sev-pill">
                  <span className={`sev-shape ${activeItem.severity}`} aria-hidden="true" />
                  {activeItem.id} · {activeItem.region}
                </span>
                <h2 className="insp-title">{activeItem.service}</h2>
                <p className="insp-summary">{activeItem.summary}</p>
              </div>
              <dl className="insp-dl">
                <div>
                  <dt>Latência p95</dt>
                  <dd>{formatMs(activeItem.p95Ms)}</dd>
                </div>
                <div>
                  <dt>Impacto financeiro</dt>
                  <dd>{formatCurrency(activeItem.costImpactBrl)}</dd>
                </div>
                <div>
                  <dt>Eventos na janela</dt>
                  <dd>{activeItem.events.toLocaleString('pt-BR')}</dd>
                </div>
                <div>
                  <dt>Atualizado há</dt>
                  <dd>{activeItem.updatedAgo}</dd>
                </div>
                <div style={{ gridColumn: '1 / -1' }}>
                  <dt>Trace ID completo</dt>
                  <dd>{activeItem.traceId}</dd>
                </div>
                <div style={{ gridColumn: '1 / -1' }}>
                  <dt>Responsável</dt>
                  <dd style={{ fontFamily: 'var(--font-sans)' }}>{activeItem.owner}</dd>
                </div>
              </dl>
            </div>
          ) : (
            <div className="insp-card">
              <div className="insp-inner">
                <h2 className="insp-title">Nenhum incidente encontrado</h2>
                <p className="insp-summary">Limpe o filtro de busca ou severidade para retomar a triagem.</p>
              </div>
            </div>
          )}
        </aside>
      </main>

      {checkedIds.size > 0 && (
        <div className="bulk-bar" role="region" aria-label="Ações em lote">
          <span>{checkedIds.size} selecionado(s)</span>
          <button
            type="button"
            className="bulk-action"
            onClick={() => {
              setAckNotice(`${checkedIds.size} incidente(s) reconhecido(s)`);
              setCheckedIds(new Set());
            }}
          >
            Reconhecer SLA
          </button>
          <button type="button" className="bulk-clear" onClick={() => setCheckedIds(new Set())}>
            Limpar
          </button>
        </div>
      )}

      <MobileFilterSheet
        open={sheetOpen}
        severity={severity}
        onChangeSeverity={setSeverity}
        onClose={() => setSheetOpen(false)}
      />
    </div>
  );
}
