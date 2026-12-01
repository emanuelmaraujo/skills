# Revisão de artes exportadas

| Passagem | Evidência |
| --- | --- |
| Integridade | Abra ou decodifique todos os arquivos, confira ordem, dimensões efetivas e proporções. Teste páginas cortadas, imagens ausentes, perfil e transparência quando exigidos. |
| Consumo | Veja a folha de contato e cada exportação em largura de telefone, recorte real ou escala física. Verifique reconhecimento da promessa, pausa para leitura, palavras truncadas e CTA fora da zona segura. |
| Detalhe | A 100%, inspecione linhas de base, espaçamento, margens, recorte, halos, compressão e colisões. Meça contraste dos pixels na região efetiva do texto sobre o fundo mais adverso. |
| Conteúdo | Confira copy e dados com a fonte aprovada. Revise ortografia, moeda, datas, tamanhos, negações, condições, ordem dos slides e elementos de marca. |
| Correção | Para cada problema, preserve a evidência anterior e reproduza a inspeção com mesmo recorte, escala e fonte no arquivo final. |

Use Pillow, ImageMagick ou ferramenta de edição para folha de contato. Metadados e OCR podem priorizar regiões; inspecione falsos positivos, especialmente em tipografia expressiva e texto sobre fotos. Uma marcação de objetos fora do canvas é útil em fontes estruturadas; combine-a com o render para detectar máscaras, fontes substituídas e problemas de leitura.

Classifique preço incorreto, produto diferente, texto crítico omitido e arquivo inválido como impedimentos de entrega. Localize problemas com coordenada ou recorte e indique a correção. Para avaliar diferença estética, compare sob as mesmas condições e associe preferência a objetivo, público e problemas observáveis. Use prova física, preview na superfície ou confirmação de destino sempre que esses itens determinarem aceitação.

Para uma folha de contato local, execute `python scripts/contact_sheet.py prova.png slide-01.png slide-02.png` a partir da pasta da skill, com Pillow disponível. Informe os arquivos em ordem e escolha um caminho de saída novo. O utilitário aplica orientação EXIF, preserva a escala relativa de cada peça na célula e rotula dimensões.

## Zonas seguras

Registre por exportação um contrato JSON com `assets` contendo `file` (nome do arquivo ao lado do manifesto), `size` ([largura, altura]), `safe` ([esquerda, topo, direita, base]), `critical` (rótulo → caixa medida) e, quando aplicável, `blocked` (lista de caixas de stickers ou overlays). Coordenadas em pixels do render, com borda direita e base exclusivas. Use caixas do layout final ou meça sobre o arquivo. Confirme a máscara visual atual e teste os recortes mais restritivos separadamente.

Execute `python scripts/social_preflight.py caminho/preflight.json --overlays caminho/provas` a partir da pasta da skill, com Pillow disponível e um diretório novo para as provas. O status é 0 sem divergências, 1 com achados e 2 para entrada inválida. As provas sobre o render são diagnósticas. Inspecione cortes de produto, contraste local, preços e acentos visualmente.
