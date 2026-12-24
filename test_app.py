from app import app


def test_health_confirma_status_e_identificador():
    resposta = app.test_client().get("/health")

    assert resposta.status_code == 200
    assert resposta.get_json()["status"] == "ok"
    assert resposta.get_json()["aluno_id"] == "aluno-0000"


def test_put_sem_nome_retorna_400():
    resposta = app.test_client().put("/itens/sensor-a", json={})

    assert resposta.status_code == 400
    assert resposta.get_json() == {"erro": "campo 'nome' obrigatorio"}
