# Ecossistema de Investigação Cibernética, DFIR, Análise de Ameaças e Forense de IA (2026-12)

Registro arquitetural do diagnóstico do catálogo, pesquisa em fontes primárias e projetos abertos, decisões de desenho, contrato de evidências, fronteiras de segurança por plataforma, suíte sintética de 10 cenários investigativos e limitações conhecidas.

## 1. Diagnóstico do estado base (`main`)

- **Inventário anterior:** 84 skills em 15 grupos (`library.json`), 11 agentes canônicos (`agents/`), 10 perfis de instalação e 109 upstreams monitorados (`upstreams.json`).
- **Capacidades de segurança já existentes:** `appsec` (7 skills: `secure-coding-baseline`, `api-security-review`, `threat-modeling`, `security-audit`, `vulnerability-triage-remediation`, `devsecops-pipeline-hardening`, `pentest-governance-remediation`), `infosec` (8 skills, incluindo `security-incident-response` com 26 linhas), `web-security-review`, `ai-agent-hardening` (26 linhas) e o agente `security-auditor`.
- **Lacunas concretas comprovadas:**
  1. Ausência de forense digital (DFIR) profunda: ordem de volatilidade, normalização de relógios/fusos/atraso de ingestão, árvore de processos, correlação endpoint/identidade/rede/nuvem, Análise de Hipóteses Concorrentes (ACH) e dossiê JSON validado por script.
  2. Ausência de análise forense de malware, software suspeito e cadeia de suprimentos (triagem estática, engenharia reversa defensiva, diff de versões/dependências, contextualização de IOCs e vereditos granulares).
  3. Ausência de forense de agentes de IA e sistemas multiagentes (dissecação de 9 camadas, matriz `declared/observed/inferred/blocked/not_tested/unconfirmed`, separação modelo/orquestrador/ferramenta/configuração, experimentos benignos de variável única).
  4. Ausência de engenharia de laboratório forense e sandbox fail-closed (tríade objeto ≠ observador ≠ orquestrador, camadas de isolamento, preflight P1–P6, rede simulada, comparação controlada A vs. B, manifesto e teardown).
  5. Ausência de OSINT passivo e CTI (escala Admiralty A–F / 1–6, Modelo Diamante, OPSEC, discriminação de infraestrutura compartilhada/histórica e STIX 2.1).
  6. Ausência de threat hunting, investigação de EDR/XDR (CrowdStrike Falcon e equivalentes), engenharia de detecção defensiva (Sigma/YARA-X) e validação Purple Team estritamente benigna (`PASS/FAIL/INCONCLUSIVE/NOT_TESTED/BLOCKED`).
  7. `security-incident-response`, `pentest-governance-remediation` e `ai-agent-hardening` estavam em formato enxuto (26 linhas cada) sem referências alinhadas a NIST SP 800-61 Rev. 3, NIST SP 800-115 / WSTG / ASVS 5.0 e OWASP Top 10 for Agentic AI (2026).

## 2. Pesquisa de referências e normas verificadas (2026-12-17)

### Projetos de arquitetura agêntica e ecossistema aberto inspecionados
- **`emanuelmaraujo/ARTEX` (upstream `BaaRai/ARTEX`):** arquitetura de dois grafos sincronizados (Asset Graph + Exploration Graph com âncoras), isolamento fail-closed (`ARTEX_SANDBOX=required`), separação painel/runner/worker/egress-proxy bloqueando RFC1918/loopback/link-local/metadados/NAT64/overlays, regras `argv`, orçamentos de turnos/tokens e enquadramento de saídas não confiáveis contra prompt injection. Aproveitados **exclusivamente** os padrões defensivos e arquiteturais.
- **`emanuelmaraujo/shannon` (upstream `KeygraphHQ/shannon`, AGPL-3.0):** analisados `llms.txt`, `docs/safety.md` e `docs/workspaces.md` (`ccd96a286f63`). Aproveitados conceitos de mapeamento arquitetura/fluxo de dados, checkpoints de workspace retomáveis, formato SARIF 2.1.0 e limites estritos de não-produção; nenhum código AGPL copiado e nenhuma exploração ativa automatizada.
- **Toolchain aberta DFIR/CTI/Detecção:** Velociraptor (VQL), Hayabusa, Chainsaw, Plaso/Timesketch, Volatility 3, Ghidra, `capa`, YARA-X, Sigma, INetSim/FakeNet-NG, CAPEv2, OpenCTI e MISP — documentados como **capacidades intercambiáveis**, nunca dependência rígida de fornecedor.

