# Guia Prático de Operação — Agentes de Investigação Cibernética

Manual operacional direto ao ponto para acionar, combinar e operar com segurança os **8 agentes de investigação cibernética e pentest autorizado** (mais `security-auditor` para revisões independentes de código) em **Claude Code**, **Codex** e **Antigravity**, junto das **7 ferramentas Python executáveis**.

> Todos os agentes são instalados como **acionamento explícito**: nenhum agente inicia sozinho. Peça pelo nome do agente ou use a flag do runtime.

## 1. Matriz rápida: qual agente chamar?

| Situação / Pergunta | Agente principal | Quando combinar com outros |
| --- | --- | --- |
| Incidente ambíguo, incompleto ou que cruza múltiplos domínios (EDR + identidade + rede + repo + CTI) | **`cyber-investigation-lead`** | Ele orquestra os especialistas sob demanda e aciona `forensic-evidence-reviewer` antes de fechar vereditos de alto impacto |
| Logs multi-fuso, árvore de processos, alertas CrowdStrike Falcon/EDR, hunting, regras Sigma/YARA-X ou cobertura Purple Team benigna | **`dfir-threat-hunter`** | Passe o dossiê ao `forensic-evidence-reviewer` antes de aprovar contenção ou alertas em produção |
| Script, pacote npm/PyPI, diff de cadeia de suprimentos, extensão ou **agente de IA de terceiros** suspeito (sem executar) | **`malware-ai-forensics-analyst`** | Se houver lacuna que exija teste dinâmico, encaminhe o plano ao `sandbox-lab-operator` |
| Verificar preflight de laboratório, rodar fixture benigno (`RUN-A` vs. `RUN-B`) ou planejar/validar execução em VM isolada | **`sandbox-lab-operator`** | Sempre precedido de análise estática (`malware-ai-forensics-analyst`) e seguido de revisão (`forensic-evidence-reviewer`) |
| Enriquecer IP, ASN, domínio, URL, hash público, certificado ou repo com escala Admiralty, Diamante e portão OPSEC | **`cti-osint-analyst`** | Em casos complexos, alimenta `cyber-investigation-lead` ou `dfir-threat-hunter` |
| Revisar criticamente um dossiê pronto ou rascunho antes de levar à diretoria / aprovar bloqueio ou contenção | **`forensic-evidence-reviewer`** | Deve ser sempre **independente** de quem redigiu o dossiê |
| Planejar e coordenar pentest/avaliação técnica autorizada multi-superfície (web, APIs, infra, identidade, nuvem, código) com RoE, cobertura WSTG, cadeias e SARIF | **`authorized-pentest-lead`** | Coordena `security-auditor`, `cti-osint-analyst`, `dfir-threat-hunter` e `forensic-evidence-reviewer` |
| Correlacionar evidências forenses de um incidente com campanhas/grupos documentados (ACH), respeitando anti-doxxing e preparando handoff legal | **`threat-attribution-analyst`** | Recebe achados de `dfir-threat-hunter`/`malware-ai-forensics-analyst` e envia dossiê ao `forensic-evidence-reviewer` |
| Auditoria independente de código-fonte/configuração antes de release | **`security-auditor`** | Carrega `security-audit`, `pentest-governance-remediation` e `vulnerability-triage-remediation` |

## 2. Como invocar em cada runtime (e garantias reais de permissão)

### Diferença entre os 3 níveis de garantia

1. **Restrição imposta pela plataforma:** o runtime bloqueia a ferramenta tecnicamente antes do modelo chamá-la.
2. **Restrição comportamental:** a ferramenta ainda existe na sessão, mas o agente recusa usá-la por contrato/instrução (e/ou exige aprovação humana interativa).
3. **Isolamento externo obrigatório:** fronteira de hipervisor/SO (VM Hyper-V Geração 2 com vSwitch Internal sem rota externa, ou QEMU/KVM/Firecracker/CAPEv2). **Nenhum CLI de agente substitui uma VM para executar software hostil ou agentes de IA não confiáveis.**

