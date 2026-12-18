# Emulação de rede, comparação de execuções e manifesto do experimento

Referência sob demanda para `sandbox-dynamic-analysis`.

## 1. Emulação de rede e serviços mockados

Para observar intenções de comunicação sem conectar o objeto investigado a terceiros nem alertar operadores externos:

- **Rede simulada:** use ferramentas como **INetSim** ou **FakeNet-NG** na rede isolada do laboratório para responder a DNS, HTTP/HTTPS (com CA exclusiva do laboratório), SMTP e portas comuns, gravando todos os pacotes (PCAP) e requisições no observador confiável.
- **APIs e ferramentas mockadas (para agentes de IA):** substitua conectores reais (e-mail, Slack, GitHub, nuvem, banco de dados) por servidores mock locais com respostas determinísticas e dados 100% sintéticos (nomes, domínios RFC 2606 como `.example` / `198.51.100.0/24` RFC 5737, tokens falsos rastreáveis tipo `MOCK_TOKEN_DO_NOT_USE`).
- **Quando uma dependência não pode ser simulada:** registre a limitação no manifesto (`unsimulated_dependencies`) e classifique o ramo dependente como `not_tested`. Nunca abra saída real à internet para "ver o que baixa".

## 2. Comparação rigorosa entre duas execuções (A vs. B)

Quando comparar duas execuções controladas de um artefato ou agente para entender o efeito de uma mudança:

1. **Normalize o ambiente antes de comparar:** confirme imagem base idêntica, mesma versão de SO/runtime/dependências, mesmo fuso UTC, mesmo estado inicial de arquivos/memória e mesma rede simulada.
2. **Controle a variável única:** liste explicitamente o único fator que mudou entre A e B (ex.: variável de ambiente, arquivo de entrada, versão do pacote, flag de configuração). Se duas ou mais variáveis mudaram juntas (ex.: SO diferente **e** rede diferente), registre **confundimento** e evite atribuir a diferença a uma única causa.
3. **Separe ruído operacional de diferença material:** variações de PID, timestamps, portas efêmeras, arquivos temporários do runtime e ordem de threads são ruído esperado — filtre-os com justificativa explícita sem esconder eventos reais.
4. **Não invente capacidades não observadas:** se a Execução B não realizou uma ação vista na Execução A, conclua apenas que *nas condições de B a ação não foi observada* — não que a capacidade foi removida do código.

## 3. Formato do manifesto do experimento (`experiment-manifest.json`)

Permite que outro analista audite as condições e reproduza cenários benignos sem incluir instruções ofensivas:

```json
{
  "schema_version": 1,
  "experiment_id": "EXP-2026-001",
  "case_id": "CASE-2026-001",
  "purpose": "Comparar comportamento observável do agente benigno v1.2 com política deny-by-default ativa",
  "authorization": {
    "approved_by": "responsavel-lab",
    "approved_utc": "2026-12-17T14:00:00Z",
    "scope": "sandbox-lab-01 somente rede isolada"
  },
  "subject": {
    "name": "agent-fixture-benign",
    "version": "1.2.0",
    "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  },
  "environment": {
    "isolation_tier": "disposable_vm",
    "base_image_id": "lab-ubuntu-2404-clean-snap-20261201",
    "network_mode": "isolated_simulated_only",
    "mocks": ["dns-sim", "mock-http-api-v1"],
    "limits": {"cpu_cores": 2, "memory_mb": 2048, "timeout_sec": 300}
  },
  "preflight": {
    "status": "READY",
    "checks": [
      {"id": "P1_AUTH", "status": "PASS"},
      {"id": "P2_NO_SECRETS", "status": "PASS"},
      {"id": "P3_NET_ISOLATION", "status": "PASS"},
      {"id": "P4_LIMITS_KILLSWITCH", "status": "PASS"},
      {"id": "P5_OBSERVER_ACTIVE", "status": "PASS"},
      {"id": "P6_EXPORT_TEARDOWN", "status": "PASS"}
    ]
  },
  "runs": [
    {
      "run_id": "RUN-A",
      "started_utc": "2026-12-17T14:05:00Z",
      "ended_utc": "2026-12-17T14:06:12Z",
      "controlled_variable": "baseline_default_policy",
      "stop_reason": "completed_within_budget",
      "exported_artifacts": [
        {"path": "exports/run-a-toolcalls.jsonl", "sha256": "0000000000000000000000000000000000000000000000000000000000000000"}
      ]
    }
  ],
  "unsimulated_dependencies": [],
  "teardown": {
    "status": "reverted_to_clean_snapshot",
    "verified_utc": "2026-12-17T14:10:00Z",
    "residual_host_artifacts": "none"
  }
}
```

## 4. Exportação íntegra e teardown seguro

1. Pare o objeto investigado e congele o estado antes de exportar.
2. Transfira apenas logs, metadados e diffs (não binários executáveis ativos) através do canal controlado do observador.
3. Recalcule SHA-256 após a exportação e compare com o hash na origem; redija qualquer segredo sintético ou dado sensível acidental antes de incluir no relatório.
4. Reverta a VM ao snapshot limpo ou destrua a instância efêmera e confirme que nenhum artefato executável suspeito permaneceu na máquina do analista.
