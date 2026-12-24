#!/usr/bin/env bash
set -euo pipefail
trap 'docker compose down --volumes' EXIT
docker compose build pipeline
docker compose up -d
docker compose logs --no-color pipeline
docker image history projeto-nuvem:7644-v1
docker exec projeto-api-7644 whoami
test "$(docker exec projeto-api-7644 whoami)" = api
curl -sv --fail --retry 15 --retry-connrefused http://localhost:8080/health
code=$(curl -sv -o resposta-400.json -w '%{http_code}' -H 'Content-Type: application/json' -d '{}' http://localhost:8080/eventos/validar)
cat resposta-400.json
test "$code" = 400
curl -fsS http://localhost:8080/resumo | tee resumo.json
python -c 'import json; r=json.load(open("resumo.json")); assert (r["recebidos"], r["processados"], r["duplicados"], r["isolados"], r["risco_umidade_elevada"]) == (7, 5, 1, 1, "normal")'
