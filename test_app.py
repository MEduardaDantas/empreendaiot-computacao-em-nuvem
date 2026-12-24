from app import app
from modelo import estimar_risco


def test_health_200():
    resposta = app.test_client().get("/health")
    assert resposta.status_code == 200
    assert resposta.get_json() == {"status": "ok", "aluno_id": "aluno-0000"}


def test_entrada_invalida_400():
    resposta = app.test_client().post("/eventos/validar", json={})
    assert resposta.status_code == 400
    assert resposta.get_json()["erro"] == "device_id inválido"


def test_classificacao_didatica():
    assert estimar_risco(None) is None
    assert estimar_risco(52) == "normal"
    assert estimar_risco(75) == "elevado"
