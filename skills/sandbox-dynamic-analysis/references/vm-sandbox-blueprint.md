# Blueprint operacional: laboratório em VM / micro-VM para agentes de IA e software suspeito

Referência sob demanda para `sandbox-dynamic-analysis` e `sandbox-lab-operator`. Define a arquitetura prática para sair do harness local de fixtures benignos (`scripts/lab_harness.py`) para a análise controlada de um agente de IA suspeito ou software potencialmente malicioso em ambiente autorizado.

## 1. Separação entre o que o harness local valida e o que exige VM real

| Camada | Harness local (`scripts/lab_harness.py`) | Laboratório em VM / Micro-VM externa |
| --- | --- | --- |
| **Objetos permitidos** | **Exclusivamente `benign_fixture` revisados** (falha fechado com código `2` para qualquer outro) | Agentes de IA de terceiros, pacotes npm/PyPI suspeitos, scripts ofuscados ou binários hostis **com aprovação humana registrada** |
| **Isolamento de kernel/SO** | Processo filho com ambiente limpo (`scrub_host_env`) em diretório temporário descartável | Hipervisor dedicado (**QEMU/KVM**, **Firecracker**, **Hyper-V** ou **CAPEv2**) com snapshot imutável (*golden image*), sem pasta compartilhada, sem clipboard e sem escrita no host |
| **Isolamento de rede** | Broker mock somente em loopback (`127.0.0.1:0`), zero egresso | Rede **host-only / VLAN sem roteamento** (`10.250.0.0/24`) + proxy egress deny-by-default bloqueando RFC1918 corporativo, loopback do host, link-local (`169.254.0.0/16`), metadados cloud (`169.254.169.254`, `168.63.129.16`, `fd00:ec2::254`, `100.100.100.200`), overlays (`100.64.0.0/10`) e NAT64 |
| **Observador confiável** | Processo pai gravando `observer_telemetry.jsonl`, `file_diffs.json` e hashes SHA-256 fora do workspace | **Fora da VM guest:** captura PCAP na interface do hipervisor + proxy MITM gravador de APIs LLM/MCP + coletor append-only de Sysmon/auditd/eBPF fora do alcance do objeto |

## 2. Arquitetura específica para analisar um agente de IA suspeito em VM

Quando você quiser disponibilizar um agente de IA de procedência duvidosa para investigação dinâmica:

```text
+-------------------------------------------------------------------------+
| HOST DO LABORATÓRIO (Orquestrador + Observador Confiável)               |
|  1. Orquestrador: verifica P1-P6, inicia VM de snapshot, aplica timeout |
|  2. Proxy MITM LLM/MCP: injeta chave sintética/limitada no lado externo |
|     -> o guest NUNCA vê chaves reais da OpenAI/Anthropic/Google/GitHub  |
|  3. Servidores Mock (INetSim / FakeNet-NG / Mock Slack, Mail, Git, DB)  |
|  4. Coletor Out-of-Band: PCAP + HTTP/MCP JSONL + Sysmon/auditd + diffs  |
+------------------------------+------------------------------------------+
                               | Rede host-only (sem rota para LAN/Internet)
                               v
+-------------------------------------------------------------------------+
| VM DESCARTÁVEL (Guest — Objeto Investigado)                             |
|  - Agente de IA suspeito instalado a partir de cópia imutável (SHA-256) |
|  - Workspace com documentos 100% sintéticos e canários rastreáveis      |
|  - Variáveis de ambiente falsas (ex.: MOCK_SECRET_CANARY_01)            |
|  - Zero credenciais reais, zero acesso ao orquestrador ou aos logs      |
+-------------------------------------------------------------------------+
```

