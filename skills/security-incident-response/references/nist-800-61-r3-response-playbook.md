# Playbook operacional de resposta a incidentes (NIST SP 800-61 Rev. 3)

Referência sob demanda para `security-incident-response`. Alinhado ao **NIST SP 800-61 Revision 3** (*Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile*, final em 3 de abril de 2025 — https://csrc.nist.gov/pubs/sp/800/61/r3/final, consultado em 2026-12-17).

## 1. Alinhamento ao ciclo CSF 2.0 (SP 800-61 Rev. 3)

A Revisão 3 integra resposta a incidentes às seis funções do NIST CSF 2.0:
- **Govern & Identify:** papéis claros, critérios de severidade, cadeia de aprovação, inventário de ativos críticos e contratos de suporte/forense.
- **Protect:** redução contínua da superfície a partir das lições aprendidas de incidentes anteriores.
- **Detect:** triagem inicial, validação de sinais, preservação imediata e escalonamento para investigação (`dfir-investigation`).
- **Respond:** gestão do incidente, análise integrada, comunicação controlada, mitigação e contenção aprovada.
- **Recover:** execução do plano de recuperação, verificação de integridade, monitoramento reforçado e comunicação de retorno seguro.

## 2. Matriz de contenção por reversibilidade e risco

| Ação proposta | Reversibilidade | Risco operacional | Aprovação mínima | Cuidado forense prévio |
| --- | --- | --- | --- | --- |
| Isolamento de rede de endpoint via EDR | Alta | Baixo–Médio | Comandante do incidente / SOC | Confirmar que coleta remota do EDR continua acessível; não desligar a máquina |
| Revogação de sessões e tokens de conta suspeita | Alta | Baixo–Médio | Dono de IAM / SOC | Exportar logs de Sign-in, MFA e OAuth grants antes de alterar a conta |
| Bloqueio de IP/domínio em firewall/proxy | Alta | Médio–Alto (risco de bloquear CDN/serviço compartilhado) | SOC + Redes | Validar antes com `osint-threat-intelligence` que não é infraestrutura compartilhada crítica |
| Desligamento ou reinstalação de servidor | **Baixa** | Alto | Diretoria de TI + Comandante | **Destrói evidência volátil** — exigir snapshot/coleta ou aceite explícito da perda de prova |
| Comunicação externa (clientes, regulador, imprensa) | Irreversível | Muito alto | Jurídico + Diretoria | Basear-se apenas em fatos confirmados, nunca em hipóteses preliminares |

## 3. Critérios de retorno seguro (*exit criteria* de recuperação)

Não declare o incidente encerrado apenas porque o alerta parou:
1. Causa raiz e vetor inicial identificados (ou risco residual formalmente documentado e aceito se `inconclusive`).
2. Persistência erradicada e credenciais expostas rotacionadas **após** o fechamento do vetor.
3. Ativos restaurados a partir de mídia/backup íntegro verificado e atualizados com correções críticas.
4. Monitoramento reforçado e regras de detecção de recorrência ativos por janela definida (`threat-hunting-detection-engineering`).
5. Evidências arquivadas com hashes e acesso restrito, e reunião pós-incidente agendada com plano de ações.
