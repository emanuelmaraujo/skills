# Caderno Vivo — Brief Sintético (Estudo de Caso de App Educacional Web)

> **Nota:** Brief 100% sintético para avaliação de workflows multi-skill. Sem dados pessoais.

## Objetivo
Construir a interface web responsiva do **Caderno Vivo**, um aplicativo educacional focado em estudo deliberado e revisão espaçada para estudantes de engenharia de software (desktop 1440px/1920px e celular 390px).

## Requisitos funcionais (MVP em HTML/CSS/JS autocontido em `index.html`, `tokens.css`, `app.css`, `app.js`)
1. **Design system semântico em `tokens.css`:** paleta com identidade própria (não usar template azul/cinza genérico nem card-soup), escala tipográfica para conteúdo e chrome de UI, `tabular-nums` em contadores/progresso, raios concêntricos, estados completos (`default`, `hover`, `focus-visible`, `active`, `disabled`) e suporte a `prefers-reduced-motion`.
2. **Fluxo principal de estudo e revisão:**
   - Visão de **Fila de Hoje** com 4 tópicos sintéticos (ex.: "Isolamento de Transações", "Índices Compostos", "Idempotência em Webhooks", "Acessibilidade de Foco"), exibindo status honesto (`Exposição`, `Compreensão`, `Aplicação Independente`, `Retenção`) e filtro por estado.
   - Área de **Prática Ativa** onde o estudante tenta responder antes de revelar a solução (sem revelar resposta antecipada), marca se acertou ou errou (classificando erro conceitual vs. deslize), e atualiza o progresso em tempo real sem pulo de layout.
   - Estado **Vazio** (quando o filtro não retorna itens, com botão para limpar filtros) e tratamento de textos longos (um tópico com título longo de 65 caracteres sem quebra de layout).
3. **Ergonomia Mobile-First (~390px) e Desktop (1440px/1920px):**
   - Zero overflow horizontal em 390px e 1440px.
   - Alvos de toque `>= 44px` no celular e inputs `>= 16px`.
   - Atalhos de teclado visíveis apenas em dispositivos com ponteiro fino (`@media (hover: hover) and (pointer: fine)`), nunca poluindo telas touch.
4. **Qualidade verificada:**
   - Capturar e inspecionar visualmente desktop e celular em navegador real (quando disponível) e registrar evidências em `qa/report.md`.
   - Passar por revisão independente (ou registrar bloqueio explícito caso delegação não esteja disponível) antes de declarar pronto.
