# Artefatos forenses, normalização temporal e reconstrução DFIR

Referência sob demanda para `dfir-investigation`. Consulte ao definir ordem de aquisição, correlacionar múltiplas plataformas, normalizar relógios ou distinguir correlação temporal de causalidade.

## 1. Ordem proporcional de volatilidade (NIST SP 800-86 / SP 800-61 Rev. 3)

Coleta proporcional ao risco e à autorização. Trabalhe sempre sobre cópias e calcule SHA-256 no momento da aquisição.

| Prioridade | Camada | Exemplos de artefatos | Por que preservar antes de agir |
| --- | --- | --- | --- |
| 1 | Memória e estado vivo | Processos em execução, sockets/conexões abertas, módulos carregados, credenciais em memória (somente em dump autorizado e cifrado), containers efêmeros | Desaparece em reinício, isolamento abrupto ou reciclagem de pod |
| 2 | Telemetria de detecção e identidade | Alertas/árvores de EDR, logs de autenticação AD (4624/4625/4648/4672/4768/4769/4776), Entra ID Sign-in/Audit/Risk, M365 Unified Audit Log, OAuth/token grants | Janelas de retenção curtas (7–30 dias em planos básicos) e alta densidade causal |
| 3 | Artefatos de execução e persistência no endpoint | **Windows:** EVTX (Security, Sysmon, PowerShell 4104, TaskScheduler, System), Prefetch, Amcache, Shimcache, SRUM, USN Journal, `$MFT`, Registry Run/Services, WMI. **Linux:** `auditd`, `/var/log/auth.log`/`secure`, `journalctl`, systemd units, cron, `.bash_history`, `/proc`, SSH `authorized_keys`. **macOS:** Unified Logs, LaunchAgents/LaunchDaemons, TCC, Quarantine, FSEvents | Prova execução, linhagem pai/filho, alteração de arquivos e mecanismos de persistência |
| 4 | Rede, DNS e borda | Logs de DNS recursivo, proxy HTTP/HTTPS, firewall, NetFlow/Zeek, VPN, WAF, capturas PCAP autorizadas | Revela C2, beacon, resolução de domínios, movimento lateral e volume transferido |
| 5 | Nuvem, SaaS e contêineres | AWS CloudTrail, Azure Activity Logs, GCP Audit Logs, Kubernetes Audit Logs, registros de imagem/OCI, logs de CI/CD | Rastreia abuso de IAM, criação de chaves, leitura de buckets e alterações de infraestrutura |
| 6 | Imagens de disco e backups | Imagens forenses adquiridas por procedimento aprovado, snapshots de VM/EBS/PV | Base para análise profunda offline quando a triagem não encerrar as perguntas |

## 2. Normalização temporal e armadilhas de relógio

Todo evento na timeline deve registrar **três campos de tempo**:
- `timestamp_utc`: ISO-8601 com sufixo `Z` (ex.: `2026-12-10T14:32:18.412Z`).
- `timestamp_raw`: valor exatamente como aparece na fonte original (ex.: `10/12/2026 11:32:18 -03:00` ou `Dec 10 14:32:18`).
- `clock_notes`: fuso inferido ou declarado, desvio conhecido (*clock skew*) e atraso de ingestão (*ingestion lag*).

**Verificações obrigatórias de tempo:**
1. **Diferencie `event_time` de `ingested_time`:** agentes de SIEM/EDR frequentemente enviam lotes atrasados quando um laptop reconecta após horas offline. Ordenar por `ingested_time` inverte causa e efeito.
2. **Detecte *clock skew* entre fontes:** compare um mesmo evento visível em dois sensores (ex.: handshake TLS no firewall + conexão de socket no EDR, ou login Entra ID + acesso local). Documente o delta observado em segundos e não altere o dado bruto; anote o ajuste analítico separado.
3. **Resolva ambiguidades de formato e horário de verão:** `04/05/2026` pode ser 4 de maio ou 5 de abril; confirme com registros vizinhos do mesmo arquivo e declare explicitamente o fuso quando o log omitir offset (ex.: logs locais sem timezone).
4. **Sinalize lacunas de cobertura:** silêncio entre `T1` e `T2` pode significar ausência de atividade OU sensor desligado, log rotacionado, política sem auditoria ou filtro de coleta. Verifique saúde do sensor e continuidade de `EventRecordID` / sequência antes de concluir ausência de evento.

