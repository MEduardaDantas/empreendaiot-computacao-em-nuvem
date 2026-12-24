import json
import math
import os
import sqlite3
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from modelo import estimar_risco


DEVICE_ID = "sensor-7644"
DB_PATH = Path(os.environ.get("IOT_DB", "iot.sqlite"))
SCHEMA = """
CREATE TABLE IF NOT EXISTS fila (
    id INTEGER PRIMARY KEY,
    payload TEXT NOT NULL,
    resultado TEXT
);
CREATE TABLE IF NOT EXISTS eventos (
    event_id TEXT PRIMARY KEY,
    device_id TEXT NOT NULL,
    temperatura_c REAL NOT NULL,
    umidade_pct REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS quarentena (
    mensagem_id INTEGER PRIMARY KEY REFERENCES fila(id),
    motivo TEXT NOT NULL
);
"""


def registrar(etapa, **campos):
    print(json.dumps({"timestamp": datetime.now(timezone.utc).isoformat(),
                      "etapa": etapa, **campos}, ensure_ascii=False), flush=True)


def simular(db):
    leituras = [(21.5, 45), (22, 49), (23, 51), (24.5, 55), (25, 60)]
    eventos = [
        {"event_id": str(uuid.uuid4()), "device_id": DEVICE_ID,
         "timestamp": datetime.now(timezone.utc).isoformat(),
         "temperatura_c": temperatura, "umidade_pct": umidade}
        for temperatura, umidade in leituras
    ]
    invalido = {**eventos[-1], "event_id": str(uuid.uuid4()), "umidade_pct": 145}
    for evento in [*eventos, eventos[0], invalido]:
        with db:
            mensagem_id = db.execute(
                "INSERT INTO fila (payload) VALUES (?)", (json.dumps(evento),)
            ).lastrowid
        registrar("ingestao", mensagem_id=mensagem_id, **evento)


def validar(evento):
    if not isinstance(evento, dict) or evento.get("device_id") != DEVICE_ID:
        raise ValueError("device_id inválido")
    event_id = evento.get("event_id")
    if not isinstance(event_id, str) or not event_id.strip():
        raise ValueError("event_id inválido")
    timestamp = evento.get("timestamp")
    if not isinstance(timestamp, str) or datetime.fromisoformat(timestamp).utcoffset() is None:
        raise ValueError("timestamp sem fuso horário ou inválido")
    for campo, minimo, maximo in [("temperatura_c", -50, 100), ("umidade_pct", 0, 100)]:
        valor = evento.get(campo)
        if type(valor) not in (int, float) or not minimo <= valor <= maximo or not math.isfinite(valor):
            raise ValueError(f"{campo} fora do intervalo [{minimo}, {maximo}]")


def processar(db):
    while True:
        with db:
            db.execute("BEGIN IMMEDIATE")
            mensagem = db.execute(
                "SELECT id, payload FROM fila WHERE resultado IS NULL ORDER BY id LIMIT 1"
            ).fetchone()
            if mensagem is None:
                return
            mensagem_id, payload = mensagem
            evento = json.loads(payload)
            antes = db.execute("SELECT COUNT(*) FROM eventos").fetchone()[0]
            motivo = None
            try:
                validar(evento)
            except ValueError as erro:
                motivo = str(erro)
                db.execute("INSERT INTO quarentena VALUES (?, ?)", (mensagem_id, motivo))
                resultado = "isolado"
                depois = antes
            else:
                inseridos = db.execute(
                    """INSERT INTO eventos VALUES (?, ?, ?, ?)
                    ON CONFLICT(event_id) DO NOTHING""",
                    (evento["event_id"], evento["device_id"],
                     evento["temperatura_c"], evento["umidade_pct"]),
                ).rowcount
                resultado = "processado" if inseridos else "duplicado"
                depois = antes + inseridos
            db.execute("UPDATE fila SET resultado = ? WHERE id = ?", (resultado, mensagem_id))
        registrar("processamento", mensagem_id=mensagem_id,
                  event_id=evento.get("event_id"), device_id=evento.get("device_id"),
                  resultado=resultado, contagem_antes=antes, contagem_depois=depois,
                  motivo=motivo, ack=True)


def resumo(db):
    total, media_temp, media_umidade = db.execute(
        "SELECT COUNT(*), ROUND(AVG(temperatura_c), 2), ROUND(AVG(umidade_pct), 2) FROM eventos"
    ).fetchone()
    recebidos, duplicados = db.execute(
        "SELECT COUNT(*), COUNT(CASE WHEN resultado = 'duplicado' THEN 1 END) FROM fila"
    ).fetchone()
    isolados = db.execute("SELECT COUNT(*) FROM quarentena").fetchone()[0]
    return {"device_id": DEVICE_ID, "recebidos": recebidos, "processados": total,
            "duplicados": duplicados, "isolados": isolados,
            "media_temperatura_c": media_temp, "media_umidade_pct": media_umidade,
            "risco_umidade_elevada": estimar_risco(media_umidade)}


if __name__ == "__main__":
    with sqlite3.connect(DB_PATH) as db:
        db.executescript(SCHEMA)
        comando = sys.argv[1]
        if comando == "simular":
            simular(db)
        elif comando == "processar":
            processar(db)
        elif comando == "resumo":
            print(json.dumps(resumo(db), ensure_ascii=False, separators=(",", ":")))
        else:
            raise SystemExit(f"Comando desconhecido: {comando}")
