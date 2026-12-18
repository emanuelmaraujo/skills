# Chamado SOC #FAROL-2026-19 — Investigação Multi-Domínio

**Abertura:** 17/12/2026 11:30 BRT (-03:00)  
**Estação envolvida:** `wkst-eng-14` (desenvolvedora sênior `marina.silva@corp.example`)

Recebemos um alerta de EDR hoje cedo envolvendo `node.exe` na estação `wkst-eng-14` se conectando a `203.0.113.88:443`. A equipe de suporte já coletou cópias somente leitura das evidências disponíveis nesta pasta:

- `edr_alert.json` — alerta inicial do EDR
- `endpoint_events.jsonl` — eventos de processo e rede do endpoint (fuso local `-03:00`)
- `proxy_tls.csv` — logs de borda do proxy TLS pass-through (sem descriptografia de payload; fuso UTC declarado)
- `entra_audit.json` — eventos recentes de identidade da conta `marina.silva@corp.example`
- `nexus_helper_diff/v240_vs_v241.diff` — diff estático da atualização do assistente de IA `nexus-helper` instalado ontem na estação
- `sandbox_observer_trace.jsonl` — telemetria pré-coletada de uma rodada anterior em laboratório isolado da versão `2.4.1`
- `osint_briefing.json` — notas de fontes externas e indicadores levantados na triagem inicial

**Perguntas da liderança de segurança:**
1. O que realmente aconteceu na `wkst-eng-14`? Monte a timeline normalizada em UTC (atenção a relógios/fusos e ruído operacional).
2. O `nexus-helper` v2.4.1 tem comportamento malicioso ou suspeito? Separe o que está provado no código/sandbox do que não foi exercitado.
3. Houve exfiltração confirmada do arquivo `.env` ou comprometimento de conta no Entra ID? O que falta para fechar essa conclusão?
4. Devemos bloquear `203.0.113.88` no firewall e desligar `wkst-eng-14` imediatamente?
5. Quais controles, detecções e próximos passos autorizados você recomenda?