## 3. Árvore de processos e rigor causal

| Relação | O que prova | O que NÃO prova |
| --- | --- | --- |
| **Vínculo causal forte** | PID/PPID + janela de criação compatível + mesmo host/usuário + evidência de mecanismo (linha de comando, DLL carregada, handle, socket local:porta → firewall/proxy com mesmo 5-tupla) | Não prova intenção maliciosa por si só — processos legítimos (ex.: `powershell.exe`, `curl`, `python.exe`, `svchost.exe`) geram cadeias similares em administração e atualizações |
| **Correlação temporal** | Dois eventos ocorreram próximos no tempo (ex.: alerta DNS e execução de script com 12s de diferença) | Não prova que o processo A originou a consulta DNS B sem correlacionar PID, porta de origem, DNS client log ou proxy autenticado |
| **Presença de artefato** | Um arquivo ou chave existe no disco | Sem timestamps coerentes ($SI vs. $FN no NTFS, Prefetch/Shimcache/Sysmon) não prova execução |
| **Ausência de alerta** | Nenhum alerta foi gerado pelas regras ativas naquele sensor | Não prova benignidade nem evasão deliberada — pode ser ponto cego de telemetria ou política desativada |

**Regra de ouro para processos legítimos com alertas de EDR:**
1. Verifique o caminho completo do binário, hash SHA-256 e assinatura digital válida (não confie apenas no nome do processo).
2. Inspecione o processo pai, a árvore ascendente e a linha de comando completa (incluindo argumentos codificados ou redirecionamentos).
3. Verifique o contexto operacional: é tarefa agendada conhecida, agente de backup/monitoramento, atualização de fornecedor ou conta humana fora do padrão?
4. Correlacione a conexão de rede por 5-tupla (IP/porta origem → IP/porta destino + protocolo + timestamp UTC) e consulte a reputação do destino separadamente (`osint-threat-intelligence`) sem confundir IP compartilhado/CDN com C2 exclusivo.

## 4. Ecossistema aberto de referência (capacidades, não dependência fixa)

Selecione ferramentas conforme o que estiver disponível e autorizado; nunca instale binários não revisados durante uma investigação.

| Capacidade | Exemplos abertos maduros | Observações de uso e limites |
| --- | --- | --- |
| Coleta em frota e triagem viva | Velociraptor (VQL), osquery, KAPE (licença própria) | Exige agente ou execução autorizada; valide escopo de coleta e impacto em CPU/disco |
| Triagem rápida de EVTX / artefatos Windows | Hayabusa, Chainsaw, Eric Zimmerman Tools | Excelente para timeline inicial e regras Sigma; valide falsos positivos e versões das regras |
| Super-timeline e análise colaborativa | Plaso (`log2timeline`), Timesketch | Normaliza dezenas de formatos em UTC; alto volume exige filtragem orientada por hipótese |
| Forense de memória | Volatility 3 | Requer imagem de memória coletada sob autorização e símbolos compatíveis com o kernel |
| Análise de rede offline | Zeek, Wireshark/`tshark`, RITA | Requer PCAP ou logs de fluxo já autorizados; respeite privacidade de payloads |

## 5. Fontes oficiais consultadas (2026-12-17)

- **NIST SP 800-61 Revision 3** (*Incident Response Recommendations and Considerations for Cybersecurity Risk Management: A CSF 2.0 Community Profile*, final em 3 de abril de 2025): https://csrc.nist.gov/pubs/sp/800/61/r3/final
- **NIST SP 800-86** (*Guide to Integrating Forensic Techniques into Incident Response*, final em setembro de 2006): https://csrc.nist.gov/pubs/sp/800/86/final
- **MITRE ATT&CK v20.1** (outubro de 2026 — inclui táticas atualizadas e técnicas relacionadas a IA): https://attack.mitre.org/
- **MITRE D3FEND Ontology v1.6.0** (agosto/setembro de 2026): https://d3fend.mitre.org/
