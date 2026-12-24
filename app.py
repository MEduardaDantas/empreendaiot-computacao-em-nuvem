import os
import re

from flask import Flask, jsonify, request


def create_app(aluno_id):
    if re.fullmatch(r"aluno-[0-9]{4}", aluno_id) is None:
        raise ValueError("Use um LAB_ALUNO_ID no formato aluno- seguido de quatro dígitos.")

    app = Flask(__name__)
    itens = {}

    @app.get("/health")
    def health():
        return jsonify(status="ok", aluno_id=aluno_id)

    @app.get("/itens")
    def listar_itens():
        return jsonify(list(itens.values()))

    @app.put("/itens/<item_id>")
    def upsert_item(item_id):
        dados = request.get_json(silent=True)
        nome = dados.get("nome") if isinstance(dados, dict) else None
        if not isinstance(nome, str) or not nome.strip():
            return jsonify(erro="campo 'nome' obrigatorio"), 400

        item = {"id": item_id, "nome": nome.strip()}
        itens[item_id] = item
        return jsonify(item), 200

    return app


app = create_app(os.environ.get("LAB_ALUNO_ID", "aluno-7644"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8080)
