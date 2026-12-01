# Evidências

Onde conferir, sem depender do autor, cobertura de testes, pipeline e monitoramento. Os
links apontam para o que é gerado a cada push; os números abaixo são da data indicada.

## Cobertura de testes

| Lado | Medido | Meta da disciplina | Onde conferir |
|---|---|---|---|
| Backend | **98,49%** de linhas | 75% | job `backend — lint and tests` do [run de 24/11/2026](https://github.com/kalebefukuda/veste-ai/actions/runs/45502301426) |
| Frontend | **91,99%** de linhas | 25% | job `frontend — lint and build` do mesmo run |
| Total | **93,1%** | — | [SonarCloud](https://sonarcloud.io/component_measures?id=kalebefukuda_veste-ai&metric=coverage), atualizado a cada análise |

- O backend roda contra um PostgreSQL 16 de verdade, levantado pelo próprio job.
- O CI derruba o build se a cobertura do backend cair abaixo de 90%
  (`--cov-fail-under` em `.github/workflows/ci.yml`).
- Toda regra de negócio tem teste com o código da regra no nome, de `test_rn01_...` a
  `test_rn09_...`.

## CI/CD

| O quê | Onde |
|---|---|
| Todos os runs | [Actions → ci.yml](https://github.com/kalebefukuda/veste-ai/actions/workflows/ci.yml) |
| Um deploy de produção completo | [run de 16/11/2026](https://github.com/kalebefukuda/veste-ai/actions/runs/43789568252): checagens, imagem no ECR, migrations, nova revisão no ECS, `/health` e front publicado, com aprovação no ambiente `production` |
| Definição do pipeline | [`.github/workflows/ci.yml`](https://github.com/kalebefukuda/veste-ai/blob/dev/.github/workflows/ci.yml) e o porquê no [ADR-0030](https://github.com/kalebefukuda/veste-ai/blob/dev/docs/adr/0030-deploy-pelo-pipeline.md) |
| Teste do próprio pipeline | [`backend/tests/test_pipeline.py`](https://github.com/kalebefukuda/veste-ai/blob/dev/backend/tests/test_pipeline.py) trava as garantias do deploy: pull request nunca publica, produção exige aprovação, falha no deploy derruba o job |

## Monitoramento

Painel de produção no Grafana Cloud, em 01/12/2026, janela de 24 horas: requisições por
minuto e por rota, erros 5xx, disponibilidade, tempo de resposta (p95) contra o RNF03,
gerações por IA, cliques para as lojas, memória e CPU da API.

![Painel do VesteAí no Grafana Cloud](https://raw.githubusercontent.com/kalebefukuda/veste-ai/dev/docs/assets/evidencias/grafana-producao.png)

- A API expõe as métricas numa porta interna; um Prometheus em modo agente roda como
  segundo container da task e envia ao Grafana Cloud. O desenho está em
  [[Deploy-e-infraestrutura]] e o porquê no
  [ADR-0029](https://github.com/kalebefukuda/veste-ai/blob/dev/docs/adr/0029-monitoramento-com-prometheus-e-grafana-cloud.md).
- O painel é versionado em
  [`infra/monitoring/grafana/dashboards/vesteai.json`](https://github.com/kalebefukuda/veste-ai/blob/dev/infra/monitoring/grafana/dashboards/vesteai.json)
  e sobe igual no ambiente local com `docker compose up`.
- Saúde da API a qualquer momento: [api.vesteai.site/health](https://api.vesteai.site/health).
