# Revisão Crítica V2 — Experimento Controlado (A/B/C/D) e Showcase Híbrido (Campo Aberto)

Este diretório arquiva o segundo experimento controlado de direção criativa e a suíte flagship resultante após a revisão das 7 skills visuais e audiovisuais do catálogo.

## 1. Experimento controlado (A/B/C/D) + Comparação separada de pipeline (E)

- **Condições controladas (A, B, C, D):** 4 subagentes independentes e isolados, mesmo modelo, mesmo briefing da campanha fictícia **Campo Aberto** (garrafa térmica laranja de 600 mL, tampa de rosca preta, R$ 89,90 até 15/12/2026 enquanto durar o estoque, CTA *"Confira a oferta"*), mesma fotografia congelada (`../social-campaign-lab/campo-aberto.jpg`) e mesma stack de renderização (**HTML/CSS/SVG + Playwright Chrome + Google Fonts OFL + FFmpeg**, 1080×1920 estático e 540×960 @ 24 fps 8 s MP4 com áudio sintetizado).
- **Comparação separada de pipeline (E):** mesmo briefing e mesma abordagem criativa V2, mas com direção fotográfica editorial assistida por IA a partir da referência do produto (`assets/hero-photo.jpg` e `assets/macro-cap.jpg`, sem texto embutido) + tipografia/oferta editáveis em HTML/CSS/SVG.
- **Avaliação cega independente:** um quinto subagente atuando como Diretor de Arte e Motion Director independente avaliou as pranchas anonimizadas (`#304`, `#518`, `#729`, `#841` e depois `#962`), em escala rigorosa de 1 a 5 por dimensão e triagem cirúrgica `P0/P1/P2`, sem conhecer os códigos nem as instruções de origem.

| Ranking | Condição | Código cego | Personalidade & Orig. | Tipografia & Comp. | Foto + Grafismo | Arco Audiovisual | Clareza & Precisão | Total |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1º** | **C · Protótipo experimental V2** | `#729` | **4** | **4** | **4** | **4** | 3 *(omitiu "tampa de rosca preta")* | **19/25** |
| **2º** | **B · Referências externas originais** | `#518` | 3 | **4** | 3 | 3 | **4** *(100% preciso; P0 no end-card vetorial)* | **17/25** |
| **3º** | **A · Skills atuais antes da V2** | `#841` | 2 | 3 | 2 | 3 | 2 *(inventou "VEDADA"; HUD/callouts)* | **12/25** |
| **4º** | **D · Controle puro sem skill** | `#304` | 1 | 2 | 2 | 1 | 3 *(inventou SKU "CA-600"; 1 slide)* | **9/25** |
| *Pipeline* | **E · Híbrido (Foto dirigida + V2 HTML/Motion)** | `#962` | **5** | 4 | **5** | 4 | 4 *(P0 "Aço" + arco em `mL.`, corrigidos abaixo)* | **22/25** |

- [Prancha comparativa das 5 condições](experiment/comparison-all-5.png)
- Estáticos controlados: [Condição A](experiment/cond-a-story.png) · [Condição B](experiment/cond-b-story.png) · [Condição C](experiment/cond-c-story.png) · [Condição D](experiment/cond-d-story.png)
- Vídeo vencedor do experimento controlado (Condição C): [MP4](experiment/cond-c-story.mp4) · [Quadros](experiment/cond-c-motion.png)

## 2. Peças Flagship V2 (pós-correção cirúrgica dos P0/P1 da revisão cega)

Aplicando os aprendizados combinados do experimento (direção fotográfica concebida para o layout + filosofia visual *Sol de Corte* + abertura magnética em plano macro + zero dados inventados + 100% dos atributos obrigatórios preservados):

| Peça | Dimensões / Specs | Arquivos |
| :--- | :--- | :--- |
| **Story Estático** | 1080×1920 PNG (9:16) | [story.png](story.png) · [story.html](story.html) |
| **Story Animado** | 540×960, 24 fps, 8,00 s (192 frames), H.264 `yuv420p` + AAC 48 kHz | [story.mp4](story.mp4) · [motion-contact-sheet.png](motion-contact-sheet.png) · [motion.html](motion.html) |
| **Anúncio Feed 4:5** | 1080×1350 PNG (4:5) | [feed-ad.png](feed-ad.png) · [feed-ad.html](feed-ad.html) |

**Correções aplicadas em relação à prova inicial `#962`:**
- **P0 resolvido:** substituído `"Aço térmico fosco de 600 mL."` por `"Garrafa térmica fosca de 600 mL."` (elimina especificação de material não constante no briefing).
- **P1 resolvido:** arco vetorial na cena macro reposicionado para contornar o topo da alça com folga limpa, sem tocar nenhum caractere.
- **P1 resolvido:** `word-spacing` ajustado em `"Sol alto."` e folga ampliada entre `"fria."` e a alça da garrafa; abertura do vídeo reestruturada para começar diretamente no macro tátil da tampa (`0.00–2.35s`) com pullback Z-backward em movimento (`power4.in → power4.out`) para o plano arquitetônico e repouso imóvel de 2,65 s na oferta final.
- **P2 resolvido:** véu atmosférico suave eliminando artefato discreto no topo esquerdo e largura do CTA equilibrada ao bloco do preço.

## 3. Reprodução e validação

Com Python 3.14, Pillow 13, Playwright, Google Chrome e FFmpeg 9.0.2 instalados (carregando Google Fonts OFL `Bricolage Grotesque`, `Instrument Serif` e `Plus Jakarta Sans` na captura; nenhuma fonte de terceiros é redistribuída no repositório):

```powershell
python docs/examples/creative-direction-v2/build.py
ffmpeg -v error -xerror -i docs/examples/creative-direction-v2/story.mp4 -map 0:v -map 0:a -f null -
```
