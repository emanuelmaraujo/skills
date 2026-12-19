# Disciplinas de OSINT, Resolução de Entidades e Grafo (`scripts/osint_graph.py`)

Referência sob demanda para `osint-threat-intelligence`, `cti-osint-analyst` e `threat-attribution-analyst`.

## 1. Separação formal das três disciplinas de OSINT

| Disciplina | Foco principal | Fontes típicas | Artefatos e limites |
| --- | --- | --- | --- |
| **OSINT Geral** (`general_osint`) | Procedência de informações, verificação cruzada, resolução de entidades e cronologia pública | Registros públicos, repositórios/documentação oficial, arquivos web, anúncios de fornecedores, releases | Separa fato primário de eco secundário; nunca faz doxxing ou coleta de PII privada |
| **Cyber Threat Intelligence** (`cti`) | Infraestrutura, campanhas, relacionamentos Modelo Diamante e inteligência acionável para o SOC | RDAP/WHOIS, BGP/ASN, DNS passivo/DoH, Certificate Transparency (`crt.sh`), bases CTI/CERT, pacotes npm/PyPI | Separa `analytical` vs. `actionable`, sinaliza CDN/nuvem compartilhada e exporta STIX 2.1 |
| **OSINT Forense** (`forensic_osint`) | Preservação auditável com carimbo UTC, hash SHA-256 de respostas, cadeia de custódia e integridade probatória | Capturas imutáveis de fontes públicas/autorizadas com registro de URL, cabeçalho, data UTC e hash | Preserva evidência pronta para revisão independente ou encaminhamento legal; proíbe acesso intrusivo |

## 2. Automação operacional com `scripts/osint_graph.py`

1. **Portão OPSEC obrigatório (`opsec-check`):** bloqueia IPs privados/loopback/link-local/metadados, domínios `.local`/`.internal`/`.corp`, URLs com tokens em query string, hashes privados corporativos (`do_not_upload`) e identificadores pessoais sensíveis (`cpf`, `ssn`, `phone`, `email_personal`).
2. **Enriquecimento passivo com hash de custódia (`enrich`):** roda offline por padrão; com `--live` consulta exclusivamente APIs públicas passivas autorizadas (**RDAP**, **Cloudflare DoH**, **`crt.sh`**, **GitHub API**, **PyPI JSON**, **npm registry**) registrando `fetched_utc` e `response_sha256`.
3. **Resolução de entidades, detecção de reporte circular e grafo (`build-graph`):**
   ```sh
   python skills/osint-threat-intelligence/scripts/osint_graph.py build-graph \
     --input bundle.json --out graph.json --svg graph.svg --stix bundle.stix.json
   ```
   - Unifica aliases na entidade canônica (`resolved_merges`), calcula centralidade e componentes conexos (`NetworkX` ou fallback stdlib), detecta **reporte circular** (vários artigos copiando a mesma fonte primária = 1 fonte independente), preserva **contradições** entre afirmações, reconstrói a **cronologia UTC** e exporta JSON + **STIX 2.1** + **SVG editorial**.
