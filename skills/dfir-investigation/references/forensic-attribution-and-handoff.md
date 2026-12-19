# Atribuição Forense de Ameaças, ACH e Encaminhamento Legal (`scripts/attribution_graph.py`)

Referência sob demanda para `dfir-investigation` e `threat-attribution-analyst`. Define como correlacionar evidências forenses de um incidente com campanhas, infraestrutura e grupos publicamente documentados sem cair em acusações indevidas nem desanonimização invasiva.

## 1. Escada epistêmica de atribuição (tetos obrigatórios)

| Nível | O que pode afirmar | O que NÃO pode afirmar |
| --- | --- | --- |
| `insufficient_evidence` | Evidências insuficientes, contraditórias ou apenas ferramentas/infraestrutura genéricas | Nenhum vínculo com campanha ou ator |
| `activity_cluster` | Conjunto consistente de indicadores/TTPs técnicos agrupáveis como cluster próprio (ex.: `CLUSTER-2026-04`) | Identidade do grupo ou operador |
| `known_campaign_overlap` | Sobreposição técnica documentada (infraestrutura dedicada, artefatos ou TTPs específicos) com campanha pública datada | Autoria definitiva sem excluir reutilização/false flag |
| `documented_actor_hypothesis` | Hipótese concorrente líder apontando vínculo com grupo publicamente documentado (confiança calibrada `medium`/`low`, sempre preservando alternativas) | Identificação jurídica de pessoa física |

**Regra inegociável:** correlação técnica + OSINT passivo **nunca** estabelece atribuição jurídica de uma pessoa física.

## 2. Hipóteses concorrentes (ACH) e desconto de falsos sinais

- Teste sempre **no mínimo duas hipóteses concorrentes**, incluindo alternativas como ferramental commodity/vazado, infraestrutura compartilhada/alugada, *false flag* (strings de idioma, carimbos de compilação ou fusos forjados) e cluster distinto não catalogado.
- Evidências marcadas com `shared_or_commodity_tooling` ou `false_flag_suspected` recebem redução explícita de peso diagnóstico; contradições recebem penalidade 1,5x maior (princípio de Heuer).

## 3. Higiene anti-doxxing e Pacote de Encaminhamento às Autoridades

Execute o correlacionador determinístico sobre o caso estruturado:

```sh
python skills/dfir-investigation/scripts/attribution_graph.py correlate \
  --case attribution_case.json --out attribution_report.json
```

O script:
1. Gera o **digest de dois grafos** (nós de ativos/evidências + âncoras de hipóteses).
2. Executa o **guardrail anti-doxxing**, sinalizando qualquer CPF, SSN, telefone pessoal ou endereço residencial para redação imediata.
3. Monta automaticamente o **`authority_handoff_pack`** quando o fechamento da atribuição exigir registros protegidos por sigilo (`isp_subscriber_logs`, `registrar_billing_records`, `hosting_kyc_payment`, `exchange_kyc_records`, `telecom_cdr`, `platform_private_audit_logs`), listando hashes SHA-256 preservados, carimbos UTC, destinatários competentes (CSIRT/CERT, autoridade policial/MP, DPO/Jurídico) e checklist de cadeia de custódia.
