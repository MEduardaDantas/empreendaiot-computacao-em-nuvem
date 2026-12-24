#!/usr/bin/env bash
set -euo pipefail
trap 'docker compose down --volumes' EXIT
docker compose build pipeline
docker compose up -d
base=http://127.0.0.1:8080
if ! curl -fsS --retry 15 --retry-all-errors --retry-delay 1 --max-time 3 "$base/health" >/dev/null; then
    docker compose logs --no-color api
    exit 1
fi
docker compose logs --no-color pipeline
printf '\n$ docker image history projeto-nuvem:7644-v1\n'
docker image history projeto-nuvem:7644-v1
printf '\n$ docker exec projeto-api-7644 whoami\n'
docker exec projeto-api-7644 whoami
test "$(docker exec projeto-api-7644 whoami)" = api
curl -sv --fail "$base/health"
code=$(curl -sv -o resposta-400.json -w '%{http_code}' -H 'Content-Type: application/json' -d '{}' "$base/eventos/validar")
cat resposta-400.json
test "$code" = 400
curl -fsS "$base/resumo" | tee resumo.json
python -c 'import json; r=json.load(open("resumo.json")); assert (r["recebidos"], r["processados"], r["duplicados"], r["isolados"], r["risco_umidade_elevada"]) == (7, 5, 1, 1, "normal")'
