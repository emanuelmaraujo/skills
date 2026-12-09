# Protocolo de inspeção visual, factual e técnica

## Passagens de revisão

| Passagem | O que verificar e como evidenciar |
| --- | --- |
| **1. Integridade do arquivo** | Abra ou decodifique todos os arquivos; confira ordem, dimensões efetivas, proporção, transparência/perfil de cor e ausência de páginas cortadas ou fontes substituídas. |
| **2. Escala de consumo (~360 px / tamanho físico)** | Veja a folha de contato e cada arte na largura real do celular (ou escala impressa). Registre o 1º/2º/3º olhar em 2 segundos, legibilidade de corpo e condições, e proteção contra UI da plataforma ou recorte da grade (ex.: 4:5 → 3:4). |
| **3. Direção de arte & anti-clichê** | Julgue integração foto-grafismo, kerning, colisões entre grafismos e letras, excesso de peso/ruído e presença de *tells* de template. Distinga explicitamente **decisão expressiva deliberada** de **defeito real** e de **preferência pessoal**. |
| **4. Detalhe a 100%** | Inspecione recortes, halos, sombras de contato, artefatos de compressão em áreas lisas de cor, alinhamento óptico e contraste medido sobre o fundo mais adverso atrás do texto. |
| **5. Auditoria factual (omissões + invenções)** | Confronte cada texto visível (e quadros de vídeo) com o briefing aprovado: preço, moeda, data, condições, volume/unidade SI (`mL`, `g`, `kg`), descrição completa do produto e CTA. Trate **tanto omissão de atributo obrigatório quanto atributo inventado** (material, vedação, SKU fictício, benefício sem prova) como **P0**. |
| **6. Correção e reteste** | Preserve a evidência anterior, corrija no mestre editável e repita a inspeção no arquivo reexportado na mesma escala. |

## Classificação de achados

- **P0 (Bloqueante):** preço/data/condição incorretos, atributo obrigatório omitido, alegação/material/SKU inventado, produto deformado, texto ilegível em 360 px, corte quebrado ou arquivo inválido.
- **P1 (Enfraquece a peça):** colisão de elemento gráfico com letra, quebra de continuidade fotográfica, clichê de template que derruba percepção de marca, kerning que funde palavras, ritmo/abertura fracos.
- **P2 (Polimento):** micro-ajuste de margem, respiro fino de botão, limpeza de artefato discreto em área secundária.

Nunca resuma a revisão a uma nota: a lista cirúrgica de P0/P1/P2 aponta o que melhorar e o que manter. A pontuação da [rubrica](review-protocol.md) só vale com evidência por critério e depois dos achados.

## Utilitários locais

- **Gate visual:** `python scripts/visual_gate.py doctor | inspect gate.json [--export] | release gate.json`. Precisa de Pillow e numpy; as checagens de DOM precisam do Playwright para Python com qualquer Chromium, Chrome ou Edge. Uma escolha deliberada se declara no próprio elemento com `data-gate-ok="bleed overlap small contrast font"` e aparece no relatório como exceção a ser julgada. Os limites numéricos são filtros, não gosto: passar neles não quer dizer que a peça é boa.

- **Folha de contato:** a partir da pasta da skill (com Pillow disponível, 360 px por peça), execute `python scripts/contact_sheet.py prova.png slide-01.png slide-02.png` informando os arquivos em ordem e um caminho de saída novo. O script aplica orientação EXIF, preserva escala relativa e rotula dimensões.
- **Zonas seguras:** registre um manifesto JSON com `assets` contendo `file`, `size` (`[largura, altura]`), `safe` (`[esquerda, topo, direita, base]`), `critical` (rótulo → caixa medida) e `blocked` (caixas de stickers/overlays). Execute `python scripts/social_preflight.py caminho/preflight.json --overlays caminho/provas`. Status `0` = sem divergências, `1` = achados, `2` = entrada inválida. Lembre-se: a checagem geométrica é **diagnóstica** — formas, fotografia e tipografia sangrada podem ultrapassar a zona segura intencionalmente; o que importa é proteger texto essencial, produto e CTA.