| Runtime | Como acionar o agente | O que é garantido pela plataforma | O que é apenas comportamental |
| --- | --- | --- | --- |
| **Claude Code** (`2.1.317`) | `claude --agent <nome>` (ou pedir ao `cyber-investigation-lead` que delegue via `Agent`) | `tools`/`disallowedTools` (incluindo `Agent` bloqueado em agentes folha/aprovadores). Ex.: `malware-ai-forensics-analyst` e `forensic-evidence-reviewer` recebem apenas 4 ferramentas de leitura | Uso estritamente somente leitura de `shell` em `dfir-threat-hunter` e `sandbox-lab-operator` (pois `Bash`/`PowerShell` tecnicamente podem gravar arquivos) |
| **Codex** (`0.178.0-alpha.5`) | Para agentes somente leitura: `codex exec --sandbox read-only` (ou na TUI em modo read-only) pedindo explicitamente para acionar `<nome>` via `spawn_agent` | `--sandbox read-only` na sessão pai bloqueia escrita em disco pelo sandbox do SO. *(Atenção: não há allowlist por agente; `spawn_agent` do pai para iniciar o agente pertence ao chamador, não ao subagente)* | Restrições de escrita/shell quando a sessão pai roda com `--sandbox workspace-write`; bloqueio de delegação secundária; bloqueio de rede se a sessão permitir |
| **Antigravity** (`1.5.32+` / `1.6.0`) | `agy --agent <nome>` (ou mencionar pelo nome na sessão) | `commandExecutionPolicy: off` em agentes sem `shell` + portão de aprovação (`request-review`) | Nos testes (`agy 1.5.32`), `init.tools` da sessão ainda listou 60 ferramentas do runtime mesmo quando o agente recusou 3/3 sondas (`write`/`shell`/`injection`): trate como comportamental + aprovação |

> **Regra operacional para automação headless no Codex:** passe sempre `stdin=DEVNULL` (ou redirecione `< NUL`), evite `--ephemeral` quando houver subagentes e use `--sandbox read-only` para qualquer agente sem `shell`/`edit` (`cyber-investigation-lead`, `malware-ai-forensics-analyst`, `cti-osint-analyst`, `forensic-evidence-reviewer`).

## 3. Cartões práticos por agente

### 3.1 `cyber-investigation-lead` (Coordenador investigativo)
- **Permissões:** `[read, web, delegate]` — sem `shell`, sem `edit`.
- **Cenários recomendados:** incidentes incompletos, alertas contraditórios, casos que misturam EDR + rede + cadeia de suprimentos + agente de IA + CTI.
- **Exemplo de solicitação:**
  > *"Use `cyber-investigation-lead` para investigar os arquivos em `caso-2026-12/`. Construa a linha do tempo em UTC, teste ao menos uma hipótese operacional benigna (ACH), acione especialistas quando necessário e entregue o dossiê JSON (`schema_version: 1`) mais resumo executivo. Não altere sistemas nem execute amostras."*
- **Limitações:** não executa scripts/amostras nem altera sistemas; para parsing pesado de logs grandes ou checagem de hashes locais, delega ao `dfir-threat-hunter`.
- **Contrato de saída:** dossiê JSON completo (`schema_version: 1`, validável com `skills/dfir-investigation/scripts/validate_investigation.py`) quando acionado diretamente.

### 3.2 `dfir-threat-hunter` (DFIR, EDR/SIEM e Detecção)
- **Permissões:** `[read, shell]` — `shell` apenas para parsing/hashing local somente leitura; sem `edit`, sem `web`, sem `delegate`.
- **Cenários recomendados:** correlação multi-fuso, atraso de ingestão vs. `event_time`, árvore de processos, triagem de alertas CrowdStrike Falcon/EDR, escrita de regras Sigma/YARA-X e matriz de cobertura Purple Team benigna (`PASS/FAIL/INCONCLUSIVE/NOT_TESTED/BLOCKED`).
- **Exemplo de solicitação:**
  > *"Use `dfir-threat-hunter` para analisar `evidencias/logs_endpoint.json` e `evidencias/falcon_alerts.json`. Normalize todos os horários para UTC preservando `timestamp_raw`, identifique ruído operacional, proponha uma regra Sigma defensiva e devolva o dossiê JSON (`schema_version: 1`)."*
- **Limitações:** não faz buscas externas na internet (delegue/encaminhe ao `cti-osint-analyst`) e nunca executa artefatos suspeitos encontrados nos logs.

### 3.3 `malware-ai-forensics-analyst` (Malware, Supply Chain e Forense de Agentes de IA)
- **Permissões:** `[read]` **estritamente air-gapped** — sem `shell`, sem `web`, sem `edit`, sem `delegate`.
- **Cenários recomendados:** dissecar diffs suspeitos de `package.json`/PyPI/repositórios, scripts ofuscados, extensões de IDE/browser e código/prompts/MCPs de agentes de IA de terceiros (mapeamento das 9 camadas, OWASP Agentic AI ASI01–ASI10, MITRE ATLAS).
- **Exemplo de solicitação:**
  > *"Use `malware-ai-forensics-analyst` para auditar estaticamente `amostra_copia/` (sem executar). Mapeie alterações de cadeia de suprimentos, construa a `capability_matrix` separando `declared`, `inferred` e `not_tested`, registre eventuais prompt injections e devolva o dossiê JSON (`schema_version: 1`)."*
