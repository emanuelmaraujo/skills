# Gates, implantação gradual e emergência

Consulta para os passos 7 a 10. Prazos e percentuais são prática de partida, não norma: ajuste ao volume e à criticidade e registre quem aprovou.

## Tabela de partida

| Verificação | Na contribuição | No release | Se a ferramenta cair no release |
| --- | --- | --- | --- |
| Segredo novo detectado | Bloqueia; se não for falso positivo, aciona a revogação (passo 1), mesmo sem saber se está ativo | Bloqueia | Fecha |
| Lockfile divergente | Bloqueia | Bloqueia | Não se aplica: é o próprio instalador |
| Mudança em arquivo do pipeline | Exige o dono | Só branch protegida | Fecha |
| Ação ou imagem sem hash | Avisa, depois bloqueia | Bloqueia após a onda | Fecha |
| Dependência nova vulnerável, com correção | Bloqueia se grave e alcançável ou já explorada | Reavalia o artefato final | Fecha, com via de emergência |
| Dependência vulnerável sem correção | Avisa | Decisão do dono, com vencimento | Fecha, com via de emergência |
| Análise estática | Só regras de alta precisão e achados novos | Reaproveita só o resultado do mesmo commit; senão, executa | Fecha se não houver resultado do mesmo commit |
| Assinatura e origem do artefato | Não se aplica | Bloqueia na implantação | Fecha; exige plano para o verificador fora do ar |

Vulnerabilidade divulgada depois do release não passa por gate nenhum: reavalie os SBOMs do que está em produção por agenda.

## Avanço e recuo

Para gates sujeitos a falso positivo; os determinísticos bloqueiam após um teste curto.

1. **Observar** (2 a 4 semanas): registre o que teria bloqueado, a precisão numa amostra lida por pessoa e o tempo acrescentado.
2. **Avisar:** mostre ao autor o achado e a correção. Avance quando pelo menos 90% dos achados da amostra forem corretos e houver dono para dúvidas.
3. **Bloquear:** comece por poucos repositórios. Recue para aviso se a taxa de exceções passar de 5% das execuções ou se uma falha da própria ferramenta parar entregas. Recuar o gate não recua permissões nem separação de eventos.

Acompanhe com denominador: repositórios cobertos sobre os que publicam em produção, implantações verificadas sobre o total (inclusive as manuais), exceções vencidas sobre abertas, usos da emergência sobre implantações.

Exceção leva: gate, escopo exato (repositório, regra, componente), motivo, compensação, dono, aprovador diferente do autor e vencimento. Vencida, volta a bloquear; não se renova sozinha.

## Via de emergência

| Pode dispensar | Nunca dispensa |
| --- | --- |
| Espera de adoção de versão nova | Identidade individual de quem executa |
| Análise demorada, refeita logo depois | Duas pessoas, sendo uma diferente do autor |
| Janela de mudança | Artefato identificado por digest e commit |
| Bloqueio por vulnerabilidade já conhecida | Registro fora do alcance de quem usa a via |

- O acesso expira sozinho (prática: 1 a 4 horas) e dispara alerta na abertura.
- Nomeie suplentes: via que depende de uma pessoa de férias leva ao atalho com a conta de administrador.
- Depois: execute o que foi pulado, integre a correção à branch principal, confira se o acesso fechou e revise no próximo dia útil.
- Ensaie a cada seis meses e após trocar plataforma, inclusive com registro de artefatos ou provedor de identidade indisponível.

## Provas de fronteira

Em repositório de teste autorizado, com valor falso no lugar do segredo:

- Contribuição externa: variável ausente, token incapaz de escrever, cache do release inalterado.
- Branch comum: pedido de credencial de produção negado **pelo provedor**, não só pulado pelo pipeline.
- Outro repositório da mesma organização: credencial federada negada.
- Novo commit após aprovação: exige nova aprovação.
- Artefato alterado, sem proveniência ou vindo de outro repositório: implantação recusada nos três casos.
- Check obrigatório pulado ou cancelado: integração não liberada.
- Versão anterior: volta concluída com os verificadores ligados, com tempo medido.

## Vocabulário para exigências externas

Se pedirem "SLSA" ou um formato de SBOM, confirme versão, trilha, nível e quem verifica. Edições em vigor, verificado em 2026-12-16: [SLSA 1.2](https://slsa.dev/spec/v1.2/) (inclui trilha de código-fonte), [CycloneDX 1.7](https://cyclonedx.org/specification/overview/), [SPDX 3.0.1](https://github.com/spdx/spdx-spec/releases/tag/3.0.1) e [NIST SSDF, SP 800-218 v1.1](https://csrc.nist.gov/pubs/sp/800/218/final). Escolha o formato que o consumidor do SBOM consegue ler.
