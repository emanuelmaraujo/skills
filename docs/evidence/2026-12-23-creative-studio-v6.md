# Creative Studio V6: evidência

Trabalho na branch `feat/creative-studio-v6`, a partir de `c7c7b0b`. Um teste por versão e por pedido (n=1): os resultados são observações, não taxas. Protocolo congelado antes da primeira execução em [`evals/creative/studio/PROTOCOL.md`](../../evals/creative/studio/PROTOCOL.md).

## Resumo

No holdout, as skills novas venceram com clareza em texto comercial e em filme 3D. Não venceram em cartaz nem em apresentação. O ajuste feito depois da derrota no cartaz reduziu custo e tempo, mas não mudou o resultado contra "sem skills".

## Causas encontradas na auditoria

1. A biblioteca tinha muitos inspetores e poucos instrumentos: sabia reprovar uma peça, não ajudava a fazê-la.
2. O meio padrão era HTML ou SVG exportado como imagem, qualquer que fosse a ideia.
3. Ferramentas instaladas passavam despercebidas (o Blender fica fora do PATH).
4. Ninguém era dono de texto comercial, roteiro, som, cena 3D e montagem.
5. O roteador não tinha nenhuma intenção criativa.
6. O benchmark anterior não enxergava filme nem som.
7. Processo a mais aumentou custo sem melhorar a peça. O holdout confirmou isso no cartaz.
8. Instrumento com começo trabalhoso é ignorado: um agente leu a ferramenta de filme e refez tudo por conta própria. Os pontos de partida executáveis resolveram isso na rodada seguinte.
9. As descrições de 96 skills somam cerca de 22 mil caracteres, para um espaço de listagem de cerca de 8 mil. Instalar tudo continua não recomendado; use um perfil ou `focus`.

## O que mudou

- **Cinco skills novas:** `commercial-copywriting`, `audiovisual-scriptwriting`, `sound-design-and-audio-production`, `3d-scene-and-motion-production` e `video-editing-and-post-production`.
- **Não viraram skills:** personagem 2D ficou em `code-driven-motion-storytelling`; ilustração, tipografia, arte generativa e embalagem ficaram em `graphic-design-production`; narrativa de apresentação ficou em `executive-presentation-design`. `web-3d-experience-builder` e `3d-asset-preflight` seguem independentes.
- **Instrumentos:** filme 2D com ponto de partida e auditoria (`film.py`), síntese e mixagem de som (`soundkit.py`), execução do Blender (`blender_run.py`), montagem, matéria gráfica (`ink.js`) e visualização de `.pptx` sem Office (`pptx_preview.py`).
- **Roteamento e fluxo:** intenções criativas e `workflows/creative-production.json`. Os agentes `creative-director` e `visual-critic` passaram a cobrir filme, apresentação e texto.
- **Depois do holdout:** peça avulsa deixou de exigir revisor e arquivos de revisão (nível `single` em `creative-gates.md`).
- Referências, licenças e decisões sobre ferramentas: [biblioteca de referências](../creative-reference-library.md).

## Benchmark

Versões: `none` sem skills; `current` = `c7c7b0b`; `new` = `755df4a`; `new3` = `87a2523`. Mesmo modelo, máquina, ferramentas e limites. Nenhuma intervenção humana. O campo `revision` dos registros brutos mostra a branch de trabalho, não a versão testada; valem as revisões acima.

Dois juízes (Claude e Codex) viram cada par às cegas nas duas ordens. "2 de 2" é preferência mantida quando a ordem se inverte; "dividido" conta como empate.

| Pedido (holdout) | Contra | Claude | Codex |
| --- | --- | --- | --- |
| Encanador, texto | sem skills | **nova 2 de 2** (68,0–59,2; 71,6–59,9) | **nova 2 de 2** (73,8–63,5; 75,5–66,2) |
| Encanador, texto | atual | **nova 2 de 2** (67,4–60,2; 68,1–62,1) | **nova 2 de 2** (75,4–66,8; 76,7–71,2) |
| Pião, filme 3D | sem skills | **nova 2 de 2** (67,6–53,9; 70,4–55,0) | **nova 2 de 2** (76,0–66,8; 74,1–67,5) |
| Coral, cartaz | sem skills | nova perde 2 de 2 (66,7–75,3; 65,6–73,4) | nova 2 de 2 no voto, com nota menor (79,1–81,8; 74,5–79,0) |
| Coral, cartaz | atual | nova perde 2 de 2 (67,5–70,2; 64,8–66,9) | dividido |
| Escola, slides | sem skills | nova 2 de 2, por pouco (67,7–65,4; 65,2–63,4) | dividido |
| Escola, slides | atual | nova perde 2 de 2 (65,4–67,1; 63,8–67,2) | nova perde 2 de 2 (67,5–67,5; 66,9–71,2) |