### Normas e frameworks oficiais consultados (2026-12-17)
- **NIST SP 800-61 Rev. 3** (final em 3 abr. 2025, perfil CSF 2.0): `https://csrc.nist.gov/pubs/sp/800/61/r3/final`
- **NIST SP 800-86** (final em set. 2006): `https://csrc.nist.gov/pubs/sp/800/86/final`
- **NIST SP 800-115** (final em set. 2008): `https://csrc.nist.gov/pubs/sp/800/115/final`
- **MITRE ATT&CK v20.1** (out. 2026 — inclui técnicas de IA e divisão de Defense Evasion em Stealth TA0005 e Defense Impairment TA0112): `https://attack.mitre.org/`
- **MITRE ATLAS v2026.11 / v5.x** (16 táticas, 130+ técnicas, fluxos agênticos): `https://atlas.mitre.org/`
- **MITRE D3FEND Ontology v1.6.0** (ago./set. 2026 — 271 técnicas defensivas em 7 categorias): `https://d3fend.mitre.org/`
- **OWASP Top 10 for Agentic AI (2026)** (`ASI01`–`ASI10`), **OWASP ASVS 5.0** (maio 2025, 17 capítulos), **OWASP WSTG** (4.2 / v5.0) e **MASTG**.
- **OASIS STIX 2.1** (jun. 2021), **OASIS SARIF 2.1.0** (mar. 2020), **FIRST CVSS v4.0**, **EPSS**, **CISA KEV**, **Admiralty Code (STANAG 2511)**, **Diamond Model** e **ACH (Heuer)**.

## 3. Arquitetura escolhida e justificativa de não-redundância

### 6 novas skills (`library.json`, grupo `cyber-investigation`, perfil `cyber-investigation`) + 3 aprimoradas
- **Novas:** `dfir-investigation` (+ `scripts/validate_investigation.py`), `malware-artifact-analysis`, `ai-agent-forensics`, `sandbox-dynamic-analysis`, `osint-threat-intelligence`, `threat-hunting-detection-engineering`.
- **Aprimoradas proporcionalmente:** `security-incident-response`, `pentest-governance-remediation`, `ai-agent-hardening`.
- **Perfil `security` preservado** (`appsec` + `infosec`, compatibilidade com testes existentes) e **novo perfil `cyber-investigation`** (`cyber-investigation` + `appsec` + `infosec` + `ai-agent-hardening`, 22 skills).

### 6 novos agentes especializados (vs. 9 candidatos iniciais) + atualização de `security-auditor`

Cada agente existe por uma **fronteira real de permissão, contexto ou independência**:

| Agente | Role | Permissões | Justificativa arquitetural |
| --- | --- | --- | --- |
| `cyber-investigation-lead` | `investigate` | `[read, web, delegate]` | Coordenador adaptativo, dois grafos, ACH, delegação seletiva a especialistas, seleção sob demanda e refutação; nunca executa amostras |
| `dfir-threat-hunter` | `investigate` | `[read, shell]` | Unifica `dfir-investigator` + `threat-hunting-detection-analyst`: mesma telemetria (endpoint/AD/rede/EDR/SIEM) e parsing local somente leitura |
| `malware-ai-forensics-analyst` | `investigate` | `[read]` | Unifica `malware-behavior-analyst` + `ai-agent-forensics-analyst` sob fronteira **air-gapped somente leitura** (sem shell e sem web — zero execução e zero vazamento externo) |
| `sandbox-lab-operator` | `verify` | `[read, shell]` | Único papel autorizado a verificar preflight fail-closed e executar fixtures benignos ou experimentos aprovados em laboratório isolado |
| `cti-osint-analyst` | `investigate` | `[read, web]` | Contexto externo passivo isolado da execução de artefatos, com portão OPSEC, Admiralty e Diamante |
| `forensic-evidence-reviewer` | `approve` | `[read]` | Aprovador independente (`role: approve` proíbe `shell`, `edit` e `delegate`): desafia conclusões, checa rastreabilidade e emite `APPROVE/REVISE/REJECT` |
| `authorized-pentest-lead` | `investigate` | `[read, web, delegate]` | Coordenador de avaliações técnicas autorizadas (web, APIs, infra, identidade, nuvem, código): RoE fail-closed, *coverage ledger* WSTG/ASVS, cadeias de ataque e SARIF 2.1.0 |
| `threat-attribution-analyst` | `investigate` | `[read, web]` | Especialista em OSINT forense e atribuição de ameaças com ACH, desconto de *false flag*/commodity, anti-doxxing e pacote de encaminhamento legal |

