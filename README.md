# Lab 1 · API REST no Cloud Shell

API Flask de demonstração para o módulo 4.2 do EmpreendAIoT. O identificador
acadêmico aparece em `GET /health`.

| Requisição | Resultado |
|---|---|
| `GET /health` | HTTP 200 com o status e o identificador |
| `GET /itens` | HTTP 200 com os itens da sessão |
| `PUT /itens/<item_id>` | HTTP 200 com o item criado ou atualizado |
| `PUT /itens/<item_id>` sem `nome` válido | HTTP 400 com mensagem de validação |

A API dispensa sessões de cliente. Os itens de demonstração ficam na memória
do processo e reiniciam junto com ele.

## Reproduzir o teste

No Google Cloud Shell, execute a partir da pasta do repositório:

```bash
bash verificar-lab1.sh
```

O roteiro cria um ambiente virtual, inicia o Flask em `127.0.0.1:8080`, executa
dois comandos `curl -v` e encerra o processo que iniciou. O arquivo
`evidencias/lab1-curl.txt` contém as saídas dos dois testes.
