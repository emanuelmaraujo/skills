# Framework editions in force

Checked on **2026-12-16** at the publisher's own page. Check the edition again before citing it in a new or changed reference, and update this date. References cite the framework and edition; they paraphrase and never copy requirement text.

"Blocked" means the publisher's page could not be read. The edition then comes from the source named in the row, and no clause or wording may be cited from it.

## Security, risk and continuity

| Framework | Edition in force | Note |
| --- | --- | --- |
| [NIST CSF](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final) | 2.0, 2024-02 | |
| [NIST SP 800-30](https://csrc.nist.gov/pubs/sp/800/30/r1/final) | Rev. 1, 2012-09 | Does not use the term "inherent risk" |
| [NIST IR 8286](https://nvlpubs.nist.gov/nistpubs/ir/2025/NIST.IR.8286r1.pdf) | Rev. 1, 2025-12 | Defines inherent, target residual and actual residual risk, and risk owner |
| [NIST SP 800-37](https://csrc.nist.gov/pubs/sp/800/37/r2/final) / [800-39](https://csrc.nist.gov/pubs/sp/800/39/final) | Rev. 2, 2018-12 / 2011-03 | |
| [NIST SP 800-53](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final) | Rev. 5, release 5.2.0, 2025-08 | |
| [NIST SP 800-61](https://csrc.nist.gov/pubs/sp/800/61/r3/final) | Rev. 3, 2025-04 | Now a CSF 2.0 profile; Rev. 2 superseded |
| [NIST SP 800-63](https://csrc.nist.gov/pubs/sp/800/63/4/final) | 63-4, 2025-07 | |
| [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final), [800-34](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final), [800-40](https://csrc.nist.gov/pubs/sp/800/40/r4/final), [800-88](https://csrc.nist.gov/pubs/sp/800/88/r2/final) | 2020-08; Rev. 1, 2010; Rev. 4, 2022-04; Rev. 2, 2025-09 | |
| ISO/IEC 27001, 27002, 27005 | 2022 (27001 with Amd 1:2024) | Blocked at iso.org; editions from a [committee document](https://committee.iso.org/files/live/sites/jtc1sc27/files/resources/SC27%20COMM%20DOC%2011%202025(1120.pdf) of 2025-10 |
| ISO 31000, ISO 22301 | 2018; 2019 with Amd 1:2024 | Blocked at iso.org; both under revision. Confirm before citing |
| [CIS Controls](https://www.cisecurity.org/controls/v8-1) | 8.1, 2024-06 | |
| Open FAIR: [O-RT](https://publications.opengroup.org/c251), [O-RA](https://publications.opengroup.org/c250) | 3.1 and 2.1, 2025-05 | Full text needs a login; not read |
| [MITRE ATT&CK](https://attack.mitre.org/resources/versions/) | 20.1 | Since v19 "Defense Evasion" is split in two tactics |
| [MITRE D3FEND](https://d3fend.mitre.org/api/version.json) | 1.6.0, 2026-08 | |

## Vulnerabilities and supply chain

| Framework | Edition in force | Note |
| --- | --- | --- |
| [CVSS](https://www.first.org/cvss/v4.0/specification-document) | 4.0, 2023-11 | |
| [EPSS](https://www.first.org/epss/faq) | Model dated 2026-06-15 in the daily file | 30-day probability; FIRST says not to multiply it by CVSS |
| [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities) | Living catalog | [BOD 26-04](https://www.cisa.gov/news-events/directives/bod-26-04-prioritizing-security-updates-based-risk) (2026-06-10) revoked BOD 19-02 and BOD 22-01. Binding only on US federal civilian agencies |
| SSVC | [CISA guide](https://www.cisa.gov/resources-tools/resources/stakeholder-specific-vulnerability-categorization-ssvc), 2022-11; [CERT/CC](https://certcc.github.io/SSVC/howto/deployer_tree/) 2026.10.0 | Two different sets of outcomes; do not mix them |
| [NVD](https://www.nist.gov/news-events/news/2026/04/nist-updates-nvd-operations-address-record-cve-growth) | Operation changed 2026-04 | No longer scores every CVE; a missing score is not a low score |
| VEX | [OpenVEX](https://raw.githubusercontent.com/openvex/spec/main/OPENVEX-SPEC.md) 0.2.0; [CSAF](https://docs.oasis-open.org/csaf/csaf/v2.0/os/csaf-v2.0-os.html) 2.0 | CSAF 2.1 is not yet an OASIS Standard |
| [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final) | SP 800-218 v1.1, 2022-02 | v1.2 is a draft |
| [SLSA](https://slsa.dev/spec/v1.2/) | 1.2, 2025-11 | Adds a source track |
| [CycloneDX](https://cyclonedx.org/specification/overview/), [SPDX](https://github.com/spdx/spdx-spec/releases/tag/3.0.1) | 1.7; 3.0.1 | The ISO edition of SPDX is still 5962:2021 |
| [CWE Top 25](https://cwe.mitre.org/top25/archive/2026/2026_cwe_top25.html) | 2026, published 2026-12-16 | Ranks not comparable with 2025 |

## Application security

| Framework | Edition in force | Note |
| --- | --- | --- |
| [OWASP Top 10](https://top10.owasp.org/2025/) | 2025 | SSRF is now inside A01 |
| [OWASP API Security Top 10](https://api-security.owasp.org/editions/2023/en/0x04-release-notes/) | 2023 | |
| [OWASP ASVS](https://asvs.owasp.org/) | 5.0.0, 2025-05 | Requirement numbers differ from 4.0.3 |
| [OWASP SAMM](https://github.com/owaspsamm/core/releases/tag/v2.2.0), [WSTG](https://owasp.org/projects/web-security-testing-guide) | 2.2.0; 4.2 | WSTG 5.0 is not released |
| [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) | 2008-09 | Old, still final. PTES: official site blocked |

## AI

| Framework | Edition in force | Note |
| --- | --- | --- |
| [NIST AI RMF](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-ai-rmf-10) | 1.0, 2023-01 | A successor is an initial public draft of 2026-12-09 |
| [NIST generative AI profile](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence) | AI 600-1, 2024-07 | |
| ISO/IEC [42001](https://webstore.iec.ch/en/publication/90574), [42005](https://webstore.iec.ch/en/publication/107659), [23894](https://webstore.iec.ch/en/publication/82914) | 2023; 2025; 2023 | iso.org blocked; editions from the IEC store |
| [OWASP Top 10 for LLM applications](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/) | 2026 | Published 2026-08-03. [The ten entries](https://genai.owasp.org/top-10-for-llm-applications-2026/) were renumbered: always give the year with the ID |
| [OWASP Top 10 for agentic applications](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) | "For 2026", 2025-12 | |
| [MITRE ATLAS](https://github.com/mitre-atlas/atlas-data/releases/tag/v2026.11) | Data v2026.11 | Monthly releases; IDs move |
| EU AI Act | Regulation 2024/1689 as amended by [2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng) | High-risk dates moved to 2027-12-02 (Annex III) and 2028-08-02 (Annex I), read on the [Commission's AI Act timeline](https://ai-act-service-desk.ec.europa.eu/en/ai-act/timeline/timeline-implementation-eu-ai-act). EUR-Lex returned an empty page on direct reading; its text was seen only through a search result. Optional overlay, only where it applies |

## IT management (check again in Phase 3)

[ITIL Version 5](https://www.itil.com/Itil-News-and-Announcements/itil-version-5-explained) is being released in phases; ITIL 4 remains available, with its modules planned to end on 2027-12-31. The pages read give no release date. [COBIT 7](https://www.isaca.org/about-us/newsroom/press-releases/2026/isaca-launches-updated-cobit-7-with-enhanced-assessment-model-and-modern-digital-platform) was announced on 2026-11-19; the status of COBIT 2019 was not stated there. [FinOps Framework 2026](https://www.finops.org/insights/2026-finops-framework/). [DORA](https://dora.dev/guides/dora-metrics/) now has five metrics. ISO/IEC 20000-1:2018 with Amd 1:2024, iso.org blocked.
