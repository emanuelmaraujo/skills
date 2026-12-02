export type SettlementStatus = 'review' | 'approved' | 'held';

export interface TimelineStep {
  label: string;
  time: string;
  state: 'done' | 'active' | 'blocked';
}

export interface SettlementItem {
  id: string;
  merchant: string;
  initials: string;
  avatarBg: string;
  category: string;
  amountCents: number;
  latencyMs: number | null;
  riskScore: number; // 0..100
  status: SettlementStatus;
  rail: 'PIX-SPI' | 'TED-STR' | 'Boleto-CIP';
  updatedAt: string;
  note: string;
  steps: TimelineStep[];
}

export const INITIAL_SETTLEMENTS: SettlementItem[] = [
  {
    id: 'LIQ-88412',
    merchant: 'Atelier Caju Cerâmica',
    initials: 'AC',
    avatarBg: '#1D4E56',
    category: 'Varejo físico · SP',
    amountCents: 4825000,
    latencyMs: 142,
    riskScore: 76,
    status: 'review',
    rail: 'PIX-SPI',
    updatedAt: 'há 2 min',
    note: 'Volume 2,8× acima da média de terça-feira após liquidação de atacado.',
    steps: [
      { label: 'Captura PSP', time: '14:02:11', state: 'done' },
      { label: 'Motor antifraude', time: '14:02:11', state: 'done' },
      { label: 'Alçada tesouraria', time: 'Aguardando', state: 'active' },
      { label: 'Compensação BACEN', time: 'Pendente', state: 'blocked' },
    ],
  },
  {
    id: 'LIQ-88411',
    merchant: 'Norte Energia Solar',
    initials: 'NE',
    avatarBg: '#274C77',
    category: 'B2B Infra · MG',
    amountCents: 19400000,
    latencyMs: 88,
    riskScore: 22,
    status: 'approved',
    rail: 'TED-STR',
    updatedAt: 'há 6 min',
    note: 'Beneficiário recorrente com histórico limpo de 14 meses e conta verificada.',
    steps: [
      { label: 'Captura PSP', time: '13:58:04', state: 'done' },
      { label: 'Motor antifraude', time: '13:58:04', state: 'done' },
      { label: 'Alçada tesouraria', time: 'Auto-aprovado', state: 'done' },
      { label: 'Compensação BACEN', time: '13:58:09', state: 'done' },
    ],
  },
  {
    id: 'LIQ-88409',
    merchant: 'Maré Editora Ltda',
    initials: 'ME',
    avatarBg: '#473D5C',
    category: 'Editorial · RJ',
    amountCents: 1280000,
    latencyMs: 0,
    riskScore: 14,
    status: 'approved',
    rail: 'PIX-SPI',
    updatedAt: 'há 11 min',
    note: 'Liquidação intra-banco com latência zero medida no nó local.',
    steps: [
      { label: 'Captura PSP', time: '13:53:20', state: 'done' },
      { label: 'Motor antifraude', time: '13:53:20', state: 'done' },
      { label: 'Alçada tesouraria', time: 'Auto-aprovado', state: 'done' },
      { label: 'Compensação BACEN', time: '13:53:20', state: 'done' },
    ],
  },
  {
    id: 'LIQ-88404',
    merchant: 'Vértice Logística Sul',
    initials: 'VL',
    avatarBg: '#6B3E2E',
    category: 'Frete B2B · PR',
    amountCents: 7315000,
    latencyMs: 318,
    riskScore: 89,
    status: 'held',
    rail: 'TED-STR',
    updatedAt: 'há 19 min',
    note: 'Alteração de chave de domicílio bancário há menos de 4 horas.',
    steps: [
      { label: 'Captura PSP', time: '13:44:50', state: 'done' },
      { label: 'Motor antifraude', time: '13:44:51', state: 'done' },
      { label: 'Alçada tesouraria', time: 'Retido (Regra 4B)', state: 'blocked' },
      { label: 'Compensação BACEN', time: 'Bloqueado', state: 'blocked' },
    ],
  },
  {
    id: 'LIQ-88401',
    merchant: 'Sonda Instrumentos',
    initials: 'SI',
    avatarBg: '#3A4F41',
    category: 'Hardware · PR',
    amountCents: 3112000,
    latencyMs: 112,
    riskScore: 54,
    status: 'review',
    rail: 'PIX-SPI',
    updatedAt: 'há 24 min',
    note: 'Primeiro lote de pré-venda — conferir documentação de emissão fiscal.',
    steps: [
      { label: 'Captura PSP', time: '13:40:02', state: 'done' },
      { label: 'Motor antifraude', time: '13:40:02', state: 'done' },
      { label: 'Alçada tesouraria', time: 'Aguardando', state: 'active' },
      { label: 'Compensação BACEN', time: 'Pendente', state: 'blocked' },
    ],
  },
  {
    id: 'LIQ-88397',
    merchant: 'Clínica Vereda Saúde',
    initials: 'CV',
    avatarBg: '#2F4858',
    category: 'Saúde · BA',
    amountCents: 2290000,
    latencyMs: null,
    riskScore: 31,
    status: 'approved',
    rail: 'Boleto-CIP',
    updatedAt: 'há 38 min',
    note: 'Compensação em lote assíncrono CIP (latência unitária não aplicável).',
    steps: [
      { label: 'Captura PSP', time: '13:26:18', state: 'done' },
      { label: 'Motor antifraude', time: '13:26:19', state: 'done' },
      { label: 'Alçada tesouraria', time: 'Auto-aprovado', state: 'done' },
      { label: 'Compensação BACEN', time: 'Lote CIP #19', state: 'done' },
    ],
  },
];

