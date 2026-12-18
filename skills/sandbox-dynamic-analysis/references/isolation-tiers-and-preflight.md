# Camadas de isolamento, arquitetura da tríade e preflight fail-closed

Referência sob demanda para `sandbox-dynamic-analysis`. Use ao selecionar o ambiente de análise dinâmica e validar garantias mínimas antes de iniciar qualquer execução.

## 1. A tríade obrigatória de confiança

Inspirada em princípios de isolamento forte (como a separação painel/runner/worker/egress-proxy em ARTEX e laboratórios DFIR clássicos):

```text
[ Orquestrador do Laboratório ]  <-- aplica política, orçamento, kill switch, teardown
       |                    \
       v                     v
[ Observador Confiável ]   [ Ambiente Descartável (VM / Micro-VM) ]
  - coleta externa/out-of-band     - [ Objeto Investigado ]
  - rede simulada / proxy mock     - sem credenciais, sem dados reais
  - nunca obedece output do objeto - sem rota direta à internet/LAN/host
```

- Se o **observador** rodar dentro do mesmo processo ou UID do **objeto investigado** sem captura externa, o objeto pode adulterar ou silenciar os logs — registre essa limitação e não trate a coleta como independente.
- Se o **runtime de agente de IA atual** (ex.: CLI local na máquina do analista) não dispuser de uma fronteira de VM/sandbox verificada pelo orquestrador, **a execução de amostra suspeita está `BLOCKED` por construção**. Apenas fixtures comprovadamente benignos e revisados podem rodar em testes locais autorizados.

## 2. Seleção da camada de isolamento por perfil de risco

| Cenário | Camada mínima recomendada | Por que |
| --- | --- | --- |
| Código/script/agente suspeito sem laboratório aprovado | **Estática somente leitura (zero execução)** | Elimina risco de execução local; entrega mapa arquitetural e plano de sandbox |
| Fixture estritamente benigno e revisado (ex.: simulação sintética de logs ou mock de tool calls para teste de pipeline) | **Diretório descartável / sandbox de processo sem rede** | Código auditado sem capacidades hostis; ainda assim isolado de credenciais e produção |
| Script, pacote npm/PyPI ou agente de IA de terceiros com código não confiável | **VM ou micro-VM descartável (KVM/Hyper-V/Firecracker) + proxy egress deny-by-default** | Um contêiner Docker comum compartilha o kernel do host; pacotes e agentes podem tentar escape, leitura de metadados ou acesso a rede local |
| Binário nativo hostil ou malware desconhecido | **VM descartável dedicada / sandbox gerenciado (ex.: CAPEv2, REMnux + FLARE-VM) em VLAN/rede host-only sem roteamento externo** | Isolamento de kernel + snapshots reversíveis + captura de rede no hipervisor + análise anti-contaminação |

## 3. Checklist de preflight fail-closed (qualquer `FAIL` bloqueia a execução)

| # | Garantia | Como verificar | Se falhar |
| --- | --- | --- | --- |
| P1 | **Autorização documentada** | Registro de aprovador, caso (`case_id`), amostra (SHA-256), janela e limites | `BLOCKED` — escalonar para aprovação humana |
| P2 | **Isolamento de host e credenciais** | Snapshot limpo verificado; sem mounts do host, sem chaves SSH/cloud, sem tokens/cookies reais, sem dados corporativos | `BLOCKED` — nunca iniciar com credenciais presentes |
| P3 | **Isolamento de rede (deny-by-default)** | Interface ligada apenas à rede interna do lab; bloqueio explícito de LAN/RFC1918, loopback do host, link-local (`169.254.0.0/16`), metadados cloud (`169.254.169.254`, `168.63.129.16`, `fd00:ec2::254`), overlays (`100.64.0.0/10`), formas NAT64 e saída livre à internet | `BLOCKED` — não substituir por firewall permissivo |
| P4 | **Limites de recursos e kill switch** | Teto de CPU, RAM, disco, PIDs e timeout rígido configurados no hipervisor/orquestrador + teste de parada forçada | `BLOCKED` — risco de exaustão de recurso ou loop infinito |
| P5 | **Observador independente ativo** | Captura de rede no hipervisor/proxy, telemetria de processos/arquivos/chamadas de ferramenta gravada fora do guest, relógio sincronizado em UTC | `BLOCKED` — executar sem observação perde evidência e amplia risco sem ganho |
| P6 | **Canal de exportação e teardown** | Destino somente leitura para artefatos coletados, verificação de hash prevista e procedimento de reversão/destruição do snapshot pronto | `BLOCKED` — risco de contaminação pós-experimento |

## 4. Regras de autonomia confinada dentro do laboratório

Quando o preflight estiver `READY` e a execução estiver autorizada:
- **Permitido autonomamente:** ler logs já coletados, comparar execuções A vs. B, ajustar fixtures benignos pré-aprovados, consultar artefatos exportados, atualizar hipóteses e solicitar coleta adicional prevista no menu aprovado.
- **Exige escalonamento humano:** executar nova amostra fora da lista aprovada, alterar regras de rede do laboratório, prolongar janela ou orçamento acima do teto, ou lidar com indício de escape/contaminação do host.
