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

Se uma fonte falhar, a API mantém o último valor salvo dela e informa o motivo em `erros`; as demais são atualizadas normalmente. A chave só vem `null` se a fonte nunca foi coletada com sucesso.

O Incaper (https://incaper.es.gov.br/mercado-agricola) não é coletado: a página não publica preço de café e direciona para o CCCV.

Coleta automática: por padrão, a cada 2 horas a partir de 00:00 (horário de Brasília). Se nenhuma fonte trouxer dados diferentes da última coleta salva, a coleta é descartada; a comparação ignora `atualizado_em` e fontes que falharam. A mesma regra vale para `/coletar-cotacoes`, que informa em `salva` se houve gravação.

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
  coleta/          GET|POST /coletar-cotacoes e coleta automática
    fontes/        um arquivo por site coletado
  cotacoes/        GET /cotacoes
  historico/       GET /historico e DELETE /historico/limpar
```
Execução local:
```
pip install -r requirements.txt
uvicorn main:app --reload
```
Variáveis de ambiente (copie `.env.example` para `.env`; reinicie a API após alterar):

| Variável | Padrão | Descrição |
|---|---|---|
| `MONGO_URI` | `mongodb://mongo-db:27017/` | conexão com o MongoDB |
| `COLETA_INTERVALO_HORAS` | `2` | intervalo entre coletas, de 1 a 24 |
| `COLETA_HORARIO_INICIO` | `00:00` | horário da primeira coleta do dia (HH:MM) |
| `FUSO_HORARIO` | `America/Sao_Paulo` | fuso dos horários de coleta |
| `FONTES_ATIVAS` | todas | chaves das fontes a coletar, separadas por vírgula |
| `URL_COOABRIEL`, `URL_CCCV`, `URL_NOTICIAS_AGRICOLAS_CONILON`, `URL_NOTICIAS_AGRICOLAS_PAINEL`, `URL_COTACAO_DO_CAFE_ES`, `URL_COTACAO_DO_CAFE_SAO_GABRIEL` | ver tabela de fontes | endereço de cada fonte |

Fontes fora de `FONTES_ATIVAS` não aparecem nas novas coletas. As URLs servem para acompanhar mudanças de endereço: cada coletor lê o formato do seu site, então um site diferente exige um novo coletor em `app/coleta/fontes/`.

Os horários se repetem todo dia a partir do início. Se o intervalo não dividir 24, o último intervalo do dia é menor.

Postman:
  importe [postman/cotacoes-cafe.postman_collection.json](postman/cotacoes-cafe.postman_collection.json) e ajuste a variável `base_url` (padrão `http://localhost:8000`).
