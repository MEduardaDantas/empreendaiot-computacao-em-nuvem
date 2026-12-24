#!/usr/bin/env bash
set -euo pipefail
export LAB_ALUNO_ID="${LAB_ALUNO_ID:-aluno-7644}"

if [[ ! ${LAB_ALUNO_ID:-} =~ ^aluno-[0-9]{4}$ ]]; then
    printf 'Use LAB_ALUNO_ID no formato aluno-NNNN.\n' >&2
    exit 2
fi

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
mkdir -p evidencias
python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -r requirements.txt

api_url='http://127.0.0.1:8080'
if curl --silent --output /dev/null "$api_url/health"; then
    printf 'A porta 8080 já está em uso. Encerre o processo anterior antes de rodar o lab.\n' >&2
    exit 1
fi

.venv/bin/python -u app.py >evidencias/servidor.log 2>&1 &
api_pid=$!
trap 'kill "$api_pid" 2>/dev/null || true; wait "$api_pid" 2>/dev/null || true' EXIT
for tentativa in {1..30}; do
    if curl --silent --fail --output /dev/null "$api_url/health"; then
        break
    fi
    if ! kill -0 "$api_pid" 2>/dev/null; then
        cat evidencias/servidor.log >&2
        exit 1
    fi
    sleep 0.2
done

exec > >(tee evidencias/lab1-curl.txt) 2>&1
printf 'Lab 1 | %s | %s\n' "$LAB_ALUNO_ID" "$(date -u +%FT%TZ)"
if [[ -n ${CLOUD_SHELL:-} || -n ${DEVSHELL_PROJECT_ID:-} ]]; then
    printf 'Ambiente identificado pelo terminal: Google Cloud Shell\n'
fi
printf '\n$ curl -v %s/health\n' "$api_url"
curl -v --max-time 10 --output evidencias/health.json --write-out '%{http_code}' \
    --stderr evidencias/health.trace "$api_url/health" > evidencias/health.status
cat evidencias/health.trace evidencias/health.json

printf '\n$ curl -v -X PUT %s/itens/sensor-a -H "Content-Type: application/json" -d "{}"\n' "$api_url"
curl -v --max-time 10 --output evidencias/put-invalido.json --write-out '%{http_code}' \
    --stderr evidencias/put-invalido.trace -X PUT "$api_url/itens/sensor-a" \
    -H 'Content-Type: application/json' -d '{}' > evidencias/put-invalido.status
cat evidencias/put-invalido.trace evidencias/put-invalido.json

test "$(<evidencias/health.status)" = '200'
test "$(<evidencias/put-invalido.status)" = '400'
.venv/bin/python -c 'import json, os; from pathlib import Path; assert json.loads(Path("evidencias/health.json").read_text()) == {"status": "ok", "aluno_id": os.environ["LAB_ALUNO_ID"]}'
printf '\nValidação concluída: HTTP 200, identificador correto e HTTP 400.\n'
