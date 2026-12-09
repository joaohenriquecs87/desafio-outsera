## Desafio Técnico Outsera

### Visão Geral
API RESTful para processar o CSV dos indicados ao Golden Raspberry Awards (Pior Filme) e calcular o produtor com o maior intervalo entre dois prêmios consecutivos e o produtor que obteve dois prêmios consecutivos mais rápido.

### Instalação
``` shell
python -m venv venv               # Cria o ambiente virtual
source .venv/bin/activate         # Ativa o ambinete virtual. No Windows: .venv\Scripts\activate
pip install -r requirements.txt   # Instala as dependências da aplicação
```

### Executando a API

```shell
uvicorn src.main:app --reload
```
A API fica disponível em http://127.0.0.1:8000

### Rodando o Teste de Integração
Para rodar o teste de integração, execute o seguinte comando com o ambiente virtual ativado como descrito no item **Instalação**:

```shell
python -m pytest -p
```

### Endpoint Principal
GET /interval-winners

Retorna um JSON com os produtores de maior e menor intervalo entre vitórias consecutivas.

### Arquivo CSV Base

O arquivo **Movielist.csv** deve estar na raiz do projeto (fornecido no desafio). O caminho pode ser sobrescrito criando a variável de ambiente **CSV_PATH**.

### Estrutuda do Projeto
```text
desafio-outsera/
|-- src/
|   |-- main.py              # FastAPI app, lifespan, rota principal
|   |-- database.py          # Conexões SQLite, criação de tabelas
|   |-- importer.py          # Leitura e parse do CSV
|   |-- models.py            # Modelos do SQLAlchemy
|   |-- services.py          # Regras de negócio e cálculo de intervalos
|   |-- schemas.py           # Modelos Pydantic (request e response)
|   |-- config.py            # Configurações
|-- tests/
|   |-- test_integracao.py   # Arquivo usado para o teste de integração
|-- Movielist.csv            # CSV fornecido no desafio
|-- README.md                # Este arquivo
|-- requirements.txt         # Lista de dependências do projeto

```

### Decisões Importantes

#### Banco de dados

O requisito do desafio pede banco em memória com SGBD embarcado. Nesta branch, a camada de persistência foi migrada para SQLAlchemy (ORM) utilizando SQLite em memória (sqlite:///:memory:). Para manter o banco persistente durante todo o ciclo de vida da aplicação e permitir o acesso seguro entre as threads do FastAPI, a engine utiliza StaticPool com check_same_thread=False, enquanto cada requisição recebe sua própria instância isolada de Session.

#### Formato da Resposta
O endpoint de resposta retorna um **IntervalWinners** que contém 2 listas denominadas **min** e **max**, ambas contendo **Intevral** com:

- **producer**: nome do produtor.
- **interval**: quantidade de anos entre os 2 prêmios consecutivos.
- **previousWin**: ano da vitória anterior.
- **followingWin**: ano da vitória seguinte.

Caso não haja produtores com vitórias consecutivas em uma das listas, ou ambas, as listas **min** e **max** aparecem vazias.

#### Regra de Desempate

Quando mais de um par consecutivo para o mesmo produtor é encontrado para o mesmo intevalo, o desempate ocorre pegando os prêmios mais recentes.

### Váriaveis de Ambiente
- **CSV_PATH**: Caminho para o arquivo CSV. É opcional, o padrão já busca **Movielist.csv** na raíz do projeto.

### Observações
- O import do CSV ocorre automaticamente na inicialização da aplicação via **lifespan**.
- Banco de dados criado em memória. Reiniciar a aplicação recria todo o banco.