import pytest
from fastapi.testclient import TestClient

from tests.test_looks import DONO, LOOK, OUTRA, PECA, token


@pytest.fixture
def dono(client: TestClient) -> TestClient:
    client.headers["Authorization"] = f"Bearer {token(client, DONO)}"
    return client


@pytest.fixture
def look(dono: TestClient) -> str:
    return dono.post("/looks", json=LOOK).json()["id"]


IMAGEM = "https://cdn.exemplo.com/look.jpg"


# Publicar tem três pré-condições — peça, imagem e ocasião. Reuni-las aqui evita o que
# aconteceu quando a terceira entrou: teste que continuava verde porque a publicação
# falhava em silêncio e ele seguia medindo um rascunho.
def publicar(c: TestClient, look: str) -> None:
    c.post(f"/looks/{look}/pieces", json=PECA)
    c.patch(f"/looks/{look}", json={"image_url": IMAGEM, "category": "work"})
    assert c.post(f"/looks/{look}/publish").json()["status"] == "published"


# RN05: peça exige nome e link de compra.
def test_rn05_peca_exige_nome_e_link(dono: TestClient, look: str) -> None:
    assert dono.post(f"/looks/{look}/pieces", json={"name": "Só o nome"}).status_code == 422
    assert dono.post(
        f"/looks/{look}/pieces", json={"purchase_url": "https://loja.exemplo.com/x"}
    ).status_code == 422


def test_rn05_peca_completa_entra(dono: TestClient, look: str) -> None:
    resposta = dono.post(f"/looks/{look}/pieces", json=PECA)

    assert resposta.status_code == 201
    assert resposta.json()["purchase_url"] == PECA["purchase_url"]


def test_rn06_aceita_link_de_loja_desconhecida_sem_julgar_a_oferta(
    dono: TestClient, look: str
) -> None:
    link = "https://brechodobairro.com.br/produto/vestido-que-talvez-ja-tenha-acabado"

    resposta = dono.post(f"/looks/{look}/pieces", json={**PECA, "purchase_url": link})

    assert resposta.status_code == 201
    assert resposta.json()["purchase_url"] == link


# RN06 diz que a validade comercial é do creator, mas endereço que não é http(s) não
# leva a loja nenhuma: é erro de formulário, não julgamento sobre a oferta.
@pytest.mark.parametrize(
    "url",
    [
        "javascript:alert(1)",
        "data:text/html,<script>alert(1)</script>",
        "file:///etc/passwd",
        "loja.exemplo.com/sem-esquema",
        "ftp://loja.exemplo.com/x",
    ],
)
def test_link_de_compra_recusa_esquema_perigoso(dono: TestClient, look: str, url: str) -> None:
    assert dono.post(f"/looks/{look}/pieces", json={**PECA, "purchase_url": url}).status_code == 422


def test_rn07_nao_adiciona_peca_em_look_alheio(client: TestClient) -> None:
    do_dono = {"Authorization": f"Bearer {token(client, DONO)}"}
    look = client.post("/looks", json=LOOK, headers=do_dono).json()["id"]

    invasor = {"Authorization": f"Bearer {token(client, OUTRA)}"}

    assert client.post(f"/looks/{look}/pieces", json=PECA, headers=invasor).status_code == 403


def test_remover_peca(dono: TestClient, look: str) -> None:
    peca = dono.post(f"/looks/{look}/pieces", json=PECA).json()["id"]

    assert dono.delete(f"/looks/{look}/pieces/{peca}").status_code == 204
    assert dono.get(f"/looks/{look}").json()["pieces"] == []


def _nova_peca(c: TestClient, look: str, **extra: object) -> str:
    return c.post(f"/looks/{look}/pieces", json={**PECA, **extra}).json()["id"]


def test_o_dono_edita_a_peca(dono: TestClient, look: str) -> None:
    peca = _nova_peca(dono, look)

    resposta = dono.patch(
        f"/looks/{look}/pieces/{peca}",
        json={"name": "Camisa de linho", "store": "C&A", "price": "139.99"},
    )

    assert resposta.status_code == 200
    salva = dono.get(f"/looks/{look}").json()["pieces"][0]
    assert (salva["name"], salva["store"], salva["price"]) == ("Camisa de linho", "C&A", "139.99")
    assert salva["purchase_url"] == PECA["purchase_url"]


