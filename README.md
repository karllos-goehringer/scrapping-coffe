API simples em Python para fazer webscrapping para servir outras aplicações, fornecendo a cotação do café no momento da chamada.
Fontes atuais:
| Chave na resposta | Fonte | Conteúdo |
|---|---|---|
| `cooabriel` | https://cooabriel.coop.br/cotacao-do-dia | cotação do dia |
| `cccv` | https://www.cccv.org.br/cotacao/ | arábica e conilon do dia e média mensal |
| `noticias_agricolas_conilon` | https://www.noticiasagricolas.com.br/cotacoes/cafe/cafe-conillon-disponivel-vitoria-es | últimos fechamentos do CCCV e da Cooabriel |
| `noticias_agricolas_painel` | https://www.noticiasagricolas.com.br/cotacoes/cafe | Cepea/Esalq, Nova York, Londres, B3 e mercado físico |
| `cotacao_do_cafe_es` | https://cotacaodocafe.com/cotacao/cafe-conilon-espirito-santo/ | preço por município e histórico de 30 dias |
| `cotacao_do_cafe_sao_gabriel` | https://cotacaodocafe.com/cotacao/cafe-conilon-sao-gabriel-da-palha-es/ | tipos 7 e 8 e histórico de 30 dias |

Se uma fonte falhar, a chave dela vem `null` e o motivo aparece em `erros` (a Cooabriel usa o último valor salvo).

O Incaper (https://incaper.es.gov.br/mercado-agricola) não é coletado: a página não publica preço de café e direciona para o CCCV.

Documentação:
  rode a rota localhost/docs para acessar a documentação da API.

Estrutura:
```
main.py            cria a aplicação e registra as rotas
server/            configurações do servidor
  config.py        variáveis de ambiente e constantes
  database.py      conexão com o MongoDB
  rate_limit.py    limite de requisições
  scheduler.py     agendador de tarefas
app/               funcionalidades
  saude/           GET /index
  coleta/          GET|POST /coletar-cotacoes e coleta automática (30 min)
    fontes/        um arquivo por site coletado
  cotacoes/        GET /cotacoes
  historico/       GET /historico e DELETE /historico/limpar
```
Execução local:
```
pip install -r requirements.txt
uvicorn main:app --reload
```
A conexão com o banco é definida pela variável `MONGO_URI` (aceita arquivo `.env`).

Postman:
  importe [postman/cotacoes-cafe.postman_collection.json](postman/cotacoes-cafe.postman_collection.json) e ajuste a variável `base_url` (padrão `http://localhost:8000`).
