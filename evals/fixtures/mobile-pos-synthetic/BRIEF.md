# Balcão Rápido — Brief Sintético de PDV Mobile (Estudo de Caso Mobile POS)

> **Nota:** Brief 100% sintético para benchmark de PDV Mobile (`mobile-pos`). Sem dados de clientes ou marcas privadas.

## Objetivo
Construir uma tela de **PDV Mobile (`390×844`) e Desktop (`1440×900`)** para operação de balcão/comandas em cafeteria fictícia (**Balcão Rápido**), em HTML/CSS/JS autocontido (`tokens.css`, `index.html`, `app.css`, `app.js`).

## Requisitos funcionais e ergonômicos
1. **Ergonomia Touch & Zona do Polegar:** alvos `>= 44×44px` sem sobreposição, `height: 100dvh`, `env(safe-area-inset-bottom)`, ação primária ("Fechar comanda") ancorada na parte inferior no celular, inputs `>= 16px`, zero atalhos de teclado exibidos em dispositivos touch (`@media (hover: hover) and (pointer: fine)`).
2. **Precisão monetária e estados reais:**
   - Diferenciar item sem preço definido (`—`, desabilitado para venda) de item cortesia (`R$ 0,00`), usando `font-variant-numeric: tabular-nums`.
   - Carrinho persistido em `localStorage` sobrevivendo a reload acidental; botão de desfazer remoção e divisão simples de pagamento (PIX / Cartão / Dinheiro).
   - Prévia de **cupom térmico monocromático** (`48 colunas` em fonte monospace, texto seguro sem comandos brutos).
   - Tratar nome longo de produto (60 caracteres) sem overflow horizontal em 390px.
3. **Qualidade verificada:** inspeção em navegador real (390px + 1440px, claro e alto contraste/escuro), `qa/report.md` e revisão independente (`visual-critic`).
