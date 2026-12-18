# Threat hunting em EDR/XDR/SIEM e engenharia defensiva de detecções

Referência sob demanda para `threat-hunting-detection-engineering`.

## 1. Investigação rigorosa de detecções EDR/XDR (CrowdStrike Falcon e equivalentes)

Antes de aceitar ou descartar uma detecção de EDR, verifique os **7 sinais de contexto**:

1. **Árvore de processos completa:** avô → pai → processo alvo → filhos, com caminhos absolutos, PIDs/PPIDs e linhas de comando completas (não apenas o nome curto do executável).
2. **Assinatura e integridade do binário:** SHA-256, assinatura Authenticode/codesign válida, publicador e se o executável roda do caminho legítimo esperado.
3. **Contexto de identidade e privilégio:** conta de usuário vs. `SYSTEM`/root/conta de serviço, sessão interativa vs. remota, logon correspondente no AD/Entra ID e uso de MFA.
4. **Telemetria correlata fora do EDR:** consultas DNS, proxy TLS (SNI/Host), firewall e logs de aplicação no mesmo intervalo UTC (lembrando *clock skew* e atraso de ingestão).
5. **Saúde do sensor e política efetiva:** o sensor estava ativo, atualizado, sem queda de conectividade (*Reduced Functionality Mode* ou equivalente) e com a política esperada atribuída ao grupo do host?
6. **Baseline operacional do ativo:** tarefa agendada, agente de TI, pipeline CI ou ferramenta administrativa costuma gerar esse padrão nesse grupo de hosts?
7. **Verificação em documentação oficial:** ao depender de campos específicos de um produto (ex.: Event Search / Raptor / FQL no CrowdStrike Falcon, KQL no Microsoft Sentinel/Defender), confirme a sintaxe e semântica na documentação vigente do fornecedor sem inventar nomes de campos.

## 2. Mapeamento defensivo: MITRE ATT&CK v20.1 e D3FEND v1.6.0 (verificado em 2026-12-17)

- **MITRE ATT&CK v20.1** (outubro de 2026): observe a separação das antigas técnicas de *Defense Evasion* em **Stealth (TA0005)** e **Defense Impairment (TA0112)**, além das novas técnicas de IA (injeção direta/indireta de prompt, envenenamento de resultado de IA, exfiltração habilitada por IA).
- **MITRE D3FEND Ontology v1.6.0** (agosto/setembro de 2026 — 271 técnicas defensivas em 7 categorias táticas: Model, Harden, Detect, Isolate, Deceive, Evict, Restore): use para parear cada lacuna de comportamento com contramedidas defensivas concretas.
- **Regra epistêmica:** anotar uma técnica ATT&CK em um alerta ou regra descreve *o comportamento candidato*, nunca prova intenção adversária ou comprometimento confirmado.

## 3. Engenharia de detecções defensivas (Sigma e YARA-X)

### Checklist de qualidade para regras Sigma (logs/SIEM/EDR)
- **Especificidade comportamental:** mire em comportamentos e relações (ex.: processo pai improvável gerando interpretador com argumento incomum + conexão externa), não em hashes frágeis.
- **Seção `falsepositives` obrigatória:** documente ferramentas legítimas que disparam a mesma telemetria e defina filtros explícitos e auditáveis.
- **Requisitos de log explícitos (`logsource`):** declare exatamente qual fonte e nível de auditoria (ex.: Sysmon Event ID 1/3, PowerShell ScriptBlock 4104, Windows Security 4688 com linha de comando) precisam estar habilitados — sem eles, a regra fica cega.
- **Ciclo de homologação:** *Shadow/Audit mode* em dados históricos/sintéticos → medição de taxa de falso positivo e volume de alertas → ajuste de contexto de triagem → aprovação de mudança → produção.

### Checklist de qualidade para regras YARA-X (artefatos/memória)
- Combine múltiplos padrões estruturais e strings específicas (evitando strings curtas ou de bibliotecas padrão que gerem falsos positivos em massa).
- Limite escopo por magic bytes/tamanho de arquivo (`filesize < ...`) para desempenho seguro em escala.
- Teste a regra contra corpus benigno representativo (binários do sistema e ferramentas internas) antes de aprovar.

## 4. Fontes oficiais consultadas (2026-12-17)

- **MITRE ATT&CK v20.1:** https://attack.mitre.org/
- **MITRE D3FEND v1.6.0:** https://d3fend.mitre.org/
- **Sigma HQ Specification:** https://sigmahq.io/
- **YARA-X Documentation:** https://virustotal.github.io/yara-x/
