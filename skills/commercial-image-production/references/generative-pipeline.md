# Pipeline de geração: recurso, custo, trava de estilo e procedência

Carregue quando a imagem (ou o vídeo curto) for gerada ou editada por modelo. Vale para qualquer fornecedor: o
procedimento não depende de um modelo específico, e o fornecedor muda mais rápido que o método.

## 1. Descubra o que já está pago, antes de gerar

1. Liste os caminhos disponíveis nesta sessão e o que cada um cobra: CLI de agente com gerador incluído na assinatura
   (por exemplo, o subagente `image-generator` do Antigravity, que usa Nano Banana), conectores de geração
   (OpenArt, Higgsfield, Adobe Firefly, Figma, Canva, ElevenLabs), API paga com chave, ferramentas locais (Blender,
   FFmpeg, modelos locais).
2. Para cada um, leia o saldo e o custo por item na própria ferramenta (`balance`, `model_cost`, `get_account_type`,
   página de plano). Não estime de memória: preços e cotas mudam.
3. Ordem padrão: o que já está incluído na assinatura, depois créditos gratuitos, depois local, e só então pago.
   **Custo novo exige autorização explícita**, com valor por item e total previsto. Plano pago por uso (payg) conta
   como pago.
4. Uma geração por pedido. Sem repetição automática: repetir uma chamada inicia e cobra outra. Antes de pedir de novo,
   diga o que falhou na anterior.

## 2. Direção e trava de estilo

- Escreva o prompt como direção de fotografia ([fluxo de imagem](image-workflow.md)): posição nos terços, luz, matéria,
  lente, espaço negativo reservado para a tipografia e a lista do que **não** pode aparecer (texto, logotipos, pessoas,
  mãos).
- **Trava de estilo:** anexe 1–3 imagens aprovadas do próprio projeto como referência **só de estilo** (material,
  paleta, luz) e diga que composição e objetos são novos. Peça ao modelo que não copie a composição.
- Registre o prompt que o modelo realmente recebeu. Subagentes reescrevem o pedido, e o prompt final é o que conta.

## 3. Passes derivados (profundidade, recorte, variações)

- Um mapa de profundidade, máscara ou plano separado pedido ao modelo vem de **outra** geração e pode chegar
  desalinhado. Sobreponha as bordas (Sobel) da imagem ao mapa: as silhuetas precisam coincidir. Se não coincidirem,
  descarte, e só então tente uma vez mais.
- Para profundidade de foto real, prefira um estimador com licença comercial (Depth Anything V2 **Small** é
  Apache-2.0; Base e Large são CC BY-NC). Para render, use o passe de profundidade do próprio render.
- O uso do mapa na web está em `web-motion-engineer`, referência *depth from stills*.

## 3b. Decomposição em camadas para cenas 2.5D

Uma cena 2.5D precisa de planos separáveis. Faça a decomposição por edição, a partir de uma prancha aprovada:

1. **Prancha de referência:** um plano completo, com o espaço negativo do texto já previsto. Ela trava luz, matéria e
   câmera de todas as outras imagens.
2. **Objeto com alfa nativo:** peça "PNG com fundo totalmente transparente, sem chão nem sombra projetada". Confira
   num fundo escuro e num claro: alfa real, borda limpa e cor de fundo vazando nos pixels transparentes, que vira halo
   numa página escura. Recolha o alfa 1 px e zere a cor onde o alfa é 0.
3. **Plano limpo:** a mesma prancha, "remova os objetos e complete o chão". Recomponha plano e objeto e compare com a
   prancha: um pequeno deslocamento é normal e some quando as camadas se movem.
4. **Profundidade:** uma edição da prancha em escala de cinza (perto = claro), alinhada por bordas (seção 3), depois
   dilatada para a borda próxima não amostrar o fundo.
5. **Folha de objetos:** vários objetos pequenos numa mesma geração (grade 2×3, separados, fundo transparente) mantêm a
   consistência entre si e custam uma geração. Separe por componentes conexos do alfa e confira a contagem; se dois
   objetos se tocarem, gere-os de novo separados.
6. **Máscara:** quando a ferramenta não aceita máscara como parâmetro, descreva a região na edição ("só o terço
   direito"). Diga no registro que foi máscara por descrição, não máscara rígida.

Com a API do Nano Banana 3 (`gemini-api` CLI, Apache-2.0), há parâmetros próprios para isso: `--background
transparent`, `--mask`, `--task svg_layering`, `--image-size` até 8K e várias referências. Ela exige chave paga e não
tem cota gratuita (em 12/12/2026: US$ 0,0336 a 1K, 0,0504 a 2K, 0,113 a 4K e 0,3402 a 8K por imagem; lote pela
metade). Confira o preço na página do fornecedor no dia, e use esse caminho só com autorização de custo (seção 1).

**Cota esgotada no meio do lote** (HTTP 429): pare o lote, registre o que já saiu e quando a cota renova, e continue o
trabalho com substitutos **marcados como temporários**, nunca publicados como finais. Retome depois da renovação, sem
repetir pedidos que já tiveram resultado.

## 4. Resolução e entrega

- Descubra a resolução **nativa** da saída (pela ferramenta ou pelo arquivo, não pelo pedido). Um "1920×1080"
  entregue pode ser 1344×756 ampliado. Publique na nativa ou abaixo, em AVIF e WebP com `srcset`, e declare onde a
  imagem fica macia (telas HiDPI grandes).
- Guarde o master original (JPEG/PNG da ferramenta) fora da pasta pública. Publique só os derivados.

## 5. Procedência e direitos

Para cada imagem publicada, registre num arquivo do projeto (fora de `public/`): ferramenta e modelo, data, custo
(ou "dentro da cota da assinatura"), imagens de referência usadas, prompt final, passes derivados e as checagens
feitas. Confira os termos do fornecedor para uso comercial. Imagem gerada que possa passar por registro real é
identificada como gerada.

## 6. Kits de fornecedor

Skills e demos oficiais de um fornecedor (por exemplo, `nano-banana-parallax` do google-gemini/demolab, Apache-2.0)
são boas fontes de procedimento: planos com canal alfa, palco fixo com overscan, ganchos de QA por URL (`?p=`),
checagem de contraste. Adapte as ideias e cite a fonte; não torne a chave paga dessa API um requisito do fluxo.
