# Direção de imagem comercial e fluxo híbrido

## 1. Gramática de luz, matéria e espaço negativo

Decida a sensação física da imagem antes de ajustar parâmetros técnicos:
- **Luz solar dura / recortada:** cria planos gráficos de alto contraste e sombras arquitetônicas que funcionam como contêineres naturais de leitura para títulos e preços — sem precisar inventar barras escuras no pós-processamento.
- **Luz rasante (lateral ou baixa):** revela granulação, tecido, cerâmica, pintura fosca e serrilhas mecânicas; ideal para planos macro que comprovam qualidade tátil sem precisar escrever adjetivos.
- **Luz ampla e difusa + rebatedores escuros/claros:** controla reflexos em vidro, metal polido e embalagens brilhantes, mantendo o volume legível.
- **Enquadramento orientado à composição:** deslocar o produto para o terço direito ou inferior-direito libera 40–50% de espaço negativo contínuo (parede, céu, sombra profunda ou pedra) onde a tipografia entra com autoridade editorial.

## 2. Escolha do fluxo: híbrido vs. integral vs. captação

| Cenário | Abordagem recomendada | Trade-off principal |
| --- | --- | --- |
| Campanha de varejo, social ou anúncios com preço, validade e múltiplos formatos | **Híbrido:** foto/cena limpa sem texto + tipografia e oferta em camada editável (HTML/CSS/SVG) | Preserva a cena e o produto intactos quando preço, data ou idioma mudam; texto sempre nítido em celular. |
| Cartaz editorial único onde o lettering precisa habitar fisicamente a luz da cena | **Geração/edição integral** ou **extração do lettering** em camada transparente sobre a foto original | Integração expressiva máxima, mas texto achatado exige cuidado redobrado em acentos pt-BR e miniatura. |
| Produto real com rótulo, tipografia de embalagem ou geometria patenteada | **Fotografia real / captura aprovada** (com eventual extensão controlada de cenário/fundo protegendo a máscara do produto) | Garante fidelidade jurídica e comercial do SKU; nunca regere o rótulo por inferência. |
| Série de peças (carrossel, Story + macro, feed) | **Imagem âncora:** aprove o primeiro enquadramento (luz, cor, textura, grão) e use-o como referência direta das demais cenas | Mantém unidade de campanha como se tudo tivesse saído do mesmo dia de estúdio. |

## 3. Como estruturar um briefing visual ou prompt de direção

Descreva a cena de forma narrativa e fotográfica, nunca como pilha de chavões (*"ultra realistic, 8k, premium, trending"*):
1. **Sujeito e invariantes:** descreva forma, cor, acabamento, detalhes fixos e o que **não** pode mudar em relação à foto de referência (ex.: ausência de rótulo, formato da alça, serrilhas verticais da tampa).
2. **Geometria do quadro e espaço de texto:** especifique proporção (9:16, 4:5, 1:1), posição exata do objeto (ex.: terço inferior direito sobre rocha basáltica) e onde o fundo deve permanecer calmo para receber tipografia.
3. **Iluminação e ótica:** direção da luz, dureza da sombra, distância focal aparente, profundidade de campo e textura fílmica sutil.
4. **Separação explícita em múltiplas referências:** quando o motor receber mais de uma imagem de referência (ex.: Imagem 1 = produto ou pessoa; Imagem 2 = cenário, iluminação ou material), declare explicitamente o que herdar e o que **ignorar** de cada referência para impedir contaminação de paleta, estilo ou rótulo entre elas.
5. **Exclusões objetivas** (quando o motor suportar): sem texto, sem letras, sem marcas d'água, sem rótulos inventados, sem alisamento artificial de textura ou bokeh falso quando o estilo pedir nitidez arquitetônica.

## 4. Integração, recorte e checagem de defeitos

- Em recortes compostos sobre outro fundo, teste as bordas em fundo claro e escuro, verifique vãos internos (alças, cabos) e construa sombra de contato coerente com o ângulo real da luz.
- Mantenha coerência de ruído/grão, temperatura de cor e nitidez entre produto e ambiente.
- Antes de encerrar, amplie a 100% para detectar halos, duplicação de peças, distorção de simetria, blocos de compressão em áreas lisas de cor e qualquer texto fantasma gerado pelo modelo.