`current` não rodou no pião, decisão tomada antes dos resultados para caber no teto de gasto.

**Cartaz refeito após o ajuste (`new3`).** O pedido já era conhecido, portanto isto é desenvolvimento e não prova. Contra o atual, dividido nos dois juízes. Contra "sem skills", perde 2 de 2 no Claude (67,2–75,9; 63,8–71,9) e fica dividido no Codex. O custo caiu de US$ 2,05 para US$ 1,12 e o tempo de 449 s para 249 s.

**Desenvolvimento (`padaria`, filme 2D).** A primeira versão nova perdeu para "sem skills" 2 de 2. Depois dos pontos de partida executáveis, venceu 2 de 2 (67,9–62,8; 69,5–60,3), só com o juiz Claude. Os números de um pedido usado para ajustar as skills não provam generalização.

### Leitura

- **Repetição não resolvida.** Os quatro cartazes do coral, com ou sem skills, chegaram à mesma ideia: título que ecoa, letra condensada, fundo escuro e laranja.
- **Ativação falhou na escola.** A versão nova não abriu nenhuma skill, então essa derrota não mede o conteúdo novo de apresentações. No encanador, foi a versão atual que não abriu nenhuma.
- **Processo não é qualidade.** No cartaz, boa parte da sessão foi para arquivos de revisão.
- **As notas ficam entre 60 e 80.** Na régua usada, 70 é profissional e 85 é portfólio. Nenhuma peça chegou a 85.

### Custo

Valores informados pela ferramenta como equivalentes de uso da assinatura; nenhuma API foi contratada.

| Pedido | sem skills | atual | nova |
| --- | --- | --- | --- |
| Encanador | US$ 0,17 · 34 s | US$ 0,29 · 48 s | US$ 0,27 · 32 s |
| Escola | US$ 0,47 · 118 s | US$ 0,89 · 177 s | US$ 0,59 · 126 s |
| Coral | US$ 0,68 · 129 s | US$ 1,59 · 317 s | US$ 2,05 · 449 s |
| Pião | US$ 2,38 · 1.759 s | não rodou | US$ 2,62 · 2.457 s |

Total das 16 execuções: US$ 21,26. O custo dos juízes não foi registrado.

### Defeitos do próprio benchmark

- O pedido chegava cortado ao Codex: no Windows, o argumento terminava na primeira quebra de linha. Os 14 primeiros vereditos dele ficaram sem nota, foram descartados e refeitos com o pedido inteiro. Nesses votos descartados, em prosa e sem o pedido, o Codex preferiu "sem skills" e o atual no cartaz, 2 de 2 cada; a rodada válida ficou mais favorável à versão nova nesse caso. O defeito está em `judge.py`, que também serviu a rodadas anteriores com Codex; elas não foram reavaliadas.
- As sessões enxergavam as instruções globais do usuário, igualmente em todas as versões.
- Juízes veem quadros, faixas e medições; não assistem ao filme nem ouvem o som.
- Um dos juízes é do mesmo fornecedor do agente que fez as peças.

## Portabilidade

Sete pedidos de seleção por agente, uma vez cada: Codex 5 de 7 (não abriu skill para o título comercial nem para a checagem de MP4), Antigravity 7 de 7 (com skills a mais em dois). Gemini CLI: BLOCKED, não instalado.

## Regressões

Resultado da suíte e dos validadores na seção de verificação abaixo. A falha que existia antes (fixture fora do git) foi corrigida.

- `exec-sound-sync` é nova: o verificador aprova uma trilha sincronizada (8 de 8) e reprova a mesma com 200 ms de atraso (3 de 8). SKIP: ainda não foi executada com agentes.

## Verificação

- `python -m unittest discover -s tests`: 225 testes, 0 falhas, 16 pulados (no conteúdo do commit `87a2523`).
- `validate_skills.py`: 96 pacotes, 0 erros. `workflows.py validate`: 6 manifestos, 0 erros.
- `lint-activation`: só os dois pares acima de 0,30 que já existiam antes deste trabalho.
- `lint-references`: 258 referências auditadas, 40 apenas consultivas.

## Limites

- Ninguém ouviu nenhum áudio. Volume, pico e sincronia foram medidos.
- O `.pptx` não foi aberto no PowerPoint: BLOCKED, sem Office nesta máquina.
- A versão com ferramentas pagas de geração não rodou: exigiria gasto não autorizado.
- O filme `acorde` tem abertura parada.

## Recursos

Removido: 16 pastas temporárias das execuções, cópias exportadas das versões e quadros intermediários do pião. Preservado em `build/v6` (fora do git): peças, registros, vereditos e os quadros do `acorde`, que levaram 80 minutos para renderizar. Nenhum contêiner, imagem, rede ou volume foi criado, parado ou removido por este trabalho. Nada foi instalado.