export const STRESS_ITEMS: SettlementItem[] = [
  {
    id: 'LIQ-STRESS-999999999999999999999999',
    merchant: 'CONSORCIO_INTERNACIONAL_DE_LIQUIDACAO_TRANSFRONTEIRICA_SA_00492817',
    initials: 'CI',
    avatarBg: '#5C3A21',
    category: 'Teste break-ui · string contínua 66 chars',
    amountCents: 1245090000, // R$ 12.450.900,00
    latencyMs: 0,
    riskScore: 94,
    status: 'review',
    rail: 'TED-STR',
    updatedAt: 'agora',
    note: 'Caso extremo break-ui: identificador sem espaços + valor milionário + latência 0 ms explícita.',
    steps: [
      { label: 'Captura PSP', time: '14:04:00', state: 'done' },
      { label: 'Motor antifraude', time: '14:04:00', state: 'done' },
      { label: 'Alçada tesouraria', time: 'Revisão manual', state: 'active' },
      { label: 'Compensação BACEN', time: 'Pendente', state: 'blocked' },
    ],
  },
  {
    id: 'LIQ-1',
    merchant: 'X',
    initials: 'X',
    avatarBg: '#2C3E50',
    category: 'Teste break-ui · 1 char + valor zero + nulo',
    amountCents: 0,
    latencyMs: null,
    riskScore: 4,
    status: 'approved',
    rail: 'PIX-SPI',
    updatedAt: 'há 1 min',
    note: 'Verifica distinção rigorosa entre zero explícito (R$ 0,00) e dado ausente (—).',
    steps: [
      { label: 'Captura PSP', time: '14:03:10', state: 'done' },
      { label: 'Motor antifraude', time: '14:03:10', state: 'done' },
      { label: 'Alçada tesouraria', time: 'Auto-aprovado', state: 'done' },
      { label: 'Compensação BACEN', time: '14:03:11', state: 'done' },
    ],
  },
];

export const HOURLY_SERIES = [
  { hour: '09h', volume: 1.4, review: 2 },
  { hour: '10h', volume: 2.2, review: 3 },
  { hour: '11h', volume: 3.1, review: 4 },
  { hour: '12h', volume: 2.6, review: 2 },
  { hour: '13h', volume: 4.3, review: 5 },
  { hour: '14h', volume: 3.8, review: 2 },
];

export function formatBRL(cents: number): string {
  return (cents / 100).toLocaleString('pt-BR', {
    style: 'currency',
    currency: 'BRL',
    minimumFractionDigits: 2,
  });
}