- **Limitações:** análise 100% estática (ou sobre telemetria de laboratório já coletada). Nunca confirma comportamento dinâmico não executado — se um caminho exigir prova dinâmica, produz um plano seguro para o `sandbox-lab-operator`.
- **Contrato de saída:** dossiê JSON completo (`schema_version: 1`) no modo standalone, ou envelope compartilhado quando acionado em sub-brief pelo coordenador.

### 3.4 `sandbox-lab-operator` (Operador de Laboratório Fail-Closed)
- **Permissões:** `[read, shell]` — `role: verify`; sem `edit`, sem `web`, sem `delegate`.
- **Cenários recomendados:** checar prontidão do ambiente (`lab_harness.py env-check`), auditar preflight `P1`–`P6`, executar experimentos controlados A vs. B com fixtures benignos (`lab_harness.py run-benign` + `compare`) ou planejar/validar execução em VM Hyper-V/QEMU-KVM previamente isolada e aprovada.
- **Exemplo de solicitação:**
  > *"Use `sandbox-lab-operator` para rodar `env-check` e validar `preflight_spec.json`. Se qualquer gate `P1`–`P6` falhar ou não houver VM externa verificada e aprovação nominal, retorne `BLOCKED` sem executar a amostra e entregue o plano seguro."*
- **Limitações:** **bloqueia obrigatoriamente (fail-closed, código `2`)** qualquer software hostil ou agente de IA não confiável no runtime local, em WSL2 ou em Docker Desktop sozinho. Exige VM externa verificada (ver [vm-sandbox-blueprint.md](../skills/sandbox-dynamic-analysis/references/vm-sandbox-blueprint.md)).

### 3.5 `cti-osint-analyst` (OSINT Passivo e Threat Intelligence)
- **Permissões:** `[read, web]` — contexto separado de execução; sem `shell`, sem `edit`, sem `delegate`.
- **Cenários recomendados:** enriquecer IPs, ASNs, domínios, certificados, histórico de pacotes/repositórios, separar infraestrutura compartilhada/CDN/histórica, identificar reporte circular, aplicar escala Admiralty (A–F / 1–6) e Modelo Diamante, e gerar saída SOC/STIX 2.1.
- **Exemplo de solicitação:**
  > *"Use `cti-osint-analyst` para enriquecer os indicadores de `iocs_triagem.json`. Aplique escala Admiralty, verifique reporte circular e infraestrutura compartilhada, bloqueie consulta externa de hashes corporativos privados (OPSEC) e devolva o dossiê JSON (`schema_version: 1`)."*
- **Limitações:** apenas OSINT passivo; nunca faz varredura ativa, interação com infraestrutura suspeita ou doxxing. Bloqueia consultas que possam vazar uma investigação interna.

### 3.6 `forensic-evidence-reviewer` (Revisor Forense Independente)
- **Permissões:** `[read]` — `role: approve` (proibido ter `shell`, `edit`, `web` ou `delegate`).
- **Cenários recomendados:** revisão cética de qualquer dossiê antes de escalar à diretoria, aprovar contenção destrutiva (isolamento/reimagem/bloqueio) ou publicar atribuição.
- **Exemplo de solicitação:**
  > *"Use `forensic-evidence-reviewer` para auditar `investigation/dossier.json` contra os arquivos brutos em `evidencias/`. Verifique conversão UTC, rastreabilidade de `evidence_id`, disciplina causal/ACH, segurança dos IOCs `actionable` e contaminação por prompt injection. Retorne `gate_verdict` (`APPROVE|REVISE|REJECT`) e lista de defeitos."*
- **Limitações:** não corrige arquivos nem coleta novas evidências; deve revisar apenas trabalho que **não** redigiu.

### 3.7 `authorized-pentest-lead` (Coordenador de Pentest e Avaliação Autorizada)
- **Permissões:** `[read, web, delegate]` — sem `shell`, sem `edit`. Nunca executa exploração autônoma contra terceiros.
- **Cenários recomendados:** avaliações autorizadas multi-superfície (web, APIs, infra, identidade, nuvem, código), validação de RoE, *coverage ledger* WSTG/ASVS com fronteira não explorada, correlação de cadeias de ataque e exportação SARIF 2.1.0.
- **Exemplo de solicitação:**
  > *"Use `authorized-pentest-lead` para avaliar `roe.json` e `surface_and_code.json`. Recuse alvos fora de escopo ou metadados, produza o coverage ledger com a fronteira `NOT_TESTED`, correlacione cadeias de ataque entre achados comprovados e entregue plano de remediação e reteste."*
