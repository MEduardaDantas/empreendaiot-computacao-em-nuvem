import sqlite3
from contextlib import closing

from flask import Flask, jsonify, request

from pipeline import DB_PATH, resumo, validar

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify(status="ok", aluno_id="aluno-7644")


@app.post("/eventos/validar")
def validar_evento():
    try:
        validar(request.get_json(silent=True))
    except ValueError as erro:
        return jsonify(erro=str(erro), aluno_id="aluno-7644"), 400
    return jsonify(status="valido")


@app.get("/resumo")
def ler_resumo():
    with closing(sqlite3.connect(DB_PATH.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        return jsonify(resumo(db))
