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