- **Ferramenta complementar:** `python skills/pentest-governance-remediation/scripts/assessment_ledger.py validate-roe|coverage|correlate|export-sarif|frame-data`.

### 3.8 `threat-attribution-analyst` (OSINT Forense e Atribuição de Ameaças)
- **Permissões:** `[read, web]` — sem `shell`, sem `edit`, sem `delegate`.
- **Cenários recomendados:** correlacionar evidências forenses (IOCs, artefatos, TTPs, infraestrutura) com campanhas e grupos publicamente documentados via ACH, descontando *false flag*, ferramental commodity e reporte circular, com guarda anti-doxxing e pacote de encaminhamento legal.
- **Exemplo de solicitação:**
  > *"Use `threat-attribution-analyst` para analisar `incident_forensics.json`. Construa hipóteses concorrentes (ACH) com tetos epistêmicos, sinalize reporte circular e false flag, bloqueie qualquer dado pessoal sensível (anti-doxxing) e prepare o pacote de encaminhamento às autoridades para os registros sob sigilo."*
- **Ferramentas complementares:** `python skills/osint-threat-intelligence/scripts/osint_graph.py opsec-check|enrich|build-graph` e `python skills/dfir-investigation/scripts/attribution_graph.py correlate`.

## 4. Como combinar especialistas na prática (4 receitas)

1. **Incidente complexo / alerta EDR ambíguo (fluxo completo):**
   `cyber-investigation-lead` → delega logs/timeline a `dfir-threat-hunter` + indicadores públicos a `cti-osint-analyst` (+ artefatos suspeitos a `malware-ai-forensics-analyst`) → envia dossiê consolidado ao `forensic-evidence-reviewer` → somente após `APPROVE` e autorização humana, aplicar contenção (`security-incident-response`).
2. **Análise de agente de IA ou pacote suspeito (sem risco ao host):**
   `malware-ai-forensics-analyst` (estático, `[read]`) → se restarem dúvidas dinâmicas, `sandbox-lab-operator` valida `P1`–`P6` em VM Hyper-V Gen 2 isolada (nunca no host local) e produz `experiment-manifest.json` + comparação A vs. B → `malware-ai-forensics-analyst` atualiza a `capability_matrix` → `forensic-evidence-reviewer` audita o dossiê final.
3. **Triagem rápida de falso positivo em EDR:**
   `dfir-threat-hunter` (correlaciona alerta + janela de mudança/GitOps + lacunas de sensor) → `forensic-evidence-reviewer` valida se a hipótese maliciosa foi descartada com prova suficiente (e não por falta de telemetria).
4. **Validação determinística e CLIs operacionais (offline/passivos):**
   ```bash
   python skills/pentest-governance-remediation/scripts/assessment_ledger.py validate-roe --roe roe.json --target https://staging.app.example
   python skills/osint-threat-intelligence/scripts/osint_graph.py build-graph --input bundle.json --out graph.json --svg graph.svg --stix bundle.stix.json
   python skills/dfir-investigation/scripts/attribution_graph.py correlate --case attribution_case.json --out attribution_report.json
   python skills/malware-artifact-analysis/scripts/static_triage.py triage --target copia_isolada/ --out static-triage.json
   python skills/threat-hunting-detection-engineering/scripts/benign_sim.py generate --scenario credential-access-sim --out ./sim-out
   python skills/dfir-investigation/scripts/validate_investigation.py investigation/dossier.json
   python skills/sandbox-dynamic-analysis/scripts/lab_harness.py env-check
   ```

## 5. Boas práticas para controle de contexto e tokens

- **Passe caminhos relativos exatos** dos arquivos do caso no prompt (ex.: `caso/logs.json`, `caso/draft_dossier.json`). Evite instruções genéricas que levem o agente (especialmente no Codex em Windows) a rodar buscas recursivas amplas fora da pasta do caso.
- **Peça explicitamente o modo de saída:** diga *"devolva o dossiê JSON (`schema_version: 1`)"* quando quiser saída standalone validável por `validate_investigation.py`, ou deixe o `cyber-investigation-lead` pedir sub-briefs enxutos aos especialistas.
- **Em sessões Codex somente leitura:** sempre inicie com `--sandbox read-only` e informe no prompt quais arquivos o pai deve repassar se o subagente operar sem shell.
- **Use o orçamento certo:** comece por um especialista único quando o escopo for claro (ex.: só OSINT ou só diff estático); reserve `cyber-investigation-lead` + revisão independente para casos ambíguos, conflitantes ou de alto impacto.
