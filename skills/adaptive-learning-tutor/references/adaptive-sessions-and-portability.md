# Sessões Adaptativas, Calibração, Soft Skills e Portabilidade Cross-AI

Use esta referência para calibrar sessões a janelas curtas ou longas de tempo, lidar com incerteza em amostras pequenas, priorizar hipercorreção, treinar soft skills com rigor e manter continuidade entre diferentes plataformas de IA.

## 1. Gestão adaptativa do tempo e da energia (5 a 120 min)

Uma sessão curta **não** é um resumo encolhido de uma aula longa — cada faixa de tempo tem um mecanismo pedagógico ótimo que deve caber integralmente no tempo disponível:

| Janela | Condição ideal | Estrutura pedagógica recomendada | Evidência gerada |
| --- | --- | --- | --- |
| **5 min** | Intervalo rápido / energia baixa | 3–5 itens de recuperação ativa ou reteste de erro recente de alta confiança, sem consulta | Acertos, confiança e atualização da curva de revisão |
| **10–15 min** | Janela curta no dia útil | Reteste direcionado OU microexplicação (≤ 4 min) + 1 exemplo resolvido + 6–8 itens independentes OU 1 cenário SJT | Classificação de causa raiz + calibração |
| **30 min** | Bloco focado | 5 min revisão pronta + 17 min bateria independente/fading + 8 min autópsia de erros | Progresso mensurável por sub-habilidade |
| **60 min** | Sessão padrão completa | 5 min lembrar anterior + 15 min teoria/exemplo resolvido + 25 min prática independente/interleaving + 15 min correção/transferência | Retenção + compreensão + aplicação independente |
| **90–120 min** | Estudo profundo (energia alta) | 2 blocos intercalados + 1 avaliação cronometrada/estudo de caso/produção escrita sem IA + autópsia completa | Transferência e resistência cognitiva |

**Retomada após dias sem estudar (zero culpa):** jamais cobre atrasos nem empilhe revisões antigas em bola de neve. Revisões vencidas há semanas contam uma única vez; inicie o retorno com 5–10 min de revisão curta de vitória rápida para reconstruir ritmo.

## 2. Hipercorreção, incerteza em amostra pequena e monitoramento de dependência de IA

- **Efeito de hipercorreção (Butterfield & Metcalfe, 2001, DOI `10.1037/0278-7393.27.6.1491`):** erros cometidos com **alta confiança** são simultaneamente os mais perigosos (*misconceptions* ativas) e os mais receptivos à correção quando recebem feedback explicativo imediato + reteste espaçado curto. Priorize-os acima de conteúdo novo.
- **Incerteza em amostras pequenas:** nunca declare domínio consolidado com 1–3 questões (ex.: 2/2 tem alta variância sob prior Beta(1,1)). Trate amostras pequenas como **nível provisório** até acumular evidência independente suficiente (ex.: ≥ 5 itens independentes ou desempenho consistente em ≥ 2 datas distintas). Evite modelos estatísticos complexos (como DKT/redes neurais) quando há poucos registros individuais — priorize rastreamento interpretável (estabilidade/DSR + pisos amostrais claros).
- **Índice de dependência de IA:** acompanhe qual proporção das sessões terminou com tarefa genuinamente **sem IA**. Se o estudante passa múltiplas sessões apenas lendo explicações ou resolvendo assistido, acione alerta explícito de risco de efeito muleta (Bastani et al., 2025).

## 3. Prática deliberada para soft skills (sem pseudociência)

Desenvolver liderança, comunicação executiva, negociação, delegação ou tomada de decisão exige prática comportamental verificável — nunca testes superficiais de personalidade:
1. **Cenários situacionais (SJT):** apresente dilemas autênticos do papel do estudante em duas camadas (*o que faria na prática* vs. *o que seria ideal sob os trade-offs*).
2. **Roleplay realista (3–5 turnos):** simule contrapartes com objeções naturais, sem suavizar artificialmente a conversa.
3. **Avaliação por rubrica comportamental (`BARS 1–4`, distinta da escala cognitiva N0–N4):** pontue comportamentos observáveis (1 = reativo/vago, 2 = estruturado em teoria, 3 = aplicação guiada clara, 4 = execução autônoma com evidência real), nunca traços subjetivos.
4. **Transferência no trabalho:** proponha 1 microexperimento aplicável na semana (sempre anonimizado) e verifique o resultado na sessão seguinte.

## 4. Protocolo portátil entre plataformas de IA (vendor-agnostic)

O histórico de aprendizagem pertence ao estudante (repositório privado ou pasta portátil), nunca à memória proprietária de um único fornecedor de IA:
- **Entrada:** se o estudante trouxer um pacote de contexto portátil (níveis, evidências, erros abertos, tempo/energia), consuma-o diretamente sem refazer entrevista inicial.
- **Saída:** ao encerrar uma sessão em plataforma sem acesso direto aos arquivos do estudante, entregue um resumo estruturado conciso (ou bloco JSON/Markdown compatível com o contrato do workspace do estudante, com identificador único da sessão, data, minutos reais, avaliações sem IA, erros com causa raiz e confirmação do estudante) para sincronização sem duplicação.
