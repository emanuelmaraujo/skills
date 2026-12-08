# Métodos de Negociação, Análise de Decisão e Pensamento Sistêmico

Referência sob demanda para `negotiation-decision-support`.

## 1. Preparação estruturada de negociação (baseada em interesses)

Antes de entrar na reunião, preencha os seis blocos essenciais:
1. **Interesses próprios vs. da outra parte:** o que cada lado realmente precisa proteger ou ganhar além do preço/prazo aparente (ex.: o fornecedor precisa de previsibilidade de receita plurianual; nós precisamos de flexibilidade de saída e teto de reajuste).
2. **BATNA (Melhor Alternativa sem Acordo) e Ponto de Reserva:** o que faremos concretamente se levantarmos da mesa hoje? Sem BATNA clara, qualquer pressão leva a um mau acordo. Nunca negocie abaixo do seu ponto de reserva.
3. **ZOPA (Zona de Acordo Possível):** faixa onde o valor para ambos supera suas respectivas BATNAs. Se não existir ZOPA no preço puro, **amplie o bolo** com variáveis de valor assimétrico (prazo de pagamento, escopo modular, piloto pago, SLA escalonado, fidelidade com proteção de índice, treinamento incluído).
4. **Critérios objetivos:** âncoras verificáveis independentes de vontade (cotações comparáveis, histórico de consumo, índice oficial de inflação, benchmark de SLA, custo real de manutenção).
5. **Matriz de concessões ("Dar e Receber"):** nunca faça concessão unilateral gratuita ("tudo bem, aceito"). Toda concessão planejada sai acompanhada de contrapartida equivalente e em incrementos decrescentes.
6. **Plano para impasses e táticas duras:** se a outra parte usar ultimato, ancoragem extrema ou escopo surpresa, desarme com perguntas calibradas (*"Qual critério justifica esse valor?"*, *"Como resolvemos o risco de [X] dentro desse modelo?"*) ou proponha critério contingente (ex.: meta escalonada ou revisão em 90 dias).

## 2. Decisões sob incerteza: Reversibilidade e Matriz Multicritério

- **Decisão Tipo 1 (porta de mão única):** trocar ERP principal, assinar contrato longo com multa alta, desligamento estrutural, mudança arquitetural cara de reverter → exige análise profunda, Red Team, validação de premissas e múltiplos olhares.
- **Decisão Tipo 2 (porta de vai-e-vem):** testar ferramenta em equipe piloto, ajustar fluxo interno, experimentar formato de reunião → decida rápido com critério claro de revisão em 2–4 semanas; excesso de análise em decisões Tipo 2 paralisa a organização.
- **Análise Multicritério (MCDA) sem ilusão numérica:**
  - Defina critérios eliminatórios (passa/não passa) separados dos critérios ponderados.
  - Teste sensibilidade: se o peso de custo mudar ±10 pontos, a opção vencedora continua a mesma? Se inverte facilmente, o empate técnico exige decidir pelo critério estratégico dominante ou por piloto comparativo.

## 3. Red Teaming (Steelman) vs. Pré-Mortem

São técnicas complementares — escolha conforme o momento:
- **Red Teaming (durante o desenho da estratégia/proposta):** ataca a lógica e as premissas de sustentação *agora*.
  1. Liste apenas as afirmações de sustentação (se forem falsas, o plano falha).
  2. **Steelman primeiro:** formule a melhor defesa possível de cada premissa antes de criticá-la.
  3. Escreva o modo de falha falsificável: *"Falha se [condição observável]"*.
  4. Ranqueie por `Impacto × Probabilidade × Facilidade de testar nesta semana`.
  5. Para os riscos mais críticos, entregue: evidência a coletar agora, teste mais barato e **critério de parada (kill criterion)**.
  6. Liste explicitamente **"O que está bem fundamentado"** para evitar ceticismo performático.
- **Pré-Mortem (antes de executar/lançar um plano já escolhido):** assume que já falhou no futuro e trabalha de trás para frente para levantar riscos práticos de execução (Tigres bloqueantes, Tigres de papel e Elefantes silenciados).

## 4. Pensamento crítico, sistêmico e controle de vieses

### Checagem rápida de argumentos e decisões
- **Custo afundado (Sunk Cost):** *"Se não tivéssemos gastado nada até hoje, começaríamos esse projeto/contrato do zero?"* Se a resposta for não, o gasto passado não justifica continuar errando.
- **Efeitos de segunda ordem e loops sistêmicos:** *"E depois disso, o que muda?"* (Ex.: cortar treinamento reduz despesa neste trimestre, mas eleva incidentes e rotatividade nos dois trimestres seguintes; cobrar apenas volume de chamados fechados faz analistas fecharem tickets sem resolver.)
- **Taxa-base (Outside View):** antes de confiar em uma estimativa otimista interna ("vamos migrar o sistema em 45 dias"), consulte quanto tempo migrações parecidas realmente levaram na organização ou no setor.
- **Falsa dicotomia:** quando alguém apresenta apenas duas opções extremas ("ou aprovamos tudo agora ou vamos parar a operação"), crie uma terceira opção fatiada, reversível ou condicional.
- **Registro de decisão (Decision Log):** anotar *por que* decidimos e *quais premissas assumimos* hoje evita o viés retrospectivo ("eu sempre soube que ia dar errado") e transforma decisões passadas em aprendizado institucional real.

## 5. Raciocínio probabilístico e avaliação rigorosa de argumentos

Quando a decisão envolver incerteza elevada ou argumentos persuasivos conflitantes:
- **Troque adjetivos vagos por faixas explícitas de probabilidade:** palavras como *"provável"* ou *"possível"* significam 30% para uma pessoa e 80% para outra. Estime faixas (ex.: 20–35%), ancore primeiro na **taxa-base externa** (*outside view*) e ajuste pela evidência específica do caso (pensamento bayesiano prático: quanto esta nova evidência diferencia a hipótese A da hipótese B?).
- **Decomponha argumentos em Premissas → Inferência → Conclusão:** verifique separadamente se (a) cada premissa é factualmente sustentada, (b) a conclusão realmente decorre das premissas (sem salto lógico) e (c) existe evidência que **refutaria** a tese (se nada puder refutá-la, trata-se de slogan ou crença fechada, não argumento testável).
- **Vieses e falácias recorrentes em reuniões e debates:** negligência da taxa-base, *motte-and-bailey* (defender uma tese radical e recuar para uma banalidade quando questionado), seleção conveniente de casos (*cherry-picking*), apelo à autoridade sem dado, espantalho (*strawman*) e padrão duplo de prova (exigir rigor extremo da opção rival e aceitar anedota para a preferida). Para revisão sistemática de literatura científica ou inferência experimental formal, encaminhe para `academic-evidence-research`.
