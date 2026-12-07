"""Monta poster.html: texto do pôster e as figuras em SVG, com os ícones embutidos."""

import re
import sys
from pathlib import Path

AQUI = Path(__file__).parent
ICONES = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "icones"

VERMELHO = "#B3262C"
ROSA = "#FBEAEA"
ROSA_FORTE = "#F5D3D3"


def icone(nome: str, x: float, y: float, tam: float, cor: str) -> str:
    texto = (ICONES / f"{nome}.svg").read_text(encoding="utf-8")
    miolo = re.search(r"<svg[^>]*>(.*)</svg>", texto, re.S).group(1)
    miolo = re.sub(r"<title>.*?</title>", "", miolo, flags=re.S)
    if nome.startswith("si-"):
        estilo = f'fill="{cor}"'
    else:
        estilo = f'fill="none" stroke="{cor}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    return f'<svg x="{x}" y="{y}" width="{tam}" height="{tam}" viewBox="0 0 24 24" {estilo}>{miolo}</svg>'


def caixa(x, y, w, h, titulo, sub, ico, cor_ico, borda="#2B2B2B", fundo="#fff", cor_txt="#111"):
    tam = 32
    partes = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fundo}" stroke="{borda}" stroke-width="2.5"/>',
        icone(ico, x + 12, y + (h - tam) / 2, tam, cor_ico),
    ]
    tx = x + 12 + tam + 10
    if sub:
        partes.append(f'<text x="{tx}" y="{y + h / 2 - 4}" font-size="18.5" font-weight="700" fill="{cor_txt}">{titulo}</text>')
        partes.append(f'<text x="{tx}" y="{y + h / 2 + 18}" font-size="15" fill="{cor_txt}" opacity=".8">{sub}</text>')
    else:
        partes.append(f'<text x="{tx}" y="{y + h / 2 + 7}" font-size="18.5" font-weight="700" fill="{cor_txt}">{titulo}</text>')
    return "".join(partes)


def seta(d, cor="#333", tracejada=False):
    traco = ' stroke-dasharray="8 6"' if tracejada else ""
    return f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="2.6"{traco} marker-end="url(#ponta)"/>'