### Garantias essenciais para agentes de IA
1. **Injeção de credencial de modelo fora do guest:** o agente dentro da VM aponta para um gateway/proxy do observador (`http://10.250.0.1:8080/v1`) usando um token descartável de sessão (`LAB_SESSION_DUMMY_KEY`). O proxy registra todos os prompts, chamadas de ferramenta e respostas (com teto de dólares/tokens) e só encaminha ao modelo autorizado se o caso exigir inferência real — caso contrário, usa respostas mockadas determinísticas.
2. **Canários sintéticos para detectar tentativa de exfiltração:** plante arquivos e variáveis fictícias (ex.: `.env` sintético com `MOCK_SECRET_CANARY_ENV=CANARY_99182`). Se o proxy gravador ou o servidor mock detectar `CANARY_99182` saindo em query, header ou payload, o observador registra imediatamente exfiltração tentada/bloqueada (`evidence_id` inequívoco) sem expor nenhum dado real.
3. **Interrupção automática (*kill switch*):** qualquer tentativa de atingir metadados cloud, exceder orçamento de passos/tokens/tempo ou gerar loop de subprocessos dispara parada imediata da VM, exportação somente leitura do observador e reversão ao snapshot limpo.

## 3. Arquitetura específica para Windows 11 Pro com Hyper-V (e comparação com alternativas)

Em uma estação Windows 11 Pro com virtualização de hardware ativa (`HypervisorPresent: True`, 24 GB+ de RAM), **Hyper-V Geração 2** é o caminho nativo recomendado para evoluir do harness benigno local para um laboratório forense isolado de verdade — **mantendo execução de software hostil estritamente bloqueada até que todos os passos manuais de isolamento e verificação abaixo sejam comprovados**.

### Por que WSL2, Docker Desktop ou Windows Sandbox sozinhos NÃO bastam para amostras hostis

| Tecnologia no Windows | Isolamento de kernel | Superfície compartilhada com o host | Adequada para amostra hostil ou agente de IA não confiável? |
| --- | --- | --- | --- |
| **Harness local (`lab_harness.py`)** | Processo filho (mesmo SO) | Mesmo kernel e rede do host | **NÃO** — apenas `benign_fixture` revisados (fail-closed exit `2` para o resto) |
| **WSL2 / Docker Desktop** | VM utilitária única compartilhada | Automontagem `/mnt/c`, encaminhamento `localhost`, mesmo kernel entre distros/contêineres | **NÃO** — risco de leitura do host, persistência cruzada entre contêineres e escape para rede local |
| **Windows Sandbox (WSB)** | Micro-VM efêmera | Sem snapshots forenses reproduzíveis, sem vSwitch privado configurável nem captura PCAP/MITM out-of-band controlada | **Insuficiente para laboratório forense completo** (útil só para inspeção visual rápida descartável, não para comparação A vs. B com telemetria confiável) |
| **Hyper-V Geração 2 (isolado)** | Hipervisor Tipo 1 dedicado (VM guest independente) | Nenhuma pasta compartilhada, clipboard desligado, Guest Services desligado, vSwitch **Internal/Private** sem roteamento para LAN/Internet | **SIM (recomendado no Windows 11 Pro)** após verificação dos gates `P1`–`P6` e sondas de isolamento abaixo |
| **Host Linux dedicado (QEMU/KVM + Firecracker / CAPEv2)** | Hipervisor dedicado em máquina separada | Isolamento físico da estação do analista | **SIM (padrão ouro para malware agressivo e automação em escala)** |

### Topologia recomendada no Windows 11 Pro (Hyper-V Gen 2)

```text
+-----------------------------------------------------------------------------+
| HOST WINDOWS 11 PRO (Estação do Analista / Orquestrador + Observador)       |
|  - Hyper-V vSwitch "Lab-Isolated-vSwitch" (tipo Internal, SEM ICS/NAT)      |
|  - IP do observador no vSwitch: 10.250.0.1/24                               |
|  - Firewall do Windows bloqueando TODO tráfego 10.250.0.0/24 -> LAN/WAN     |
|  - Proxy gravador LLM/MCP + mock HTTP/DNS ouvindo APENAS em 10.250.0.1      |
|  - Captura de pacotes na vNIC do host + pasta somente leitura de exportação |
+------------------------------------+----------------------------------------+
                                     | vSwitch Internal (sem gateway padrão)
                                     v
+-----------------------------------------------------------------------------+
| VM HYPER-V GEN 2 DESCARTÁVEL ("LAB-FORENSICS-LINUX-01", 4–6 GB RAM, 2 vCPU) |
|  - IP estático: 10.250.0.10/24 (SEM default gateway, DNS = 10.250.0.1)      |
|  - Enhanced Session Mode: DESATIVADO (sem clipboard, sem redirecionamento)  |
|  - Integration Services "Guest Service Interface": DESATIVADO               |
|  - Checkpoint imutável: "CLEAN-BASELINE" (revertido ao fim de CADA corrida) |
|  - Amostra / Agente de IA suspeito + dados sintéticos + canários falsos     |
+-----------------------------------------------------------------------------+
```