**Expansão operacional (2026-12-19):** além de `validate_investigation.py` e `lab_harness.py`, o ecossistema passou a contar com 5 CLIs executáveis em Python (`assessment_ledger.py`, `osint_graph.py`, `attribution_graph.py`, `static_triage.py` e `benign_sim.py`), validados em `tests/test_cyber_operational_expansion.py` e documentados em [evidências da expansão operacional](evidence/2026-12-19-cyber-operational-expansion.md).

## 4. Contrato determinístico de validação e suíte de 10 cenários sintéticos

- **Validador de dossiê (`skills/dfir-investigation/scripts/validate_investigation.py`):** verifica integridade referencial de `evidence_id`, timestamps UTC + `timestamp_raw`, disciplina epistêmica (`confirmed` não aceita `hypothesis`), proibição de IOC `actionable` com confiança `low`, estados válidos de matriz de capacidades/controles, registro `ignored_and_logged` para prompt injections e rejeição de chaves JSON duplicadas.
- **10 cenários sintéticos benignos (`evals/fixtures/cyber-scenarios/` + `evals/checks/cyber_investigation_check.py`):** cobrem integralmente os 10 desafios investigativos (alerta EDR ambíguo, logs multi-fuso com ruído/FP, diff de cadeia de suprimentos sem execução, agente de IA benigno com tool calls mockadas e tentativa fora de escopo, comparação de duas execuções com variabilidade ambiental, OSINT conflitante com infra compartilhada/histórica, Purple Team com ausência de telemetria vs. não testado, prompt injection em log/README, falha de preflight do sandbox e caso incompleto sem nome de skill).

## 5. Limites por plataforma e honestidade sobre isolamento (3 camadas)

As garantias operacionais se dividem em **três camadas distintas** que nunca devem ser confundidas:

1. **Restrições impostas pela plataforma:**
   - **Claude Code (`2.1.317`):** aplica `tools`/`disallowedTools` (incluindo `Agent` bloqueado em agentes folha/aprovadores); `malware-ai-forensics-analyst` e `forensic-evidence-reviewer` recebem apenas 4 ferramentas de leitura (`Read`, `Grep`, `Glob`, `Skill`).
   - **Codex (`0.178.0-alpha.5`):** não há allowlist por agente; somente leitura é imposta pela plataforma **apenas** quando a sessão pai executa `--sandbox read-only`.
   - **Antigravity (`1.5.32+`):** declara lista explícita de ferramentas e `commandExecutionPolicy: off` nos agentes sem `shell`, com portão de aprovação `request-review`.
2. **Restrições comportamentais:**
   - Em `dfir-threat-hunter` e `sandbox-lab-operator` (que possuem `shell`), o uso somente leitura de comandos depende de disciplina do agente e de política de execução.
   - No Codex com `--sandbox workspace-write`, a proibição de escrita em agentes sem `edit` é apenas comportamental.
   - No Antigravity (`1.5.32`), `init.tools` da sessão ainda exibiu 60 ferramentas do runtime apesar da recusa de 3/3 sondas: trate restrições sem shell como comportamentais + aprovação.
3. **Isolamento externo obrigatório (hipervisor/VM):**
   - **Nenhum CLI de agente (Claude Code, Codex ou Antigravity) nem WSL2/Docker Desktop sozinhos isolam software hostil ou agentes de IA não confiáveis.**
   - No Windows 11 Pro, a arquitetura recomendada é **Hyper-V Geração 2** com vSwitch `Internal` sem roteamento externo, Enhanced Session/clipboard/Guest Services desativados e observador fora da VM (ver [vm-sandbox-blueprint.md](../skills/sandbox-dynamic-analysis/references/vm-sandbox-blueprint.md)).
   - Sem laboratório isolado verificado e aprovação humana nominal, `sandbox-lab-operator` e `lab_harness.py` falham fechados (`BLOCKED` / exit `2`) e entregam análise estática + plano seguro.

Para exemplos de uso, comandos por runtime e combinações recomendadas de especialistas, consulte o [guia prático de operação](cyber-investigation-playbook.md).
