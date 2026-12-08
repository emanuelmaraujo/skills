# Seleção de Automação, Engenharia de Fluxos e Governança

Referência sob demanda para `enterprise-automation-design`. O conhecimento aqui é transferível entre plataformas (Microsoft Power Platform, n8n, APIs/Python, RPA e soluções híbridas).

## 1. Matriz de decisão: qual abordagem escolher?

| Critério | Regra / Script / SQL | Low-code (Power Automate / Apps / n8n) | Integração API / Backend | RPA (Interface) | IA / IDP + HITL |
| --- | --- | --- | --- | --- | --- |
| **Tipo de entrada** | Estruturada | Estruturada (formulários, M365, SaaS) | Estruturada, alto volume | Tela de legado sem API | Não estruturada (PDF, e-mail, texto livre) |
| **Previsibilidade** | Muito alta | Alta | Muito alta | Média/Baixa (quebra se UI muda) | Probabilística (exige validação) |
| **Velocidade de entrega** | Alta | Muito alta | Média | Média | Média |
| **Manutenibilidade em escala** | Alta (com Git/testes) | Média (exige ALM/CoE) | Muito alta | Baixa (alto custo de manutenção) | Média (exige monitoramento de deriva) |
| **Armadilha principal** | Scripts "órfãos" na máquina de alguém | Shadow IT, conexões em conta pessoal, custos de conectores Premium | Over-engineering para fluxo simples | Tratar RPA como solução definitiva | Alucinação ou vazamento de dados sem validação |

**Composição real de soluções:** na prática corporativa, soluções maduras combinam camadas — por exemplo, captura estruturada (formulário/app) + armazenamento governado (banco/Dataverse) + fluxo determinístico de aprovação + extração assistida por IA apenas no documento não estruturado + monitoramento centralizado.

## 2. Engenharia defensiva de automações (lições de produção)

1. **Aprovações seguras:** após um bloco de aprovação, use ramos explícitos para `Approve` e `Reject` e um caminho separado para `Timeout / Error / Unknown`. Nunca use `if resultado == Approve else marcar como Rejeitado` — isso converte quedas de rede ou expirações em rejeições falsas de negócio.
2. **Idempotência e reexecução:** use chaves naturais de negócio (ex.: `ID_nota_fiscal + versão`) para checar se o registro já foi criado/atualizado antes de inserir novamente.
3. **Update vs. Upsert:** distinga explicitamente atualizar um registro existente (falhando se não existir) de criar-ou-atualizar (upsert), evitando duplicação silenciosa de cadastros.
4. **Licenciamento e limites de plataforma (ex.: Power Platform / M365):**
   - Verifique cedo se gatilhos HTTP, Dataverse, conectores SQL/SAP ou volumes altos exigem licenças Premium ou plano por fluxo — isso altera radicalmente o TCO.
   - Evite usar listas do SharePoint como banco relacional de alto volume (>5.000 itens com consultas complexas ou alta concorrência) quando Dataverse ou banco SQL é mais adequado.
5. **Human-in-the-Loop (HITL) proporcional:** defina limiares objetivos de confiança ou valor financeiro (ex.: extração com confiança < 95% ou pagamento acima de R$ X cai na fila de revisão humana com os campos destacados e link para o documento original).

## 3. Governança contra Shadow IT e Shadow AI (Centro de Excelência enxuto)

Mesmo em empresas pequenas ou médias, cinco controles evitam o caos das automações abandonadas:
- **Inventário único de automações em produção:** nome, objetivo, dono de negócio, dono técnico, sistemas tocados, dados pessoais tratados e criticidade.
- **Zero dependência de conta pessoal:** fluxos críticos rodam com identidade de serviço/aplicação gerenciada, nunca sob o login individual de quem pode sair da empresa.
- **Políticas de DLP e fronteiras de dados:** bloquear conectores que misturam dados internos sensíveis com serviços públicos não homologados (ex.: copiar dados de clientes para nuvem pessoal ou LLM sem contrato corporativo).
- **Separação de ambientes e ALM mínimo:** desenvolver e testar com dados sintéticos fora de produção; versionar definições (soluções/JSON/Git) e documentar rollback.
- **Revisão trimestral de saúde e valor:** desligar automações sem uso, corrigir fluxos com alta taxa de falha e conferir se o tempo economizado prometido de fato ocorreu.

## 4. Mensuração honesta de ROI em automação

Não calcule ROI apenas multiplicando "minutos economizados × salário". Desconte:
- Custo de licenças recorrentes e infraestrutura.
- Tempo gasto tratando exceções que a automação não resolve.
- Custo anual de manutenção (tipicamente 15–25% do esforço inicial para APIs/low-code e 30–50% para RPA de tela).
Meça também ganhos qualitativos reais: redução de erros de digitação, redução do lead time de atendimento e trilha completa de auditoria.