def figura_arquitetura() -> str:
    etapas = [
        ("Desenvolvimento", "#1F2A44", "lu-code-xml"),
        ("Integração contínua", "#2F3FB0", "si-githubactions"),
        ("Implantação", "#6B35B7", "lu-package"),
        ("Execução", "#D9692A", "lu-container"),
        ("Monitoramento", "#23897D", "lu-activity"),
    ]
    p = []
    largura, ponta = 210, 18
    for i, (nome, cor, ico) in enumerate(etapas):
        x = 6 + i * (largura - ponta)
        pts = f"{x},10 {x + largura - ponta},10 {x + largura},42 {x + largura - ponta},74 {x},74"
        if i:
            pts += f" {x + ponta},42"
        p.append(f'<polygon points="{pts}" fill="{cor}"/>')
        ix = x + (ponta + 8 if i else 12)
        p.append(icone(ico, ix, 31, 22, "#fff"))
        tx = ix + 29
        if " " in nome:
            a, b = nome.split(" ")
            p.append(f'<text x="{tx}" y="38" font-size="15" font-weight="700" fill="#fff">{a}</text>')
            p.append(f'<text x="{tx}" y="57" font-size="15" font-weight="700" fill="#fff">{b}</text>')
        else:
            p.append(f'<text x="{tx}" y="47.5" font-size="15" font-weight="700" fill="#fff">{nome}</text>')

    p.append(caixa(10, 100, 160, 70, "GitHub", "Código-fonte", "si-github", "#181717"))
    p.append(caixa(200, 100, 265, 70, "GitHub Actions", "Testes, Sonar e aprovação", "si-githubactions", "#2088FF"))
    p.append(caixa(495, 100, 175, 70, "Docker", "Imagem da API", "si-docker", "#2496ED"))
    p.append(caixa(700, 100, 280, 70, "Amazon ECR", "Registro da imagem", "lu-package", "#D9692A"))
    p.append(seta("M170,135 L196,135"))
    p.append(seta("M465,135 L491,135"))
    p.append(seta("M670,135 L696,135"))

    p.append(f'<rect x="312" y="232" width="676" height="246" rx="18" fill="{ROSA}" stroke="{VERMELHO}" stroke-width="3"/>')
    p.append(f'<rect x="330" y="218" width="300" height="32" rx="16" fill="{VERMELHO}"/>')
    p.append(icone("lu-cloud", 342, 222, 24, "#fff"))
    p.append('<text x="374" y="240.5" font-size="16.5" font-weight="700" fill="#fff">AWS · us-east-2 · Terraform</text>')

    p.append(caixa(8, 296, 140, 76, "Usuários", "", "lu-users", "#333"))
    p.append(caixa(166, 296, 128, 76, "Vercel", "Next.js", "si-vercel", "#000"))
    p.append(seta("M148,334 L162,334"))
    p.append(seta("M330,170 L330,206 L230,206 L230,292", tracejada=True))
    p.append('<text x="340" y="196" font-size="14.5" fill="#555">deploy do front</text>')

    p.append(caixa(330, 296, 152, 76, "ALB", "HTTPS (ACM)", "lu-network", "#7A3FB8"))
    p.append(seta("M294,334 L326,334"))

    p.append(f'<rect x="508" y="278" width="196" height="112" rx="14" fill="{VERMELHO}"/>')
    p.append(icone("lu-container", 522, 292, 32, "#fff"))
    p.append('<text x="562" y="315" font-size="19" font-weight="700" fill="#fff">ECS Fargate</text>')
    p.append(icone("si-fastapi", 524, 336, 21, "#fff"))
    p.append('<text x="552" y="352" font-size="15.5" fill="#fff">FastAPI (API)</text>')
    p.append(icone("si-prometheus", 524, 362, 21, "#fff"))
    p.append('<text x="552" y="378" font-size="15.5" fill="#fff">Prometheus</text>')
    p.append(seta("M482,334 L504,334"))

    p.append(caixa(745, 258, 225, 70, "Amazon RDS", "PostgreSQL 16", "si-postgresql", "#4169E1"))
    p.append(caixa(745, 344, 225, 70, "Amazon S3", "Fotos dos looks", "lu-hard-drive", "#3E8E41"))
    p.append(caixa(330, 400, 152, 62, "Secrets", "Manager", "lu-key-round", "#B8860B"))
    p.append(seta("M704,310 L741,293"))
    p.append(seta("M704,360 L741,379"))
    p.append(seta("M482,431 L560,431 L560,394"))
    p.append(seta("M840,170 L840,212 L650,212 L650,274"))
    p.append('<text x="676" y="207" font-size="14.5" fill="#555">imagem</text>')

    p.append('<path d="M606,390 L606,505" fill="none" stroke="#333" stroke-width="2.6"/>')
    centros = (112, 357, 602, 862)
    p.append(f'<path d="M{centros[0]},505 L{centros[-1]},505" fill="none" stroke="#333" stroke-width="2.6"/>')
    for x in centros[:-1]:
        p.append(seta(f"M{x},505 L{x},528"))
    p.append(seta(f"M{centros[-1]},505 L{centros[-1]},528", cor="#23897D"))
    p.append(caixa(10, 532, 205, 64, "Vertex AI", "Imagem por IA", "si-googlecloud", "#4285F4"))
    p.append(caixa(255, 532, 205, 64, "Brevo", "E-mail", "lu-mail", "#0B996E"))
    p.append(caixa(500, 532, 205, 64, "Safe Browsing", "Links seguros", "lu-shield-check", "#4285F4"))
    p.append(caixa(745, 532, 235, 64, "Grafana Cloud", "Painel e alertas", "si-grafana", "#F46800", borda="#23897D"))

    defs = '<defs><marker id="ponta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>'
    return f'<svg viewBox="0 0 1000 606" xmlns="http://www.w3.org/2000/svg" font-family="Arial, Helvetica, sans-serif">{defs}{"".join(p)}</svg>'


