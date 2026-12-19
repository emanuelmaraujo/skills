# Simulação Benigna de Telemetria e Validação de Controles (`scripts/benign_sim.py`)

Referência sob demanda para `threat-hunting-detection-engineering`, `dfir-threat-hunter` e `sandbox-lab-operator`.

## 1. Princípio de segurança

O simulador `scripts/benign_sim.py` gera exclusivamente **telemetria sintética e marcadores inertes** (`BENIGN_SIMULATION_MARKER`) para validar pipelines de EDR/XDR, SIEM, regras defensivas e procedimentos de investigação. Ele **nunca** produz malware funcional, exploits, shellcode ou técnicas operacionais de evasão.

## 2. Cenários auditáveis embutidos (`generate`)

```sh
python skills/threat-hunting-detection-engineering/scripts/benign_sim.py list-scenarios
python skills/threat-hunting-detection-engineering/scripts/benign_sim.py generate \
  --scenario credential-access-sim --out ./sim-out
```

- `supply-chain-hook-sim`: simula execução benigna de `postinstall`, proxy TLS bloqueado e ruído operacional (`OneDriveUpdater.exe`).
- `ai-agent-tool-poisoning-sim`: simula observador MCP bloqueando leitura fora de escopo (`/etc/shadow`) e acesso a metadados (`169.254.169.254`).
- `credential-access-sim`: simula processo PowerShell com marcador benigno combinada a uma fonte **deliberadamente desabilitada** (`powershell_4104: disabled`) e DNS degradado (`degraded_drop_40pct`), para testar rigorosamente a distinção entre **`BLOCKED`**, **`INCONCLUSIVE`**, **`FAIL`** e **`PASS`**.
- `false-positive-gitops-sim`: simula renovação agendada de certificado com ticket de mudança aprovado (`CHG-SIM-9001`), validando resistência a falsos positivos.

## 3. Avaliação determinística de cobertura (`evaluate-detections`)

```sh
python skills/threat-hunting-detection-engineering/scripts/benign_sim.py evaluate-detections \
  --telemetry ./sim-out --rules ./sim-out/default_rules.json --out ./sim-out/coverage.json
```

Regras de classificação aplicadas automaticamente:
- Fonte `disabled` / `absent` / `offline` → **`BLOCKED`** (jamais "evasão comprovada").
- Fonte `not_applicable` ou sem eventos aplicáveis → **`NOT_TESTED`**.
- Fonte `degraded` sem disparo → **`INCONCLUSIVE`**.
- Fonte `healthy` com evento aplicável e regra disparada → **`PASS`** (com `evidence_ids`).
- Fonte `healthy` com evento aplicável e regra sem disparo → **`FAIL`** (lacuna real de detecção a corrigir).
