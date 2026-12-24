# Projeto Final de Computação em Nuvem · 7644

Esta demonstração usa dados simulados. O simulador envia cinco leituras do
sensor-7644, uma repetição e uma leitura inválida. O consumidor grava a
telemetria em SQLite e isola a leitura inválida na tabela de quarentena,
que funciona como DLQ. A API consulta o banco em modo somente leitura.

## Executar a integração

Em um ambiente com Docker e Compose, execute `docker compose up --build -d`.
A API fica em `http://localhost:8080`. Os endpoints são `GET /health`,
`POST /eventos/validar` e `GET /resumo`.
Use `docker compose logs pipeline` para acompanhar o processamento.

Em um ambiente descartável, `bash verificar.sh` reproduz os testes e remove
o contêiner e o volume da demonstração ao terminar. O mesmo roteiro roda no
GitHub Actions após os testes da API e do classificador.

O classificador de centróides compara a umidade média da janela com dois
grupos históricos simulados. A classificação demonstra a integração com IA.
Ela não foi validada com medições de produção.

## Exportar para publicação

Com a API do Compose em execução, `curl -fsS localhost:8080/resumo` exporta
o resultado da execução. Substitua o objeto `resumo` em
`publicacao/Codigo.gs` pelo JSON exportado e implante uma versão do aplicativo
web do Google Apps Script. O link público serve apenas esse resumo da
demonstração. A API Flask completa permanece disponível pelo Compose.