def test_editar_a_peca_pode_limpar_loja_e_preco(dono: TestClient, look: str) -> None:
    peca = _nova_peca(dono, look, price="10")

    dono.patch(f"/looks/{look}/pieces/{peca}", json={"store": None, "price": None})

    salva = dono.get(f"/looks/{look}").json()["pieces"][0]
    assert (salva["store"], salva["price"]) == (None, None)


# RN05 vale também na edição: a peça não pode perder o nome nem o link de compra.
@pytest.mark.parametrize(
    "mudanca",
    [
        {"name": None},
        {"name": "x"},
        {"purchase_url": None},
        {"purchase_url": "javascript:alert(1)"},
        {"campo_que_nao_existe": "x"},
    ],
)
def test_rn05_edicao_nao_tira_nome_nem_link(dono: TestClient, look: str, mudanca: dict) -> None:
    peca = _nova_peca(dono, look)

    assert dono.patch(f"/looks/{look}/pieces/{peca}", json=mudanca).status_code == 422
    assert dono.get(f"/looks/{look}").json()["pieces"][0]["name"] == PECA["name"]


def test_rn07_nao_edita_peca_de_look_alheio(client: TestClient) -> None:
    do_dono = {"Authorization": f"Bearer {token(client, DONO)}"}
    look = client.post("/looks", json=LOOK, headers=do_dono).json()["id"]
    peca = client.post(f"/looks/{look}/pieces", json=PECA, headers=do_dono).json()["id"]

    invasor = {"Authorization": f"Bearer {token(client, OUTRA)}"}
    resposta = client.patch(
        f"/looks/{look}/pieces/{peca}", json={"name": "Trocado"}, headers=invasor
    )

    assert resposta.status_code == 403


def test_rn01_visitante_nao_edita_peca(client: TestClient) -> None:
    do_dono = {"Authorization": f"Bearer {token(client, DONO)}"}
    look = client.post("/looks", json=LOOK, headers=do_dono).json()["id"]
    peca = client.post(f"/looks/{look}/pieces", json=PECA, headers=do_dono).json()["id"]

    assert client.patch(f"/looks/{look}/pieces/{peca}", json={"name": "Trocado"}).status_code == 401


def test_peca_de_outro_look_nao_e_encontrada(dono: TestClient, look: str) -> None:
    outro = dono.post("/looks", json=LOOK).json()["id"]
    peca = _nova_peca(dono, outro)

    assert dono.patch(f"/looks/{look}/pieces/{peca}", json={"name": "Trocado"}).status_code == 404


