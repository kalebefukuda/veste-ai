# VesteAí

> ⚠️ Esta wiki é **gerada** a partir de `docs/wiki/` no repositório principal. Editar
> pela interface do GitHub não serve: o próximo sync sobrescreve. Abra um PR alterando
> `docs/wiki/`.

Plataforma web que funciona como vitrine de looks, com links de compra centralizados. O **creator**
monta um look, adiciona cada peça com o respectivo link de compra e publica; o
**consumer** navega pelo feed, junta peças de vários looks num carrinho e é
redirecionado para as lojas — com o clique registrado para alimentar as métricas do
creator. A transação acontece na loja externa: o VesteAí não vende, não processa
pagamento de produto e não mantém catálogo próprio.

TCC de Engenharia de Software — Católica SC, 8º semestre, linha Web App.
Autor: Kalebe Fukuda de Oliveira. Entrega: 30/11/2026.

## Páginas

| Página | O que tem |
|---|---|
| [[RFC-VesteAi]] | a proposta aprovada: motivação, requisitos (RF01–RF17, RN01–RN09), modelagem, arquitetura e os diagramas C4 |
| [[Como-rodar-localmente]] | subir o banco, a API e o frontend, rodar as migrations e a suíte de testes |
| [[Deploy-e-infraestrutura]] | o desenho na AWS, o pipeline, as variáveis de ambiente e a ordem do primeiro provisionamento |
| [[ADRs]] | índice das decisões que fecharam uma porta, gerado a partir de `docs/adr/` |
| [[Evidencias]] | cobertura de testes, runs do pipeline e o painel de monitoramento em produção |

## Estado do projeto

| | Estado |
|---|---|
| **Aplicação** | no ar em [vesteai.site](https://vesteai.site), com a API em [api.vesteai.site](https://api.vesteai.site/docs) |
| Conta | cadastro, login, recuperação de senha por e-mail, perfil público em `/@handle`, exportação dos dados e exclusão da conta |
| Looks e peças | rascunho, peças com link, loja, preço e foto (enviada ou colada), edição, imagem do look gerada por IA a partir das fotos das peças, publicação |
| Vitrine | feed público com busca e filtro por ocasião, detalhe do look e redirecionamento para a loja com o clique registrado |
| Favoritos e métricas | favoritos de quem tem conta; cliques por peça visíveis só para o dono do look |
| Pipeline | checagens a cada PR; merge na `dev` publica o staging, merge na `main` publica a API e o front em produção, com aprovação |
| Infraestrutura | Terraform aplicado na AWS (`us-east-2`): ECS Fargate, ALB, RDS, S3 e Secrets Manager |
| Monitoramento | Prometheus ao lado da API, painel e alertas no Grafana Cloud |

O estado medido de cada push está nos [runs do CI](https://github.com/kalebefukuda/veste-ai/actions)
e a análise estática em [SonarCloud](https://sonarcloud.io/project/overview?id=kalebefukuda_veste-ai).

## Como contribuir

Padrão de branch, de commit e o que rodar antes de abrir PR estão em
[CONTRIBUTING.md](https://github.com/kalebefukuda/veste-ai/blob/dev/CONTRIBUTING.md).
As regras de arquitetura que um PR precisa respeitar estão em
[CLAUDE.md](https://github.com/kalebefukuda/veste-ai/blob/dev/CLAUDE.md).
