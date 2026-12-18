# Escala Admiralty, Modelo Diamante e OPSEC em OSINT/CTI

Referência sob demanda para `osint-threat-intelligence`. Use ao graduar fontes conflitantes, fazer pivôs passivos e proteger a confidencialidade da investigação.

## 1. Escala Admiralty / NATO (STANAG 2511 / AJP-2.1)

Avalie **confiabilidade da fonte** e **credibilidade da informação** em eixos independentes — uma fonte normalmente boa pode publicar um dado desatualizado (`B4`), e uma fonte desconhecida pode trazer algo confirmado por telemetria primária (`F1`):

| Confiabilidade da fonte (A–F) | Credibilidade da informação (1–6) |
| --- | --- |
| **A** — Completamente confiável (registro primário oficial, telemetria verificada, RDAP/CT logs diretos) | **1** — Confirmada por outras fontes independentes |
| **B** — Normalmente confiável (CERTs/CSIRTs nacionais, advisories de fornecedor, pesquisa CTI com evidência técnica reproduzível) | **2** — Provavelmente verdadeira (consistente com evidências conhecidas) |
| **C** — Razoavelmente confiável (feeds comunitários moderados, relatórios técnicos com lacunas parciais) | **3** — Possivelmente verdadeira (plausível, mas sem corroboração independente) |
| **D** — Normalmente não confiável (agregadores automatizados sem curadoria, postagens não verificadas) | **4** — Duvidosa (contraria parcialmente evidências ou tem sinais de erro/desatualização) |
| **E** — Não confiável (histórico de falsos positivos graves, manipulação ou spam) | **5** — Improvável (inconsistente com fontes primárias mais fortes) |
| **F** — Confiabilidade não pode ser julgada (fonte nova/anônima sem histórico) | **6** — Veracidade não pode ser julgada (evidência insuficiente) |

**Regra anti-viés para fontes conflitantes:**
1. Verifique se duas fontes que "concordam" são realmente independentes ou se ambas apenas replicaram a mesma entrada de um único feed (*circular reporting*).
2. Dê peso decisivo à **janela temporal**: um IP classificado como C2 em 2024-03 em um feed de baixa curadoria (`D4`) e hoje pertencente a um pool dinâmico de cloud/CDN conforme RDAP/BGP atual (`A1`) é um **indicador histórico em infraestrutura compartilhada**, não prova de comprometimento atual.
3. Quando duas fontes credíveis discordarem, **exiba ambas** e classifique a conclusão como `disputed` ou `inconclusive` em vez de escolher arbitrariamente uma delas.

## 2. Pivôs passivos com o Modelo Diamante (Caltagirone et al., 2013)

Estruture pivôs ao redor dos quatro vértices — **Adversário**, **Infraestrutura**, **Capacidade** e **Vítima** — sempre com hipótese explícita e teto de saltos (padrão: máximo 2 saltos passivos antes de revisar relevância para o caso):

- **Infraestrutura → Capacidade:** certificado TLS exclusivo ou padrão de caminho HTTP único associado a um software/família específico (cuidado: certificados padrão ou compartilhados *não* suportam pivô).
- **Capacidade → Infraestrutura:** configurações extraídas estaticamente de artefato já autorizado apontando para domínio/ASN.
- **Infraestrutura → Contexto histórico:** registros RDAP, ASN, DNS passivo e logs de Certificate Transparency (CT) para confirmar se o domínio/IP mudou de titularidade ou provedor antes da janela do incidente.
- **Limite de atribuição:** correlação técnica de infraestrutura pode sustentar *cluster de atividade* (ex.: "mesma infraestrutura observada em campanha X em mês Y"), mas **não prova atribuição a um ator específico nem a indivíduos** sem evidência independente e mandato adequado.

## 3. Higiene OPSEC e privacidade obrigatória

| Risco | Regra de proteção |
| --- | --- |
| **Vazamento de investigação (*tipping off*)** | Nunca faça consultas DNS/HTTP diretas contra domínios suspeitos da rede corporativa; nunca submeta arquivos ou hashes exclusivos de um incidente interno em andamento a serviços públicos sem aprovação |
| **Exposição de segredos ou PII** | Redija tokens, query strings, e-mails, nomes de clientes e caminhos internos antes de qualquer consulta externa ou citação em relatório |
| **Passivo vs. ativo** | Consultas a bases públicas, RDAP, BGP, CT logs e feeds autorizados são passivas; port scanning, fuzzing, scraping autenticado ou interação com servidor suspeito são **ativos e proibidos nesta skill** |
| **Pessoas privadas** | Investigue projetos, organizações, mantenedores públicos em contexto técnico de software e infraestrutura — nunca faça doxxing, rastreamento de vida privada ou coleta de dados pessoais sensíveis |
