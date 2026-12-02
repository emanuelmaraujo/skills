export type Severity = 'critical' | 'degraded' | 'healthy';

export interface IncidentItem {
  id: string;
  traceId: string;
  service: string;
  owner: string;
  ownerHue: string;
  severity: Severity;
  p95Ms: number | null; // null = telemetry absent; 0 = explicit 0ms cached hit
  events: number;
  costImpactBrl: number | null; // null = pending billing; 0 = explicit R$ 0,00
  updatedAgo: string;
  region: string;
  summary: string;
}

export const NORMAL_INCIDENTS: IncidentItem[] = [
  {
    id: 'INC-4082',
    traceId: 'trc_98f2a10c44b8',
    service: 'checkout-payments',
    owner: 'Marina Lopes',
    ownerHue: '#2458d6',
    severity: 'critical',
    p95Ms: 1840,
    events: 14280,
    costImpactBrl: 4820.5,
    updatedAgo: '2m',
    region: 'sa-east-1',
    summary: 'Timeout intermitente no gateway Pix durante pico de liquidação.'
  },
  {
    id: 'INC-4081',
    traceId: 'trc_71d0e89a21f3',
    service: 'auth-session-edge',
    owner: 'Rafael Moura',
    ownerHue: '#0e7a5f',
    severity: 'degraded',
    p95Ms: 412,
    events: 3190,
    costImpactBrl: 0,
    updatedAgo: '7m',
    region: 'sa-east-1',
    summary: 'Elevação de p95 após rotação de chaves JWKS; sem perda de receita.'
  },
  {
    id: 'INC-4079',
    traceId: 'trc_55c4b11e90a0',
    service: 'webhook-dispatcher',
    owner: 'Camila Rocha',
    ownerHue: '#8b46d9',
    severity: 'degraded',
    p95Ms: null,
    events: 892,
    costImpactBrl: null,
    updatedAgo: '14m',
    region: 'us-east-1',
    summary: 'Coletor OTLP reiniciando; latência e impacto aguardando sincronia.'
  },
  {
    id: 'INC-4077',
    traceId: 'trc_31a9c02d77b1',
    service: 'static-edge-cache',
    owner: 'Lucas Neri',
    ownerHue: '#c2541d',
    severity: 'healthy',
    p95Ms: 0,
    events: 64120,
    costImpactBrl: 0,
    updatedAgo: '22m',
    region: 'global',
    summary: 'Cache HIT local confirmado em 0 ms na borda após purge seletivo.'
  },
  {
    id: 'INC-4074',
    traceId: 'trc_19b8e30f12c4',
    service: 'ledger-reconciler',
    owner: 'Bianca Alves',
    ownerHue: '#1d6f8a',
    severity: 'critical',
    p95Ms: 920,
    events: 5110,
    costImpactBrl: 1290.0,
    updatedAgo: '31m',
    region: 'sa-east-1',
    summary: 'Fila de conciliação acima de 4.000 mensagens pendentes.'
  },
  {
    id: 'INC-4071',
    traceId: 'trc_08e2a41c89d2',
    service: 'invoice-pdf-worker',
    owner: 'Thiago Dias',
    ownerHue: '#506170',
    severity: 'healthy',
    p95Ms: 148,
    events: 2450,
    costImpactBrl: 0,
    updatedAgo: '46m',
    region: 'sa-east-1',
    summary: 'Renderização estabilizada após ajuste de pool Chromium.'
  },
  {
    id: 'INC-4068',
    traceId: 'trc_64d1f90e33a7',
    service: 'search-indexer',
    owner: 'Fernanda Cruz',
    ownerHue: '#9e3860',
    severity: 'degraded',
    p95Ms: 635,
    events: 1740,
    costImpactBrl: null,
    updatedAgo: '1h',
    region: 'sa-east-1',
    summary: 'Reindexação parcial de catálogo em andamento; taxa de erro em 0,2%.'
  },
  {
    id: 'INC-4065',
    traceId: 'trc_42c7a88b55e9',
    service: 'notif-push-relay',
    owner: 'André Silva',
    ownerHue: '#3b6e3c',
    severity: 'healthy',
    p95Ms: 84,
    events: 9810,
    costImpactBrl: 0,
    updatedAgo: '2h',
    region: 'us-east-1',
    summary: 'Entrega APNs e FCM nominal em todas as janelas.'
  }
];

export const EDGE_STRESS_INCIDENTS: IncidentItem[] = [
  {
    id: 'INC-999999',
    traceId: 'trc_unbroken_extreme_identifier_00000000000000000000000000009999',
    service: 'super-long-unbroken-microservice-billing-reconciliation-pipeline-v4',
    owner: 'A',
    ownerHue: '#2458d6',
    severity: 'critical',
    p95Ms: 99999,
    events: 9999999,
    costImpactBrl: 1284590.95,
    updatedAgo: '1s',
    region: 'sa-east-1-multi-az-primary',
    summary: 'Teste extremo (break-ui): string longa sem espaços, contagem de milhões e proprietário de 1 caractere.'
  },
  {
    id: 'INC-0',
    traceId: 'trc_zero',
    service: 'x',
    owner: 'Alexandria Konstantinos-Villalobos-Ferreira da Conceição Neto',
    ownerHue: '#0e7a5f',
    severity: 'healthy',
    p95Ms: 0,
    events: 0,
    costImpactBrl: 0,
    updatedAgo: '0m',
    region: 'global',
    summary: 'Zero explícito (0 ms, 0 eventos, R$ 0,00) — nunca confundir com dado ausente.'
  },
  {
    id: 'INC-NULL',
    traceId: 'trc_absent_telemetry',
    service: 'telemetry-ingest',
    owner: 'Camila Rocha',
    ownerHue: '#8b46d9',
    severity: 'degraded',
    p95Ms: null,
    events: 1,
    costImpactBrl: null,
    updatedAgo: '59m',
    region: 'us-east-1',
    summary: 'Telemetria ausente (null) exibida claramente como traço tipográfico (—) distinto de zero.'
  },
  ...NORMAL_INCIDENTS.slice(0, 4)
];

export const BUCKET_SERIES = [
  { label: '08h', severity: 'healthy' as Severity, value: 18 },
  { label: '09h', severity: 'healthy' as Severity, value: 24 },
  { label: '10h', severity: 'degraded' as Severity, value: 42 },
  { label: '11h', severity: 'critical' as Severity, value: 88 },
  { label: '12h', severity: 'critical' as Severity, value: 74 },
  { label: '13h', severity: 'degraded' as Severity, value: 51 },
  { label: '14h', severity: 'healthy' as Severity, value: 29 },
  { label: '15h', severity: 'degraded' as Severity, value: 46 },
];
