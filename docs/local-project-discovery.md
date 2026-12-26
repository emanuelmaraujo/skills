# Descoberta por contexto local

O comando `python scripts/skills.py discover "pedido" --project <pasta>` continua usando o contexto canônico do projeto. Esta extensão opcional recebe pistas curtas de quem opera a biblioteca. Configure no checkout **da biblioteca**, em `.skills-local/contexts.json`. O arquivo está excluído do Git e não é instalado nem sincronizado.

```json
{
  "D:/Projetos/exemplo": [
    {
      "terms": ["prévia", "revisar vídeo"],
      "skill": "video-delivery-qa",
      "check": "Verifique fala, legendas e transições no arquivo exportado."
    }
  ]
}
```

Use a pasta absoluta real, nomes do catálogo e uma condição observável. Termos são expressões literais por palavras, sem distinção de caixa ou acentos. A ordem das regras importa. Até duas orientações aparecem na saída e em `project_guidance` no JSON de descoberta não micro. Esses sinais ajustam a pontuação sem selecionar outro workflow. Uma orientação pode ser exibida mesmo quando a skill não entra na lista curta. Durante um workflow ativo não há bônus local. Pedidos micro podem retornar antes da leitura.

O seletor sobe pelas pastas até encontrar a correspondência ou uma fronteira Git. Não lê regras executáveis do produto. Não inclua dados pessoais, segredos ou autorizações. O vínculo é por caminho, não por branch. Reavalie ao trocar de produto no mesmo checkout. Para desativar, remova a entrada local. Um perfil inválido ou um nome de skill inexistente não acrescenta orientação.
