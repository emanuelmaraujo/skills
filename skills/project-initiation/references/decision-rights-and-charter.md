# Direitos de Decisão, Stakeholders e Termo de Abertura

Referência sob demanda para `project-initiation`. Calibre o tamanho do documento ao risco do projeto: uma melhoria interna pequena pede 1 página; uma migração corporativa pede governança formal.

## 1. RACI para o trabalho, DACI para a decisão

**Princípio central:** *uma decisão com dois aprovadores não tem nenhum.* Quando dois gestores disputam a mesma decisão, divida-a em duas decisões distintas (ex.: a área de negócio decide *o que* entra em prioridade; TI decide *como* arquitetar dentro dos padrões de segurança).

- **RACI** (execução contínua): **R**esponsible (executa), **A**ccountable (dono único do resultado), **C**onsulted (opina antes, comunicação em duas vias), **I**nformed (comunicado depois).
- **DACI** (decisões críticas que costumam travar): **D**river (conduz levantamento e opções), **A**pprover (única pessoa com palavra final), **C**ontributors (fornecem dados e objeções), **I**nformed.

Separe explicitamente três papéis que pessoas confundem:
1. **Quem decide** (palavra final).
2. **Quem precisa ser consultado antes** (tem voz, mas não poder de bloqueio silencioso).
3. **Quem tem poder de veto objetivo** (ex.: segurança da informação ou compliance em requisito regulatório, com critério explícito e prazo de resposta).

## 2. Mapeie apenas as decisões que geram atrito

Não burocratize mapeando decisões triviais. Concentre a matriz nas decisões críticas onde o projeto realmente costuma travar:
- Alteração de escopo ou inclusão de demanda fora do combinado.
- Mudança de prazo ou contingência orçamentária.
- Aprovação de fornecedor ou exceção de arquitetura/segurança.
- Critério de Go / No-Go para entrada em produção.
- Aceite formal de encerramento e desativação do processo/sistema antigo.

Para cada decisão, registre: **fórum** (onde decide), **prazo de resposta** e **caminho de escalonamento** quando houver impasse.

## 3. Mapa inicial de stakeholders

Classifique partes afetadas por **influência na decisão** × **impacto sofrido pela mudança** (e postura inicial conhecida, nunca estereotipada):
- **Alta influência + alto impacto:** envolvimento ativo desde o desenho, validação de escopo e aceite.
- **Alta influência + baixo impacto operacional:** comunicação executiva concisa em marcos e decisões de risco/custo.
- **Baixa influência formal + alto impacto diário:** usuários-chave e operação precisam participar do diagnóstico e do piloto — ignorá-los garante resistência e gambiarras no go-live.

## 4. Qualidade de estimativas na abertura (Cone de Incerteza)

Nunca apresente uma estimativa inicial como compromisso cravado em pedra. Declare o nível de precisão:
- **Ordem de grandeza (ROM, ±50%):** fase de ideia/abertura inicial — suficiente para decidir se vale aprofundar, não para fixar data pública.
- **Estimativa de planejamento (±20–25%):** após levantamento de dependências e desenho de alto nível.
- **Compromisso executivo (±10%):** após escopo fechado, equipe alocada e dependências críticas confirmadas.

## 5. Critérios de pausa ou reavaliação (Kill / Pause gates)

Registre já na abertura em quais condições o projeto pausa para nova decisão do patrocinador — por exemplo: custo estimado ultrapassar +20% do orçamento aprovado, dependência regulatória ou de fornecedor atrasar além da janela tolerável, ou premissa central do business case ser invalidada no piloto.
