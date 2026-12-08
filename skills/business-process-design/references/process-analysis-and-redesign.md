# Análise, Redesenho e Padronização de Processos

Referência sob demanda para `business-process-design`. Escolha apenas as lentes que ajudam a diagnosticar o fluxo específico.

## 1. Enquadramento rápido com SIPOC

Antes de detalhar caixinhas, fixe as fronteiras para evitar expansão de escopo:
- **Suppliers (Fornecedores):** quem entrega dados, pedidos ou insumos que disparam o processo.
- **Inputs (Entradas):** informações mínimas obrigatórias para começar sem retrabalho ("qualidade na entrada").
- **Process (Macroetapas):** blocos essenciais de alto nível do início ao fim, no nível de detalhe que esclarece o fluxo.
- **Outputs (Saídas):** artefato, decisão ou serviço entregue.
- **Customers (Clientes):** quem consome a saída e define o que é "bom".

## 2. Lentes de diagnóstico (onde o tempo e a qualidade morrem)

1. **Eficiência de fluxo (Process Cycle Efficiency):**
   $$\text{PCE} = \frac{\text{Tempo de trabalho efetivo}}{\text{Lead time total (trabalho + fila)}}$$
   Em processos administrativos corporativos, frequentemente 80–95% do lead time é **fila e handoff**, não execução. Otimizar uma tarefa de 3 minutos enquanto o caso fica 4 dias parado aguardando assinatura gera ganho ilusório.
2. **Teoria das Restrições (Goldratt):**
   - Identifique o único recurso, aprovação ou sistema que limita a vazão (throughput) do processo inteiro.
   - Qualquer melhoria fora do gargalo não aumenta a vazão total; só acumula fila antes do gargalo.
   - Proteja o gargalo de tarefas administrativas de baixo valor, elimine retrabalho que chega nele e só depois avalie expandir capacidade.
3. **Taxa de acerto de primeira (First-Time Right / FPY):**
   Meça quantos casos atravessam o processo sem voltar por dado incompleto, erro de preenchimento ou exceção evitável. Corrigir validação na entrada quase sempre custa menos do que criar conferências no fim.
4. **Custo de handoffs:** cada transferência entre áreas/sistemas introduz fila, perda de contexto e diluição de responsabilidade. Combine etapas executadas em sequência pela mesma pessoa ou elimine aprovações meramente cerimoniais (substituindo por controle por alçada ou amostragem posterior).

## 3. Regra de ouro antes de automatizar

Nunca passe um processo instável direto para automação. Classifique cada etapa do TO-BE:
- **Eliminar:** não agrega valor ao cliente nem atende obrigação real de controle/conformidade.
- **Simplificar / Padronizar:** consolidar formulários, regras claras de alçada, validações na entrada.
- **Manter humano:** decisões ambíguas, exceções sensíveis ou relacionamentos de alto impacto.
- **Candidata à automação (`enterprise-automation-design`):** etapa estável, repetitiva, baseada em regras explícitas, com dados estruturados e volume/risco que justifique manutenção.

## 4. Desenho de controles proporcionais

- **Controle preventivo** (impede o erro antes de ocorrer, ex.: validação de campo, alçada no sistema) é superior a **controle detectivo** (conciliação posterior), que por sua vez é melhor que retrabalho manual reativo.
- Evite "camadas geológicas de controle": controles adicionados após um incidente antigo que ninguém removeu depois de corrigir a causa raiz. Todo controle precisa ter risco associado, responsável e custo proporcional.

## 5. Estrutura enxuta de SOP (Procedimento Operacional Padrão)

Um SOP utilizável cabe na tela e responde rapidamente:
1. Objetivo, gatilho e quando **não** usar este procedimento.
2. Pré-requisitos e acessos/dados necessários na entrada.
3. Passos objetivos em ordem cronológica (com responsável e sistema).
4. **Exceções conhecidas e caminho de escalonamento** (o que fazer quando algo foge do padrão).
5. Critério de conclusão e registro esperado (evidência).
6. Dono do documento, data da última revisão e gatilho de atualização.

## 6. Anti-patterns

- **Mapear apenas o "caminho feliz":** ignorar as 15–30% de exceções que consomem 70% do esforço da equipe.
- **Automatizar o caos:** acelerar erros e perpetuar aprovações inúteis em código ou low-code.
- **Confundir responsabilidade compartilhada com governança:** marcar duas áreas como "A" (Accountable) na mesma etapa garante que ninguém destrave o caso quando trava.
- **Indicador de volume sem qualidade:** medir apenas "casos fechados por dia" incentiva encerrar sem resolver e infla reabertura.
