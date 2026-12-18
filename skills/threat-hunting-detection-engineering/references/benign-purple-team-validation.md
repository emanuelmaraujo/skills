# Validação Purple Team benigna e classificação de cobertura

Referência sob demanda para `threat-hunting-detection-engineering`. Use ao testar pipelines DFIR/EDR/SIEM sem código ofensivo.

## 1. Contrato de fixtures benignos e telemetria sintética

Todo artefato ou simulação usado para validar detecção deve cumprir **todos** os critérios abaixo:
- **Código-fonte 100% revisável e documentado:** objetivo, comportamento exato, escopo permitido, hash SHA-256, limites de execução, procedimento de limpeza e evidência esperada.
- **Zero capacidade hostil:** não possui comprometimento, exploração, evasão de EDR/AV, acesso a credenciais/segredos, persistência furtiva, movimento lateral, propagação, comunicação com terceiros ou efeito destrutivo.
- **Preferência por mecanismos seguros:** use telemetria sintética injetada em ambiente de teste/homologação, arquivos de teste padronizados inofensivos, eventos auditáveis benignos ou simulações oficiais do próprio fabricante do EDR/SIEM.

## 2. Taxonomia obrigatória de resultado (não confunda ponto cego com evasão)

| Status | Definição rigorosa | Erro clássico a evitar |
| --- | --- | --- |
| **`PASS`** | O estímulo benigno foi executado no escopo autorizado, a telemetria chegou na fonte esperada dentro do SLA e a detecção/alerta disparou com contexto investigativo suficiente | Marcar `PASS` quando o evento só apareceu no log bruto sem gerar alerta esperado |
| **`FAIL`** | O estímulo benigno foi executado, **a telemetria bruta chegou íntegra** confirmando visibilidade do evento, mas a regra/controle esperado não detectou ou não preveniu conforme especificado | Marcar `FAIL` sem verificar se o log chegou (se o log não existe, é lacuna de telemetria/visibilidade, não necessariamente falha da regra) |
| **`INCONCLUSIVE`** | O estímulo rodou, mas o sinal foi ambíguo, parcial (ex.: alerta disparou sem processo pai/linha de comando), contaminado por ruído ou contraditório entre sensores | Forçar `PASS` ou `FAIL` quando falta evidência diagnóstica |
| **`NOT_TESTED`** | O cenário estava no escopo planejado, mas não foi exercitado (ex.: sem fixture benigno seguro, fora da janela ou priorizado para ciclo posterior) | Deixar em branco ou contar no denominador de cobertura aprovada |
| **`BLOCKED`** | O teste não pôde ser concluído por ausência de telemetria/sensor desligado, falta de permissão, ambiente indisponível ou falha de pré-requisito | **Chamar ausência de telemetria de "evasão comprovada"** — se o log de DNS ou PowerShell 4104 estava desligado, o achado é *lacuna de visibilidade (`BLOCKED` / requisito de logging)*, não prova de evasão! |

## 3. Matriz de cobertura e ciclo Purple Team

Para cada comportamento validado, registre:
1. `behavior` e técnica ATT&CK/D3FEND de referência.
2. Camada avaliada: `prevention` | `detection` | `telemetry_visibility` | `response_context`.
3. Fonte de log esperada e estado verificado da coleta (sensor/política/retenção).
4. Estímulo benigno utilizado (ID e hash) ou telemetria sintética.
5. Resultado (`PASS` | `FAIL` | `INCONCLUSIVE` | `NOT_TESTED` | `BLOCKED`), tempo até alerta (TTD), qualidade do contexto para o analista e falsos positivos observados.
6. Melhoria priorizada (requisito de logging, nova regra Sigma/YARA-X, ajuste de política), dono sugerido e critério de reteste após aprovação de mudança.
