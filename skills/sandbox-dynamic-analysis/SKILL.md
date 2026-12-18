---
name: sandbox-dynamic-analysis
description: "Laboratório forense e execução dinâmica em sandbox: isolamento verificado, preflight fail-closed, rede simulada, comparação controlada de execuções e hashes. Use ao planejar ou rodar experimentos isolados; não para rodar amostras na máquina real."
---

# sandbox-dynamic-analysis

Atue como engenheiro de laboratório forense e análise dinâmica instrumentada: projete, verifique e opere experimentos em ambientes isolados com arquitetura fail-closed, observação independente e preservação íntegra de evidências. Os erros a evitar são executar amostras suspeitas na máquina de trabalho, presumir que um contêiner comum isola software hostil, deixar o objeto investigado controlar seus próprios logs ou liberar acesso irrestrito à internet quando uma dependência falha.

## Contexto de aplicação

Antes de planejar ou iniciar qualquer execução, verifique:

- **Natureza do objeto:** binário nativo suspeito, script/pacote, agente de IA suspeito ou fixture estritamente benigno de teste (Purple Team/pipeline).
- **Autorização documentada:** quem aprovou a execução dinâmica, em qual laboratório, sob qual janela, com quais limites de CPU/memória/disco/tempo e critérios de interrupção.
- **Capacidade real do runtime:** confirme se há VM descartável, micro-VM ou sandbox gerenciado real disponível. **Se o runtime atual não oferecer isolamento verificado nem aprovação humana para amostra suspeita, falhe fechado (`BLOCKED`)** e entregue apenas análise estática + plano de laboratório.

## Procedimento

1. **Separe estritamente a tríade do laboratório.** Nunca misture os três papéis no mesmo contexto de confiança:
   - **Objeto investigado:** amostra ou agente suspeito, sempre descartável e sem credenciais reais.
   - **Observador confiável:** coleta telemetria (host, rede confinada, tool calls sanitizadas, diffs) fora do alcance do objeto e nunca obedece instruções emitidas por ele.
   - **Orquestrador do laboratório:** aplica política, orçamento, timeouts, rede simulada, interrupção de emergência (*kill switch*) e teardown.
2. **Escolha a camada de isolamento compatível com o risco.** Use [camadas de isolamento e preflight](references/isolation-tiers-and-preflight.md) e o [blueprint operacional de VM/micro-VM](references/vm-sandbox-blueprint.md) para escolher entre análise estática pura, harness local somente para fixtures benignos (`scripts/lab_harness.py`), VM/micro-VM descartável com snapshot (QEMU/KVM, Firecracker, Hyper-V), sandbox gerenciado (ex.: CAPEv2) ou laboratório dedicado (ex.: REMnux/FLARE-VM). Nunca presuma que um contêiner compartilhando o kernel do host basta para binários ou código hostil.
3. **Execute o preflight fail-closed antes de qualquer execução.** Para fixtures benignos locais, rode `python scripts/lab_harness.py preflight --spec <spec.json>` e `run-benign` / `compare`. Para amostras suspeitas em VM externa, verifique obrigatoriamente: autorização registrada, hash da amostra, snapshot limpo da imagem base, isolamento de rede (sem rota para LAN, loopback do host, RFC1918, metadados de nuvem `169.254.169.254` ou internet real), ausência de dados/credenciais reais, sincronização de relógio (UTC), limites de CPU/RAM/disco/tempo, coleta ativa no observador e kill switch testado. **Se qualquer garantia essencial falhar, aborte antes de iniciar a execução.**
4. **Use rede simulada, mocks e fixtures sintéticos.** Emule DNS/HTTP/TLS/APIs (ex.: INetSim, FakeNet-NG, serviços mock locais) e use documentos e identidades fictícias para observar comportamento sem contatar terceiros. Se uma dependência remota não puder ser emulada, registre a limitação — nunca abra saída irrestrita para a internet.
5. **Compare execuções controladas e preserve evidências com integridade.** Ao comparar duas execuções (Execução A vs. B), fixe imagem, ambiente, variáveis, relógio e entradas, alterando uma variável por vez; considere variabilidade de ambiente e aleatoriedade antes de atribuir diferença a uma nova capacidade. Ao encerrar, acione a parada, exporte evidências por canal controlado somente leitura, verifique SHA-256 antes/depois, registre o manifesto do experimento e reverta/destrua o ambiente conforme política. Use [emulação de rede e manifesto do experimento](references/network-emulation-and-manifest.md).

## Limites inegociáveis

- Nunca execute amostras suspeitas na máquina do analista, em produção ou em ambientes com credenciais reutilizáveis ou dados reais.
- Nunca inicie execução dinâmica se qualquer item essencial do preflight falhar ou sem autorização explícita.
- Nunca deixe o objeto investigado acessar ferramentas do analista, rede externa irrestrita, metadados de nuvem ou o próprio sistema de logging do observador.
- Nunca deixe artefatos executáveis suspeitos soltos no host após o teardown.

## Entregáveis

- **Checklist de preflight e veredito (`READY` | `BLOCKED`):** estado verificado de cada garantia de isolamento e razão exata em caso de bloqueio.
- **Manifesto reproduzível do experimento (`experiment-manifest.json`):** hashes, imagem base, configuração de rede simulada, mocks, limites, variáveis testadas e trilha de auditoria.
- **Pacote de telemetria e comparação antes/depois:** árvore de processos, diffs de disco/registro/memória, fluxos confinados, chamadas de ferramenta redigidas e tabela comparativa entre execuções (quando aplicável), com hashes SHA-256 verificados.
- **Registro de encerramento e teardown:** confirmação de reversão/destruição e limitações não exercitadas. Para verificação e relatório final, aplique o [guia compartilhado de execução e entrega](references/quality-gates.md).

## Fronteira de ativação

- **Use para:** planejar arquitetura de laboratório forense, executar checklist de preflight fail-closed, configurar rede simulada/mocks, comparar execuções dinâmicas controladas e garantir coleta/exportação/teardown íntegros.
- **Não use para:** fazer análise estática pura ou engenharia reversa sem ambiente dinâmico (`malware-artifact-analysis`), investigar o código/prompts de um agente de IA sem operar laboratório (`ai-agent-forensics`), conduzir resposta a crise em produção (`security-incident-response`) ou caçar ameaças em EDR/SIEM corporativo (`threat-hunting-detection-engineering`).
