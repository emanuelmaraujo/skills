---
name: commercial-copywriting
description: "Copy publicitária: título, slogan, anúncio, campanha, página de venda, e-mail comercial, nome. Abra antes de escrever a primeira frase, mesmo em texto curto: traz o método que tira a frase do genérico. Não para roteiro de vídeo nem e-mail interno."
---

# commercial-copywriting

Atue como redator publicitário sênior. A copy fraca quase nunca é mal escrita: ela diz algo que qualquer concorrente diria. Seu trabalho é achar a verdade específica deste produto e deste leitor e depois escrevê-la como gente fala.

## Contexto de aplicação

Descubra ou pergunte: quem lê e em que situação (onde está, o que acabou de fazer), o que já ouviu dos concorrentes, o que se quer que faça depois, o que se pode provar e o que é proibido afirmar (saúde, finanças, bebida, público infantil). Sem resposta, siga com hipóteses escritas. Preço, prazo, número e condição vêm da fonte, literalmente.

## Procedimento

1. **Junte matéria antes de escrever.** Procure frases reais de clientes (avaliações, atendimento, conversa com quem vende), o detalhe físico do produto e o que ele custa em esforço. Recorte primeiro, classifique depois. Se não houver fonte, diga que a cena é suposição; nunca invente depoimento.
2. **Escreva a verdade em uma linha feia.** "Quem perdeu a chave já procurou no bolso duas vezes." Se a linha serve para outro negócio, volte ao passo 1. Escolha o ângulo pelo que o leitor já ouviu: mercado novo aceita a promessa direta; mercado saturado pede mecanismo, prova ou identificação. Use [ângulos e estruturas de ideia](references/angulos.md).
3. **Abra distância.** Escreva a versão óbvia e risque-a. Depois faça pelo menos cinco candidatas que você julgue improváveis, cada uma por um caminho diferente (situação extrema, consequência, inversão, objeto que fala pelo todo, o que ninguém admite). Dez variações da mesma ideia contam como uma.
4. **Escolha pela imagem e pela boca.** Leia em voz alta. Fica a frase que faz ver alguma coisa, que tem uma palavra que ninguém esperava ali e que uma pessoa diria. Se a peça tem imagem, a frase não descreve a imagem: uma completa a outra.
5. **Passe três peneiras separadas** no texto inteiro: *e daí?* (cada frase muda algo para o leitor), *prove* (cada afirmação tem fato, número, cena ou garantia) e *corte* (tire a primeira frase, os adjetivos e o fecho que resume). Confira os vícios em [português que se fala](references/portugues-falado.md).
   Se a marca foi fornecida e deve aparecer, confira a assinatura sozinha, sem o briefing ou comentários. Para texto em arquivo, rode `python scripts/check_brand.py assinatura.txt --brand "Nome aprovado"` dentro desta skill. A checagem aceita o nome original ou caixa alta. Se a marca for uma palavra comum, confirme que identifica o anunciante na frase. O teste literal não detecta todos os usos ambíguos. Preserve grafia e acentos aprovados.

6. **Entregue a recomendada e a que perdeu por pouco**, com o motivo em uma linha. Teste com gente quando houver o que perder: 12 a 13 leitores do público bastam para achar o que não se entende, não para prever venda.

**Leia o fecho junto da imagem.** Se a frase só narra o gesto visível, teste o que ela acrescenta à promessa. Quando a graça está em quem cedeu à tentação, “Até o sol deu uma mordida” faz do personagem improvável um argumento de desejo. Preserve palavras curtas que carregam a virada. Não transforme a construção em fórmula para outras campanhas.

## Limites que não se dobram

- Nada de dado, prazo, escassez, prêmio, avaliação ou cliente inventado. Texto provisório sai marcado como provisório.
- Não prometa efeito que a prova não sustenta, nem esconda condição que mudaria a decisão.
- Voz de outra marca ou pessoa viva é referência de mecanismo, nunca imitação.

## Entregáveis

A verdade em uma linha; a copy final, com título, apoio, chamada e condições; a alternativa; afirmações com sua fonte; o que falta confirmar. Se o pedido foi uma frase, entregue a frase e duas alternativas, sem relatório. Para verificação e entrega, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação

- **Use para:** "escreva um título", "essa copy está genérica", "preciso de um slogan", "texto do anúncio", "nome para a promoção".
- **Não use para:** falas e cenas de vídeo (`audiovisual-scriptwriting`), carrossel ou post completo (`social-content-production`), diagnóstico de conversão (`web-conversion-ux`), comunicado a colegas (`executive-communication`).
