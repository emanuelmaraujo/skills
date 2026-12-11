# Protocolo de revisão e rubrica

Para quem julga uma peça visual que **não** fez. Se você fez a peça, não é o revisor: passe as imagens a um agente novo, a outro modelo ou a uma pessoa. Se nada disso existir, registre `"reviewer": "self"` e avise que não houve revisão independente.

## O que o revisor recebe

Só: as imagens exportadas, o briefing, os fatos aprovados, a marca, o relatório do `visual_gate.py` e este arquivo. **Não** recebe a defesa do autor, rascunhos, nota anterior nem o parecer de outro revisor. Saber o que o autor pretendia faz o revisor enxergar a intenção no lugar do resultado.

Texto para abrir um subagente novo:

> Você não fez esta peça e não sabe quem fez. Abra cada imagem em `[pasta]` inteira e as faixas `proof/phone-*.png`. Leia `[briefing]`, `[fatos]`, `[marca]` e o protocolo em `[este arquivo]`. Siga o protocolo na ordem e grave `review.json` em `[pasta]`. Não edite a peça. Parta de "ainda não está pronta" e deixe a evidência convencer você.

## Ordem de trabalho

1. **Descreva antes de julgar.** Olhe a capa por 2 segundos e escreva o que viu, o que entendeu e o que lembraria amanhã. Depois leia o briefing. Se o seu relato não bate com o objetivo, isso já é um achado.
   Se vier também uma abertura alternativa, compare as duas antes de ler o briefing, sem perguntar qual é a "oficial": qual para o dedo e qual você entende? Se a peça entregue perder nas duas, é P1 e a recomendação é recuperar o que a outra tem.
2. **Percorra todas as telas.** Uma frase por tela: o que ela acrescenta que a anterior não tinha. Tela sem resposta é P1.
3. **Aplique os testes** de [tese visual](visual-thesis.md): troca, silêncio, distância, recontar e segunda metade. Cubra também o logo: ainda se reconhece a marca?
4. **Confira fato por fato** contra a fonte, inclusive o que um gráfico, seta ou ícone afirma sem texto (escala, ordem, causa).
5. **Cace defeitos** em 100% e na largura do celular. Três que nenhuma medição vê, e que já foram publicados: (a) **marca de terceiro errada**: confira cada logo e nome contra a página oficial, porque ferramentas de nome parecido têm donos diferentes; (b) **texto encostando na arte** por descuido; sobreposição que é ideia é legível, repete-se com intenção e não corta letra; (c) **imagem pequena esticada**, com blocos ou borrão em parte do quadro. Leia as exceções (`exemptions`) que o autor declarou: cada uma se justifica a olho?
6. **Compare com as vizinhas.** Se vierem peças recentes da marca, diga o que esta repete (estrutura, figura, abertura, meio) e se um estranho notaria que são do mesmo autor. Repetir a fórmula sem série assumida é P1.
7. **Só então pontue.**

## Severidade

- **P0:** fato errado ou inventado; logo ou nome de outra empresa no lugar do certo; recompensa anunciada que não existe; simulação, mockup ou imagem gerada passando por real; texto essencial ilegível; fonte ou marca trocada; peça quebrada; ausência de ideia (a peça serve para qualquer marca e não é um template recorrente).
- **P1:** gancho que não para ninguém; pergunta da capa que nenhuma tela explica; símbolo-clichê da categoria no lugar de uma ideia; tela que repete a anterior ou vira slide de apresentação; ilustração que só decora; hierarquia em disputa; nota importante pequena demais; CTA sem relação com a história.
- **P2:** ajuste fino: some se o leitor não for avisado.

Tela de lista, caixas ou números soltos no meio de uma peça social é **P1**, não P2. Se a nota ficar abaixo de 80, algum P1 explica o porquê: escreva-o. Nota baixa só com P2 é parecer contraditório, e o `release` o recusa.

Uma escolha incomum que serve à ideia não é defeito. E o contrário também vale: não promova defeito a intenção. Se você se pegar escrevendo "parece deliberado", procure a prova na peça; sem prova, é defeito. Aponte no máximo os achados que mudam o resultado, com arquivo, região, o que se vê e o que isso causa.

## Rubrica (100 pontos)

