# VesteAí

**Curadoria de looks com os links de compra no mesmo lugar.** Quem monta o look (o
*creator*) publica cada peça com o link da loja em que ela existe; quem se inspira (o
*consumer*) abre o look e vai direto para a peça, sem precisar pedir o link nos
comentários. Cada clique é contado e vira métrica para o creator.

[![CI](https://github.com/kalebefukuda/veste-ai/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/kalebefukuda/veste-ai/actions/workflows/ci.yml)
[![Quality Gate](https://sonarcloud.io/api/project_badges/measure?project=kalebefukuda_veste-ai&metric=alert_status)](https://sonarcloud.io/project/overview?id=kalebefukuda_veste-ai)
[![Coverage](https://sonarcloud.io/api/project_badges/measure?project=kalebefukuda_veste-ai&metric=coverage)](https://sonarcloud.io/component_measures?id=kalebefukuda_veste-ai&metric=coverage)
[![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-blue)](LICENSE)

TCC de Engenharia de Software · Católica SC · 8º semestre · linha Web Apps ·
Kalebe Fukuda de Oliveira

| | |
|---|---|
| **Aplicação em produção** | [vesteai.site](https://vesteai.site) |
| **API (OpenAPI)** | [api.vesteai.site/docs](https://api.vesteai.site/docs) |
| **RFC** | [wiki/RFC-VesteAi](https://github.com/kalebefukuda/veste-ai/wiki/RFC-VesteAi) |
| **Wiki** | [github.com/kalebefukuda/veste-ai/wiki](https://github.com/kalebefukuda/veste-ai/wiki) |
| **Decisões (ADRs)** | [wiki/ADRs](https://github.com/kalebefukuda/veste-ai/wiki/ADRs) · fonte em [`docs/adr/`](docs/adr/) |
| **Qualidade** | [SonarCloud](https://sonarcloud.io/project/overview?id=kalebefukuda_veste-ai) · [runs do pipeline](https://github.com/kalebefukuda/veste-ai/actions) |
| **Evidências** | [cobertura, deploy e painel de monitoramento](https://github.com/kalebefukuda/veste-ai/wiki/Evidencias) |
| **Pôster do Demo Day** | [PDF em A0](docs/poster/poster-vesteai.pdf) · fonte em [`docs/poster/`](docs/poster/) |

---

## O problema

Look bom no Instagram ou no TikTok termina com dezenas de comentários pedindo *"link
please"*, e boa parte fica sem resposta. Do outro lado, quem monta o look não tem
onde reunir as peças de lojas diferentes nem como saber se alguém clicou.

A pesquisa com usuários, o benchmark (Pinterest, LTK, OQVestir) e a origem da demanda
estão no [RFC, seção 1](https://github.com/kalebefukuda/veste-ai/wiki/RFC-VesteAi#1-visão-do-produto-e-impacto-o-problema).

> **Não é e-commerce.** O VesteAí não vende, não processa pagamento de produto e não
> mantém catálogo. A compra acontece na loja externa; a plataforma é a ponte entre a
> inspiração e a loja.

## A solução

![Feed público do VesteAí em produção](docs/assets/readme/feed.png)

| Para quem | O que dá para fazer |
|---|---|
| **Visitante** | navegar pelo feed público, buscar, filtrar por ocasião, abrir o look e ir para a loja de cada peça, ver o perfil público de um creator em `/@handle` |
| **Usuário com conta** | salvar looks favoritos, editar o perfil, exportar os próprios dados e excluir a conta |
| **Creator** | montar um look em rascunho, cadastrar peças com nome, link, loja, preço e foto (enviada ou colada com Cmd/Ctrl+V), gerar a imagem do look com IA a partir das fotos das peças, publicar e acompanhar os cliques de cada peça |

As regras que o sistema garante, cada uma com teste que leva o código da regra no
nome (`test_rn04_...`):

| Regra | O que garante |
|---|---|
| RN01 · RN02 | só quem está autenticado cria, edita ou remove look, e salva favorito |
| RN03 | feed e links de compra são públicos |
| RN04 | look só é publicado com pelo menos uma peça com link de compra, e com imagem |
| RN05 | peça exige nome e link de compra |
| RN07 | creator só mexe nos próprios looks (403 nos dos outros) |
| RN08 | o clique só conta quando há redirecionamento de fato |
| RN09 | as métricas de clique só aparecem para o dono do look |

O detalhe de requisitos (RF, RNF e RN), personas, casos de uso e fluxos está no
[RFC, seção 2](https://github.com/kalebefukuda/veste-ai/wiki/RFC-VesteAi#2-engenharia-de-requisitos).

## Arquitetura

```mermaid
flowchart TB
    U([Navegador]) -->|vesteai.site| W["Next.js 14 na Vercel<br/>SSR + proxy /api"]
    W -->|api.vesteai.site| ALB

    subgraph AWS["AWS · us-east-2 · Terraform"]
        ALB["ALB · HTTPS (ACM)"] --> API
        subgraph Task["ECS Fargate · uma task"]
            API["FastAPI"]
            P["Prometheus<br/>modo agente"]
        end
        API --> RDS[("RDS PostgreSQL 16<br/>sub-rede privada")]
        API --> S3[("S3 privado<br/>URL pré-assinada")]
        SM["Secrets Manager"] -.->|segredos| API
    end

    API --> EXT["Vertex AI · Brevo · Safe Browsing"]
    P -->|lê a porta 9100 da task| API
    P -->|remote write| G["Grafana Cloud<br/>painel e alertas"]
```

- **Frontend:** Next.js (App Router) com SSR nas páginas públicas. O token de sessão
  fica num cookie `httpOnly` e nunca chega ao JavaScript: o navegador fala com rotas
  do próprio Next, que repassam para a API ([ADR-0011b](docs/adr/0011b-transporte-do-jwt.md)).
- **Backend:** FastAPI em camadas, `routers` → `services` → `repositories`, com
  `clients` isolando tudo que é externo (S3, Vertex AI, Brevo, Safe Browsing).
- **Banco:** PostgreSQL com seis tabelas (`users`, `looks`, `pieces`, `clicks`,
  `saved_looks`, `password_resets`), UUID como chave e migrations no Alembic.
- **Infraestrutura como código:** tudo que existe na AWS está em [`infra/`](infra/),
  em Terraform, com o estado num bucket S3 com trava ([ADR-0026](docs/adr/0026-estado-do-terraform-em-bucket-s3.md)).

Diagramas C4 (contexto, containers e componentes) e o modelo de dados estão no
[RFC, seção 5](https://github.com/kalebefukuda/veste-ai/wiki/RFC-VesteAi#5-arquitetura-do-sistema).

<details>
<summary>C4 — nível 2, containers</summary>

![Diagrama C4 de containers](docs/assets/c4-model/level-2-containers.png)

</details>

## Stack

| Camada | Tecnologia |
|---|---|
| Frontend | Next.js 14 (App Router), React 18, TypeScript `strict`, Tailwind |
| Backend | Python 3.12, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic |
| Banco | PostgreSQL 16 |
| Autenticação | JWT (PyJWT) em cookie `httpOnly`, senha com `bcrypt` |
| Imagens | AWS S3 privado · geração com Vertex AI |
| Hospedagem | Vercel (frontend, autorizada em ata — [ADR-0002](docs/adr/0002-hospedagem.md)) · AWS ECS Fargate, ALB, RDS (API e banco) |
| Infraestrutura | Terraform |
| CI/CD | GitHub Actions |
| Qualidade | Ruff, ESLint, pytest, Vitest, SonarCloud |
| Observabilidade | Prometheus (modo agente) e Grafana Cloud |

## Estrutura do repositório

```
veste-ai/
├─ backend/          API FastAPI
│  ├─ app/           routers · services · repositories · clients · models · schemas · core
│  ├─ alembic/       migrations
│  └─ tests/         pytest, contra PostgreSQL de verdade
├─ frontend/         aplicação Next.js
│  ├─ app/           rotas: (public) vitrine e perfil · (app) área logada · (auth) · api/ proxy
│  ├─ components/
│  └─ __tests__/     Vitest + Testing Library
├─ infra/            Terraform da AWS, e o painel do Grafana
├─ docs/
│  ├─ wiki/          fonte da wiki, publicada pelo pipeline
│  ├─ adr/           registros de decisão
│  └─ assets/        diagramas e imagens
├─ scripts/          índice de ADRs e checagem de links da wiki
└─ .github/workflows ci.yml (checagens e deploy) · docs.yml (wiki)
```

## Como rodar localmente

Requisitos: Docker e Docker Compose.

```bash
docker compose up
docker compose exec api alembic upgrade head
```

| Serviço | Endereço |
|---|---|
| Aplicação | http://localhost:3000 |
| API | http://localhost:8000 · OpenAPI em http://localhost:8000/docs |
| Grafana local | http://localhost:3030 |

O `docker-compose.yml` já traz os valores de desenvolvimento, então não precisa de
`.env`. Envio de e-mail, upload de imagem e geração por IA ficam desligados sem as
credenciais correspondentes, e a aplicação avisa na tela. Para rodar sem Docker, com
Python e Node na máquina, siga [Como rodar localmente](https://github.com/kalebefukuda/veste-ai/wiki/Como-rodar-localmente).
Todas as variáveis estão em [`.env.example`](.env.example).

## Testes e qualidade

```bash
# backend — exige PostgreSQL no ar
cd backend && pytest --cov=app --cov-report=term-missing

# frontend
cd frontend && npm run test:coverage
```

- **Cerca de 300 testes no backend e 270 no frontend.** O backend roda contra um
  PostgreSQL 16 real no CI, não contra um dublê.
- **Cobertura:** a meta da disciplina é 75% no backend e 25% no frontend. O CI
  derruba o build se o backend cair abaixo de 90%; o valor medido em cada push está
  no [SonarCloud](https://sonarcloud.io/component_measures?id=kalebefukuda_veste-ai&metric=coverage).
- **TDD:** o teste entra antes da implementação, e o histórico mostra isso, com o
  commit `test(...)` antes do `feat(...)` ou `fix(...)` correspondente.
- **Análise estática:** Ruff, ESLint e SonarCloud a cada PR.

## CI/CD e ambientes

```mermaid
flowchart LR
    PR["Pull request"] --> C{"checagens<br/>lint · testes · cobertura<br/>terraform validate · SonarCloud"}
    C -->|merge na dev| STG["staging<br/>staging.vesteai.site"]
    C -->|merge na main| APR{"aprovação<br/>ambiente production"}
    APR --> DAPI["API: imagem no ECR → migrations<br/>→ nova revisão no ECS → /health"]
    DAPI --> DWEB["front: vercel deploy --prod"]
```

| Ambiente | Onde | Como o código chega lá |
|---|---|---|
| Desenvolvimento | máquina de quem desenvolve | — |
| CI | GitHub Actions, com PostgreSQL próprio do job | a cada PR e push |
| Staging | [staging.vesteai.site](https://staging.vesteai.site), só o front | merge na `dev` |
| Produção | [vesteai.site](https://vesteai.site) e [api.vesteai.site](https://api.vesteai.site/health) | merge na `main`, com aprovação |

Deploy só sai do pipeline: a integração Git da Vercel está desligada em
[`frontend/vercel.json`](frontend/vercel.json), e a API só troca de versão quando o
Actions publica a imagem e pede um novo deployment ao ECS. Nenhum passo usa SSH ou
FTP. `terraform apply` fica fora do pipeline e é sempre manual, porque cria recurso
que cobra. Detalhes em [Deploy e infraestrutura](https://github.com/kalebefukuda/veste-ai/wiki/Deploy-e-infraestrutura).

## Monitoramento

A API expõe métricas no formato do Prometheus numa porta interna que nenhuma regra de
rede abre. Um Prometheus em modo agente roda como segundo container da mesma task,
lê essa porta e envia tudo ao Grafana Cloud, onde ficam o painel (requisições, latência,
erros, cliques) e os alertas. O mesmo painel sobe no ambiente local pelo Compose
([ADR-0029](docs/adr/0029-monitoramento-com-prometheus-e-grafana-cloud.md)).

## Segurança e privacidade

- Senha com `bcrypt`; JWT em cookie `httpOnly`, `SameSite=Lax` e `Secure` em produção.
- Limite de requisições no login, no cadastro, na recuperação de senha, no contato, na
  geração por IA e na exclusão de conta.
- Cabeçalhos de segurança em toda resposta (CSP, `X-Frame-Options`, `nosniff`,
  `Referrer-Policy`) e HSTS em produção.
- Link de compra validado e conferido no Google Safe Browsing antes de ser aceito.
- O tipo da imagem enviada vem dos bytes do arquivo, não do que o navegador declara.
- Fotos num bucket privado com *Block Public Access*, servidas por URL pré-assinada.
- Banco em sub-rede privada, sem IP público. Segredos no AWS Secrets Manager, nunca
  no código, no repositório ou no estado do Terraform.
- LGPD: o clique é contado sem guardar quem clicou ([ADR-0022](docs/adr/0022-clique-conta-sem-guardar-quem-clicou.md)),
  e o titular exporta os próprios dados e exclui a conta pela tela de configurações.
  A política está em [vesteai.site/privacidade](https://vesteai.site/privacidade).

## Decisões de arquitetura

Toda decisão que fecha uma porta vira um ADR em [`docs/adr/`](docs/adr/). O índice
completo, gerado a partir da pasta, está na [wiki](https://github.com/kalebefukuda/veste-ai/wiki/ADRs).
As que mais explicam o desenho:

| ADR | Decisão |
|---|---|
| [0002](docs/adr/0002-hospedagem.md) | AWS gerenciada no lugar da Railway |
| [0011b](docs/adr/0011b-transporte-do-jwt.md) | JWT em cookie `httpOnly` atrás do proxy do Next |
| [0017](docs/adr/0017-subrede-publica.md) | task Fargate em sub-rede pública, sem NAT Gateway |
| [0019](docs/adr/0019-imagem-como-precondicao-de-publicacao.md) | imagem é pré-condição de publicação |
| [0022](docs/adr/0022-clique-conta-sem-guardar-quem-clicou.md) | o clique conta sem guardar quem clicou |
| [0025](docs/adr/0025-foto-do-look-em-bucket-privado.md) | foto em bucket privado, com endereço assinado |
| [0028](docs/adr/0028-geracao-pelo-vertex-ai.md) | geração de imagem pelo Vertex AI |
| [0029](docs/adr/0029-monitoramento-com-prometheus-e-grafana-cloud.md) | Prometheus ao lado da API, painel no Grafana Cloud |
| [0030](docs/adr/0030-deploy-pelo-pipeline.md) | o deploy sai do pipeline |
| [0031](docs/adr/0031-conta-nova-em-ohio-com-chave-de-deploy.md) | conta AWS em Ohio, pipeline com chave de deploy |

## Contribuindo

Fluxo de branches (`feature` → `dev` → `main`), padrão de commit e o que rodar antes
de abrir PR estão em [CONTRIBUTING.md](CONTRIBUTING.md).

## Licença

[MIT](LICENSE).