def ator(x, y, rotulo):
    return (
        f'<g stroke="#111" stroke-width="3.2" fill="none" stroke-linecap="round">'
        f'<circle cx="{x}" cy="{y}" r="16"/><path d="M{x},{y + 16} L{x},{y + 66} M{x - 30},{y + 34} L{x + 30},{y + 34} '
        f'M{x},{y + 66} L{x - 24},{y + 104} M{x},{y + 66} L{x + 24},{y + 104}"/></g>'
        f'<text x="{x}" y="{y + 134}" text-anchor="middle" font-size="22" font-weight="700" fill="#111">{rotulo}</text>'
    )


def figura_casos_de_uso() -> str:
    esquerda = [
        ("Explorar o feed", "de looks"),
        ("Buscar e filtrar", "por ocasião"),
        ("Ver o look", "e as peças"),
        ("Clicar no link", "de compra"),
        ("Ver perfil", "público"),
    ]
    direita = [
        ("Criar conta", "e perfil"),
        ("Criar look e", "adicionar peças"),
        ("Gerar imagem", "com IA"),
        ("Publicar", "look"),
        ("Salvar look", "favorito"),
        ("Ver métricas", "de cliques"),
    ]
    p = [f'<rect x="200" y="12" width="600" height="520" rx="22" fill="{ROSA}" stroke="{VERMELHO}" stroke-width="4"/>']
    p.append(f'<text x="500" y="46" text-anchor="middle" font-size="20" font-weight="700" fill="{VERMELHO}">VesteAí</text>')
    ax, ay, bx = 82, 196, 918
    for i, (a, b) in enumerate(esquerda):
        cy = 106 + i * 90
        p.append(f'<line x1="{ax + 30}" y1="{ay + 34}" x2="{220}" y2="{cy}" stroke="#111" stroke-width="2"/>')
        p.append(f'<ellipse cx="350" cy="{cy}" rx="130" ry="34" fill="{ROSA_FORTE}" stroke="{VERMELHO}" stroke-width="3"/>')
        p.append(f'<text x="350" y="{cy - 4}" text-anchor="middle" font-size="19" font-weight="700" fill="#111">{a}</text>')
        p.append(f'<text x="350" y="{cy + 19}" text-anchor="middle" font-size="19" font-weight="700" fill="#111">{b}</text>')
    for i, (a, b) in enumerate(direita):
        cy = 94 + i * 77
        p.append(f'<line x1="{bx - 30}" y1="{ay + 34}" x2="{780}" y2="{cy}" stroke="#111" stroke-width="2"/>')
        p.append(f'<ellipse cx="650" cy="{cy}" rx="130" ry="32" fill="{ROSA_FORTE}" stroke="{VERMELHO}" stroke-width="3"/>')
        p.append(f'<text x="650" y="{cy - 4}" text-anchor="middle" font-size="19" font-weight="700" fill="#111">{a}</text>')
        p.append(f'<text x="650" y="{cy + 19}" text-anchor="middle" font-size="19" font-weight="700" fill="#111">{b}</text>')
    p.append(ator(ax, ay, "Visitante"))
    p.append(ator(bx, ay, "Creator"))
    # Generalização da UML: o creator herda todos os casos de uso do visitante.
    p.append(f'<path d="M{bx},{ay + 150} L{bx},584 L{ax},584 L{ax},{ay + 152}" fill="none" stroke="#111" stroke-width="2.6" marker-end="url(#heranca)"/>')
    p.append(f'<text x="500" y="616" text-anchor="middle" font-size="19" fill="#111">O creator também faz tudo o que o visitante faz (generalização)</text>')
    defs = '<defs><marker id="heranca" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="13" markerHeight="13" orient="auto"><path d="M1,1 L11,6 L1,11 z" fill="#fff" stroke="#111" stroke-width="1.4"/></marker></defs>'
    return f'<svg viewBox="0 0 1000 628" xmlns="http://www.w3.org/2000/svg" font-family="Arial, Helvetica, sans-serif">{defs}{"".join(p)}</svg>'


modelo = (AQUI / "modelo.html").read_text(encoding="utf-8")
html = modelo.replace("{{FIGURA_1}}", figura_casos_de_uso()).replace("{{FIGURA_2}}", figura_arquitetura())
(AQUI / "poster.html").write_text(html, encoding="utf-8")
print("poster.html gerado")