| Chave | Peso | 0,5 | 0,8 | 0,95 |
| --- | --- | --- | --- | --- |
| `art_direction` | 20 | Correta e genérica: o visual que qualquer pedido parecido geraria | Ideia visual própria, bem executada na maior parte da peça | Uma imagem que explica o ponto sozinha e que ninguém mais faria assim |
| `composition` | 15 | Tudo no mesmo lugar e peso | Foco claro; ritmo varia com a função | Tensão e vazio trabalham para a ideia; cada quadro seria um bom cartaz |
| `hook_narrative` | 15 | Anuncia o tema | Dá um motivo específico para continuar, e cada tela avança | A abertura cria uma pergunta que só o fim responde |
| `brand` | 10 | Logo e cor aplicados | Voz, tipografia e gesto coerentes | Reconhecível sem o logo |
| `typography` | 10 | Legível, sem voz | Voz adequada, hierarquia e quebras cuidadas | A tipografia é parte da ideia |
| `visual_elements` | 10 | Ícones, caixas e enfeites | Elementos autorais com função | O elemento demonstra o argumento |
| `facts` | 10 | Correto, sem fonte ou contexto | Tudo rastreável e rotulado | Preciso até nas ressalvas e na escala dos gráficos |
| `technical` | 5 | Defeitos visíveis | Limpo | Impecável em 100% |
| `platform` | 5 | Formato certo | Usa o espaço e o gesto da plataforma | Só funcionaria tão bem ali |

Use a escala inteira. A maior parte do trabalho competente fica entre 0,55 e 0,75; 0,8 ou mais exige dizer **o que se vê** que sustenta a nota. Nota não compensa P0.

**Corte.** O `release` pede 70 no nível `standard` e 80 no `high`. 90 é a referência de excelência, não o corte: na calibração, peças boas e publicáveis ficaram entre 70 e 78 com revisores diferentes, e a mesma peça subiu cerca de 10 pontos só por aparecer ao lado de uma ruim. Quem quiser exigir 90 declara `min_score`. Nunca suba a nota para passar: corrija a peça ou entregue como bloqueada.

**Pesos por tipo** (em `weights`, sempre somando 100; diga o motivo): peça institucional ou educativa pode passar pontos de `art_direction` para `facts`; template recorrente, para `brand`; cartaz único pode zerar `platform`. `facts` nunca cai abaixo de 10.

Uma nota dada por modelo é opinião com evidência, não medida: revisores automáticos variam muito entre si, preferem a primeira imagem que veem e tendem a elogiar falhas. Por isso, ao comparar duas versões, mostre o par nas duas ordens e só conte a preferência que se mantém. Em peças de nível `high`, use dois revisores que não leem um ao outro; se divergirem em 10 pontos ou mais, resolva pelas evidências, não pela média.

## `review.json`

```json
{
  "reviewer": "independent-agent",
  "first_look": "o que vi e entendi em 2 segundos",
  "sha256": {"entrega/01.png": "copie de sha256 no relatório do visual_gate"},
  "findings": [{"severity": "P1", "where": "entrega/03.png, centro", "what": "o que se vê e o que causa", "status": "open"}],
  "by_eye": "como conferi o que está em not_checked",
  "scores": {"art_direction": {"score": 0.7, "evidence": "o que se vê na peça que justifica a nota"}}
}
```

`reviewer` aceita `independent-agent`, `other-model`, `human` ou `self`. Só o revisor escreve aqui, e só ele marca um achado como `fixed`, depois de conferir o arquivo novo. Quando o autor decide manter um P1, responde no próprio `gate.json`: `"accepted": [{"finding": "trecho do achado", "reason": "motivo"}]`. O `release` mostra essa discordância como limite, para a pessoa decidir.

Se os arquivos mudaram depois do parecer, depende do que foi achado:

- **Em `standard`, sem P0:** não chame o revisor de novo. Corrija, meça, olhe as telas alteradas e declare cada uma no `gate.json`: `"fixed_after_review": [{"file": "entrega/03.png", "finding": "trecho do achado", "fix": "o que mudou, em uma frase"}]`. O `release` libera com essa ressalva à vista.
- **Com P0, nota abaixo do mínimo ou em `high`:** o parecer anterior não vale e o mesmo revisor confere de novo.

A reconferência é curta: o mesmo revisor verifica os P0 e P1 dele, olha as telas que mudaram e o conjunto em `phone-*.png`, e atualiza achados, notas e `sha256`. Um revisor novo a cada rodada encontra gosto novo, não defeito novo.
