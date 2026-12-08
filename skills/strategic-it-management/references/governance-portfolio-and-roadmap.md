# Governança de TI, Portfólio, Roadmaps e Demonstração de Valor

Referência sob demanda para `strategic-it-management`.

## 1. Princípios práticos de governança (separando governar de gerir)

Inspirado nos princípios gerais de governança corporativa de TI (sem reproduzir frameworks proprietários):
- **Governar (Diretoria / Comitê):** avalia necessidades das partes interessadas, direciona prioridades e apetite a risco, e monitora se o valor esperado se materializou.
- **Gerir (Coordenação / Liderança de TI):** planeja, constrói, opera e melhora continuamente serviços e sistemas dentro das diretrizes aprovadas.
- **Três perguntas permanentes da governança:**
  1. Estamos fazendo as coisas certas? (Alinhamento estratégico e benefícios.)
  2. Estamos fazendo do jeito certo? (Capacidade, arquitetura, custo e qualidade.)
  3. Estamos controlando riscos e continuidade de forma proporcional? (Segurança, disponibilidade, regulação e dependência de terceiros.)

## 2. Balanceamento de portfólio: Run / Grow / Transform

Classifique 100% do orçamento e da capacidade da equipe em três baldes visíveis:
- **Run (Manter e Proteger):** sustentação, licenças essenciais, segurança, conformidade regulatória, renovação de parque obsoleto e suporte operacional.
- **Grow (Evoluir e Otimizar):** melhorias de processos existentes, integrações, automações de ganho de eficiência, ampliação de capacidade e redução de dívida operacional.
- **Transform (Inovar e Criar Novas Capacidades):** novos canais, novos modelos de serviço, dados/IA aplicada ou mudança estrutural de plataforma.

**Heurística diagnóstica:** quando **Run** consome acima de 75–85% da capacidade sem visibilidade para a diretoria, toda promessa de inovação atrasa e gera desgaste político. Tornar essa proporção transparente é o primeiro passo para negociar investimento em modernização ou repriorização de demandas.

## 3. Priorização de dívida técnica e operacional em linguagem de negócio

Diretorias raramente aprovam "refatoração" abstrata, mas aprovam redução de risco, custo e prazo. Traduza cada dívida relevante em quatro variáveis observáveis:
- **Custo de carregamento atual:** horas/mês gastas em retrabalho, incidentes recorrentes, gambiarras ou manutenção cara.
- **Risco operacional/regulatório:** raio de explosão (quantas áreas/clientes param) × probabilidade de falha ou não conformidade.
- **Bloqueio de entregas:** quais iniciativas estratégicas do negócio estão mais lentas ou inviáveis por causa dessa base legada.
- **Estratégia proporcional:** tolerar (se sistema vai ser desativado), encapsular/isolar (Strangler Fig), modernizar incrementalmente ou substituir (Buy vs. Build).

## 4. Roadmap orientado a capacidades e horizontes

Evite roadmaps que são apenas datas rígidas para 18 meses à frente (que perdem credibilidade no mês 3). Estruture em três horizontes de certeza decrescente:
- **Agora (0–3 meses — Compromisso):** escopo claro, capacidade alocada, dependências mapeadas e entregas verificáveis.
- **Próximo (3–9 meses — Sequência planejada):** iniciativas priorizadas por capacidade/benefício, com premissas e descobertas ainda em andamento.
- **Depois (9–18+ meses — Direção estratégica):** apostas condicionais vinculadas à evolução do negócio, regulação e orçamento anual.

## 5. Gestão financeira de TI e FinOps prático

- **Separe custo fixo comprometido de custo discricionário:** contratos plurianuais, telecom, nuvem base e folha vs. novos projetos.
- **Visibilidade por centro de custo / linha de serviço (Showback):** mesmo sem rateio financeiro formal (chargeback), mostrar quanto cada área consome em licenças, nuvem e projetos transforma pedidos infinitos em escolhas conscientes.
- **Higiene contínua:** revisão periódica de licenças ociosas, instâncias/serviços subutilizados, sobreposição de ferramentas e reajustes automáticos (em conjunto com `vendor-contract-management`).

## 6. Demonstrando valor da TI sem métricas de vaidade

| Evite apresentar sozinho (atividade interna) | Prefira conectar a valor de negócio |
| --- | --- |
| "Fechamos 1.400 chamados no mês" | "Reduzimos em 35% as paradas que afetavam o atendimento ao cliente e o tempo médio de retorno caiu de 4h para 45 min" |
| "Fizemos 42 deploys e migramos 3 servidores" | "Eliminamos o ponto único de falha do sistema de faturamento e reduzimos custo recorrente de infraestrutura em R$ X/mês" |
| "Implementamos nova ferramenta Y" | "Tempo do processo de cadastro caiu de 3 dias para 4 horas com taxa de retrabalho 50% menor" |

## 7. Anti-patterns

- **TI como "balcão de pedidos":** aceitar toda solicitação sem critério de portfólio, gerando 25 projetos paralelos que nunca terminam.
- **Big-bang de modernização:** prometer substituir o ERP ou núcleo legado inteiro em 18 meses sem entregas intermediárias de valor.
- **Governança burocrática:** criar comitês e formulários pesados para mudanças pequenas enquanto decisões de grande impacto passam por fora.