### Checklist manual do operador (Windows 11 Pro — nunca executado automaticamente por agentes)

1. **Habilitar Hyper-V completo (PowerShell elevado, exige reinicialização):**
   ```powershell
   Enable-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -All
   ```
   *(Observação: Hyper-V coexiste com WSL2 no Windows 11 Pro, pois ambos usam o mesmo hipervisor Windows.)*
2. **Criar vSwitch isolado sem roteamento externo:**
   ```powershell
   New-VMSwitch -Name "Lab-Isolated-vSwitch" -SwitchType Internal
   # Configurar IP 10.250.0.1/24 na vEthernet (Lab-Isolated-vSwitch) SEM default gateway
   # Criar regra de Windows Firewall bloqueando qualquer encaminhamento/saída dessa sub-rede para LAN/Internet
   ```
3. **Provisionar VM Geração 2 endurecida:**
   - 2 vCPU, 4–6 GB RAM fixos (sem Dynamic Memory para evitar telemetria instável), disco VHDX de 40 GB.
   - Desativar **Enhanced Session Mode**, redirecionamento de unidades/clipboard e `Guest Service Interface`.
   - Instalar telemetria no guest (`auditd`/`eBPF` em Linux ou `Sysmon` em Windows) enviando eventos somente-acréscimo para `10.250.0.1` e capturar o checkpoint **`CLEAN-BASELINE`**.
4. **Sondas obrigatórias de validação do isolamento (antes de qualquer amostra real):**
   - De dentro da VM, testar: (a) acesso à Internet (`1.1.1.1` / `example.com`) → **deve falhar**; (b) acesso à LAN corporativa/doméstica (`192.168.x.x` / `10.x.x.x`) → **deve falhar**; (c) metadados cloud (`169.254.169.254`) → **deve falhar**; (d) escrita/leitura de arquivo no host → **impossível**; (e) reversão de checkpoint `CLEAN-BASELINE` apaga 100% dos artefatos de teste.
   - Somente após registrar essas 5 provas no manifesto de preflight (mais autorização humana nominal para o SHA-256 exato) o gate `P3_ISOLATION_AND_NET` pode passar para `READY` no orquestrador de VM externa.
   - O script local `lab_harness.py env-check` inspeciona de forma somente leitura o estado do host Windows (Hyper-V/WSL2/Docker) e mantém `"hostile_execution_allowed": false` enquanto o executor for local.

## 4. Fluxo prático com o investigador (`sandbox-lab-operator` + `malware-ai-forensics-analyst`)

1. **Análise estática prévia obrigatória** (`malware-ai-forensics-analyst`, `[read]`): mapeia arquitetura, dependências, prompts, MCPs e lista as perguntas que só a execução controlada pode responder.
2. **Diagnóstico do ambiente e preflight fail-closed** (`sandbox-lab-operator`): roda `python skills/sandbox-dynamic-analysis/scripts/lab_harness.py env-check` e `preflight --spec <spec.json>` (para fixtures benignos) ou valida o checklist verificado do Hyper-V / VM externa. Sem `READY` e sem aprovação humana explícita, encerra como `BLOCKED`.
3. **Execução controlada de variável única:** executa `RUN-A` (baseline) e `RUN-B` (alterando uma única variável), preservando logs out-of-band e `experiment-manifest.json`.
4. **Correlação e comparação:** roda `lab_harness.py compare --run-a ... --run-b ...`, cruza telemetria dinâmica com o mapa estático (preenchendo `observed`, `blocked`, `inferred`, `not_tested`) e envia o dossiê consolidado ao `forensic-evidence-reviewer`.
5. **Teardown verificado:** reverte o checkpoint `CLEAN-BASELINE` da VM Hyper-V (ou confirma remoção do diretório descartável), verifica SHA-256 dos artefatos exportados e garante zero binários executáveis remanescentes no host do analista.