def test_link_perigoso_na_edicao_e_recusado(
    dono: TestClient, look: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    peca = _nova_peca(dono, look)
    monkeypatch.setattr("app.services.look_service.e_perigoso", lambda _url: True)

    resposta = dono.patch(
        f"/looks/{look}/pieces/{peca}", json={"purchase_url": "https://phishing.exemplo/x"}
    )

    assert resposta.json()["code"] == "UNSAFE_LINK"
    assert dono.get(f"/looks/{look}").json()["pieces"][0]["purchase_url"] == PECA["purchase_url"]


# RN04: look só publica com ao menos uma peça com link de compra.
def test_rn04_nao_publica_look_sem_peca(dono: TestClient, look: str) -> None:
    dono.patch(f"/looks/{look}", json={"image_url": "https://cdn.exemplo.com/look.jpg"})
    resposta = dono.post(f"/looks/{look}/publish")

    assert resposta.status_code == 422
    assert resposta.json()["code"] == "LOOK_WITHOUT_PIECE"


# A imagem virou pré-condição de publicação em vez de coluna obrigatória: rascunho
# sem imagem pode existir, look publicado sem imagem não.
def test_nao_publica_look_sem_imagem(dono: TestClient, look: str) -> None:
    dono.post(f"/looks/{look}/pieces", json=PECA)
    resposta = dono.post(f"/looks/{look}/publish")

    assert resposta.status_code == 422
    assert resposta.json()["code"] == "LOOK_WITHOUT_IMAGE"


# Remover a última peça de um look publicado o deixaria no ar violando a RN04.
def test_rn04_nao_remove_a_ultima_peca_de_look_publicado(dono: TestClient, look: str) -> None:
    publicar(dono, look)
    peca = dono.get(f"/looks/{look}").json()["pieces"][0]["id"]

    resposta = dono.delete(f"/looks/{look}/pieces/{peca}")

    assert resposta.status_code == 422
    assert resposta.json()["code"] == "LOOK_WITHOUT_PIECE"


# Simetria com a remoção da última peça: a pré-condição de imagem vale depois da
# publicação também, senão a edição desfaz o que a publicação exigiu.
def test_nao_apaga_a_imagem_de_look_publicado(dono: TestClient, look: str) -> None:
    publicar(dono, look)

    resposta = dono.patch(f"/looks/{look}", json={"image_url": None})

    assert resposta.status_code == 422
    assert resposta.json()["code"] == "LOOK_WITHOUT_IMAGE"
    assert dono.get(f"/looks/{look}").json()["image_url"] is not None


def test_publicado_troca_a_imagem_por_outra(dono: TestClient, look: str) -> None:
    publicar(dono, look)

    resposta = dono.patch(f"/looks/{look}", json={"image_url": "https://cdn.exemplo.com/2.jpg"})

    assert resposta.status_code == 200
    assert resposta.json()["image_url"] == "https://cdn.exemplo.com/2.jpg"


def test_nao_apaga_a_categoria_de_look_publicado(dono: TestClient, look: str) -> None:
    publicar(dono, look)

    resposta = dono.patch(f"/looks/{look}", json={"category": None})

    assert resposta.status_code == 422
    assert resposta.json()["code"] == "LOOK_WITHOUT_CATEGORY"
    assert dono.get(f"/looks/{look}").json()["category"] == "work"


def test_publicado_troca_a_categoria_por_outra(dono: TestClient, look: str) -> None:
    publicar(dono, look)

    resposta = dono.patch(f"/looks/{look}", json={"category": "beach"})

    assert resposta.status_code == 200
    assert resposta.json()["category"] == "beach"


def test_rascunho_volta_a_ficar_sem_categoria(dono: TestClient, look: str) -> None:
    dono.patch(f"/looks/{look}", json={"category": "work"})

    assert dono.patch(f"/looks/{look}", json={"category": None}).status_code == 200


def test_rascunho_volta_a_ficar_sem_imagem(dono: TestClient, look: str) -> None:
    dono.patch(f"/looks/{look}", json={"image_url": "https://cdn.exemplo.com/look.jpg"})

    resposta = dono.patch(f"/looks/{look}", json={"image_url": None})

    assert resposta.status_code == 200
    assert resposta.json()["image_url"] is None


# A ocasião é pré-condição de publicação, junto da peça e da imagem: sem ela o look
# entra no feed sem poder ser filtrado, e o filtro nasce com buraco.
def test_nao_publica_look_sem_categoria(dono: TestClient, look: str) -> None:
    dono.post(f"/looks/{look}/pieces", json=PECA)
    dono.patch(f"/looks/{look}", json={"image_url": IMAGEM})

    resposta = dono.post(f"/looks/{look}/publish")

    assert resposta.status_code == 422
    assert resposta.json()["code"] == "LOOK_WITHOUT_CATEGORY"


def test_publica_com_peca_imagem_e_categoria(dono: TestClient, look: str) -> None:
    dono.post(f"/looks/{look}/pieces", json=PECA)
    dono.patch(f"/looks/{look}", json={"image_url": IMAGEM, "category": "work"})

    resposta = dono.post(f"/looks/{look}/publish")

    assert resposta.status_code == 200
    assert resposta.json()["status"] == "published"
    assert resposta.json()["category"] == "work"


def test_categoria_fora_da_lista_e_recusada(dono: TestClient, look: str) -> None:
    assert dono.patch(f"/looks/{look}", json={"category": "inventada"}).status_code == 422


# Rascunho pode nascer e viver sem ocasião: quem exige é publicar.
def test_rascunho_existe_sem_categoria(dono: TestClient, look: str) -> None:
    assert dono.get(f"/looks/{look}").json()["category"] is None


def test_rn07_so_o_dono_publica(client: TestClient) -> None:
    do_dono = {"Authorization": f"Bearer {token(client, DONO)}"}
    look = client.post("/looks", json=LOOK, headers=do_dono).json()["id"]
    client.post(f"/looks/{look}/pieces", json=PECA, headers=do_dono)

    invasor = {"Authorization": f"Bearer {token(client, OUTRA)}"}

    assert client.post(f"/looks/{look}/publish", headers=invasor).status_code == 403
