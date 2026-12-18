# Inteligência consumível pelo SOC, proveniência de software e STIX 2.1

Referência sob demanda para `osint-threat-intelligence`.

## 1. Investigação passiva de proveniência de software e pacotes

Ao investigar um repositório, pacote ou ferramenta de terceiros suspeita:
1. **Linhagem do projeto:** data de criação do repositório/conta, histórico de commits e releases, cadência normal vs. mudança abrupta, troca recente de mantenedores ou transferência de propriedade.
2. **Coerência de distribuição:** o pacote publicado no registro (npm/PyPI/Docker Hub/GitHub Releases) tem link de origem verificável, assinatura/attestation (Sigstore/SLSA/GPG) e histórico compatível com o repositório oficial?
3. **Sinais comunitários e advisories:** CVEs, GitHub Security Advisories (GHSA), alertas de CERTs, issues de segurança e relatos técnicos primários — separando opinião de fórum de evidência técnica verificável.
4. **Fronteira ética:** registre apenas a identidade pública de projeto/mantenedor vinculada à distribuição do software; nunca conduza investigação pessoal intrusiva.

## 2. Critérios de relatório consumível pelo SOC

Todo relatório CTI para operação de defesa deve conter:
- **Relevância para o ambiente (BLUF):** por que isso importa (ou não importa) para o caso atual.
- **Tabela de indicadores separada em duas faixas:**
  - `analytical`: para busca/correlação em SIEM/EDR (ex.: IP compartilhado, ASN, domínio de serviço legítimo abusado, indicador histórico).
  - `actionable`: candidato a bloqueio/alerta apenas quando (a) confiança ≥ `medium`, (b) risco de falso positivo avaliado como `low` ou mitigado por contexto, (c) janela de validade definida (ex.: 30–90 dias para revisão) e (d) **aprovação humana do SOC/rede antes da aplicação**.
- **Lista explícita de indicadores descartados/não bloqueáveis:** evita que outro analista perca tempo bloqueando CDN, DNS público ou indicador obsoleto.
- **Citações datadas:** fonte, tipo (primária/secundária), data de publicação da fonte, data de consulta e nota Admiralty.

## 3. Intercâmbio estruturado: STIX 2.1 e ecossistema aberto

Use **STIX 2.1** (OASIS Standard, aprovado em junho de 2021; transporte via TAXII 2.1) apenas quando o consumidor (OpenCTI, MISP, SIEM/SOAR) precisar ingerir entidades e relacionamentos estruturados:

- **Objetos SDO/SCO mais úteis em investigações defensivas:** `indicator` (com `pattern_type: "stix"`, `valid_from`, `valid_until`, `confidence` 0–100), `observed-data`, `infrastructure`, `malware`, `attack-pattern` (referência ATT&CK), `report`, `relationship` (`indicates`, `uses`, `communicates-with`, `related-to`).
- **Marcação TLP (FIRST TLP 2.0):** aplique marcação adequada (`TLP:CLEAR`, `TLP:GREEN`, `TLP:AMBER`, `TLP:AMBER+STRICT`, `TLP:RED`) conforme política da organização; nunca exporte `TLP:AMBER`/`RED` ou dados internos para comunidades externas sem aprovação.
- **Plataformas abertas de referência:** **OpenCTI** (nativo em STIX 2.1 com suporte à escala Admiralty) e **MISP** (compartilhamento de eventos e atributos com taxonomias TLP/Admiralty).

## 4. Fontes oficiais consultadas (2026-12-17)

- **OASIS STIX 2.1 Official Standard** (junho de 2021): https://docs.oasis-open.org/cti/stix/v2.1/stix-v2.1.html
- **FIRST Traffic Light Protocol (TLP) 2.0:** https://www.first.org/tlp/
- **MITRE ATT&CK v20.1** (outubro de 2026): https://attack.mitre.org/
- **Diamond Model of Intrusion Analysis** (Caltagirone, Pendergast & Betz, 2013): https://www.activeresponse.org/wp-content/uploads/2013/07/diamond.pdf
