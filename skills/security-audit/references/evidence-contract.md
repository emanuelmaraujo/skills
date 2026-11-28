# Contrato de evidência

Mantenha um arquivo JSON por auditoria. Use referências a arquivos e linhas, nomes de testes ou identificadores de evidência sanitizados. Registre o commit ou identificação equivalente em `source_ref`.

```json
{
  "schema_version": 2,
  "source_ref": "commit-ou-revisao",
  "scope": ["src/orders"],
  "coverage": [
    {
      "id": "C-01",
      "surface": "orders",
      "boundary": "user-to-api",
      "control": "resource authorization",
      "status": "reviewed",
      "evidence": "src/orders/handler.ts:38"
    }
  ],
  "findings": [
    {
      "id": "F-01",
      "coverage_id": "C-01",
      "collector": "responsavel-1",
      "evidence_id": "E-01",
      "title": "Autorização no handler",
      "status": "needs_validation",
      "severity": "high",
      "confidence": "medium",
      "location": "src/orders/handler.ts:38",
      "evidence": "Inspeção inicial identifica a verificação no handler",
      "recommendation": "Conferir o controle efetivo antes de classificar"
    }
  ]
}
```

Cobertura aceita `reviewed`, `pending`, `blocked` e `out_of_scope`. Para os três últimos, informe `reason`. Para um achado, `needs_validation` mantém a hipótese aberta, `confirmed` requer revisão independente registrada e `rejected` requer `reason`. A revisão independente inclui `reviewer`, `method` (revisão estática ou teste funcional benigno) e `evidence`. O método e a identidade só devem ser declarados quando observados. Uma evidência estática independente não comprova execução. A prioridade (`severity`) e a certeza (`confidence`) permanecem independentes.

Prefira a versão 2 para novos registros. Cada achado tem `collector` e `evidence_id`. Para confirmação, a segunda verificação tem `reviewer` distinto, `source_ref` igual à revisão auditada e `evidence_id` distinto do inicial. Uma correção reavaliada pode registrar `retest` com `source_ref` da correção, `evidence_id` e `result` (`passed`, `failed` ou `blocked`). A versão 1 continua legível e compatível. IDs diferentes são verificações estruturais. Para afirmar independência ou execução, confira a evidência e o responsável no processo real.

Rode da raiz da skill com Python disponível. O script lê e verifica apenas o arquivo indicado e não interpreta comandos ou referências dentro do JSON.

```sh
python scripts/validate_audit.py audit.json
```

Use versão anterior do registro apenas como insumo para comparação, preservando seus resultados. Documente quais unidades foram revisadas, bloqueadas, ficaram pendentes ou fora de escopo. Na falta de verificador independente, nenhum achado ganha confirmação por conveniência.
