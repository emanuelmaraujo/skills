# Capacidade Realista, Priorização e Pré-Mortem em Projetos

Referência sob demanda para `project-delivery-planning`.

## 1. Planejamento de capacidade sem autoengano

Planejar a equipe a 100% da carga horária contratual destrói previsibilidade: qualquer incidente, dúvida de negócio, feriado ou retrabalho empurra o caminho crítico. **Priorize sempre calibrar a capacidade com dados reais da própria equipe** (histórico de vazão/entregas, volume observado de interrupções, fila de revisão e tempo de suporte).

Na ausência de histórico local, trate faixas de alocação apenas como **hipóteses contextuais iniciais para discussão** — nunca como parâmetros universais de produtividade:

| Perfil na equipe | Hipótese inicial (sem histórico local) | Fatores que deslocam a faixa real |
| --- | --- | --- |
| Especialista / desenvolvedor / analista dedicado | ~70–80% | Carga de reuniões, revisões de pares, apoio a colegas, maturidade no domínio |
| Coordenador / líder técnico / gestor | ~50–65% | Gestão de pessoas, alinhamentos transversais, aprovações e remoção de bloqueios |
| Equipe compartilhada com sustentação / suporte | ~40–60% | Taxa real de incidentes/chamados e imprevisibilidade operacional (proteger com escala ou reserva) |

Reajuste essas hipóteses já no primeiro ciclo com base na entrega observada. Sempre desconte previamente férias, feriados, treinamentos, rituais recorrentes e o custo de troca de contexto quando uma mesma pessoa divide atenção entre múltiplas frentes simultâneas.

## 2. Escolha contextual do método de priorização

Evite trocar de método toda semana ("framework whiplash") e evite usar pontuações pseudoexatas quando não há dados reais. Escolha conforme maturidade e dados disponíveis:

| Método | Quando funciona melhor | Quando evitar |
| --- | --- | --- |
| **Custo do Atraso (Cost of Delay / WSJF)** | Prazos regulatórios, janelas sazonais ou oportunidades que perdem valor com o tempo | Quando o valor temporal é homogêneo e falta estimativa de esforço mínima |
| **Valor × Esforço (2×2)** | Equipes pequenas, poucos dados quantitativos, decisão rápida com stakeholders | Backlogs grandes onde tudo vira "alto valor" sem critério explícito |
| **RICE** (Alcance, Impacto, Confiança, Esforço) | Produtos ou serviços com volume mensurável de usuários/transações | Apostas estratégicas, infraestrutura invisível ou projetos internos sem dados de alcance |
| **MoSCoW** (Must/Should/Could/Won't) | Data fixa irrevogável que exige corte claro de escopo ("Won't" explícito!) | Quando não há patrocinador disposto a sustentar o que ficou em "Won't" |
| **ICE** (Impacto, Confiança, Facilidade) | Triagem inicial de experimentos ou melhorias rápidas | Decisões de alto custo ou irreversíveis |

**Princípio:** o valor de priorizar está em tornar explícito **o que fica de fora agora** e por quê — nunca em gerar uma nota decimal falsa (ex.: `7.42` vs `7.38`).

## 3. Pré-mortem orientado a ação (Tigres, Tigres de Papel e Elefantes)

Antes de marcos importantes, migrações ou lançamentos internos, imagine que o projeto já falhou 30 dias após a data prevista e trabalhe de trás para frente:
- **Tigres (riscos reais):** falhas concretas com evidência ou lógica sólida que podem derrubar o marco. Classifique por urgência: **Bloqueante do marco** (mitigar antes), **Ajuste rápido** (até 30 dias após) ou **Monitorar**.
- **Tigres de papel (preocupações superestimadas):** temas que geram ruído, mas têm baixa probabilidade ou baixo impacto real — documente rapidamente para alinhar expectativas sem desperdiçar esforço.
- **Elefantes (riscos silenciados):** incertezas desconfortáveis que a equipe evita mencionar em voz alta (ex.: dependência de uma única pessoa, qualidade ruim dos dados legados, área usuária sem tempo para homologar). Exigem investigação explícita antes de travar a data.

Para cada **Tigre bloqueante**, registre: risco concreto, ação mitigadora, responsável nomeado, data limite e plano B/rollback se a mitigação falhar.

## 4. Sinais de alerta precoce (red flags de execução)

- Tarefas em "90% concluído" por mais de um ciclo sem evidência verificável de aceite.
- Fila de revisão ou homologação crescendo enquanto o time continua abrindo novas frentes (WIP sem limite).
- Dependências externas ("aguardando fornecedor / jurídico / infraestrutura") sem data-limite, plano de contingência ou escalonamento combinado.
- Mudanças de escopo absorvidas informalmente sem reavaliar prazo, qualidade ou cortes compensatórios.
