# Sistema de Gerenciamento de Chamados — SQL e NoSQL

Projeto acadêmico desenvolvido em Python e Flask para registrar solicitações de suporte técnico e acompanhar o histórico de atendimento.

## 1. Tecnologias
- Python 3
- Flask: criação das páginas e rotas da aplicação.
- SQLite + Flask-SQLAlchemy: armazenamento relacional dos usuários, categorias e chamados.
- MongoDB + PyMongo: armazenamento documental do histórico de atendimento.
- Git e GitHub: versionamento do código.

## 2. Organização dos bancos
### SQL (SQLite)
O banco `chamados.db` contém três tabelas:
- `usuarios`: nome e e-mail do solicitante.
- `categorias`: classificação do problema.
- `chamados`: equipamento, descrição, status, data, usuário e categoria.

As tabelas se relacionam por chaves primárias e estrangeiras. Um usuário pode abrir vários chamados, e uma categoria pode classificar vários chamados.

### NoSQL (MongoDB)
O banco `sistema_suporte`, coleção `historicos`, guarda documentos com:
- `chamado_id`: identifica o chamado relacionado.
- `data`: data e hora da movimentação.
- `responsavel`: pessoa que realizou o atendimento.
- `acao`: tipo de movimentação.
- `observacao`: comentário ou descrição da alteração.

Quando um chamado é criado, uma movimentação é enviada ao MongoDB. Quando seu status é alterado ou um comentário é registrado, um novo documento de histórico é inserido.

## 3. Requisitos
- Python 3.10 ou superior.
- MongoDB instalado e em execução localmente, ou uma URI de conexão do MongoDB Atlas.
- Git.

## 4. Instalação
Abra o terminal na pasta do projeto e execute:

```bash
python -m venv venv
```

No Windows:
```bash
venv\Scripts\activate
```

Instale as dependências:
```bash
pip install -r requirements.txt
```

Inicie o MongoDB localmente. Por padrão, a aplicação utiliza:
`mongodb://localhost:27017/`

Se utilizar MongoDB Atlas, configure a variável `MONGO_URI` com a URI fornecida pelo serviço.

Execute:
```bash
python app.py
```

Abra no navegador:
`http://127.0.0.1:5000`

## 5. Como testar
1. Acesse **Novo chamado**.
2. Informe nome, e-mail, equipamento, categoria e descrição.
3. Salve e confira o chamado na página de detalhes.
4. Altere o status para **Em andamento** e escreva um comentário.
5. Salve e confira os novos registros na seção **Histórico de atendimento (MongoDB)**.
6. Altere o status para **Concluído** e confira a nova movimentação.

## 6. Versionamento com Git
Exemplo de sequência de commits:
```bash
git init
git add .
git commit -m "Cria estrutura inicial do projeto"
git add .
git commit -m "Implementa banco SQL e modelos"
git add .
git commit -m "Integra MongoDB para histórico"
git add .
git commit -m "Cria telas de cadastro e consulta de chamados"
git add .
git commit -m "Adiciona documentação e instruções"
```

Para publicar no GitHub, crie um repositório vazio e conecte-o:
```bash
git branch -M main
git remote add origin https://github.com/SEU-USUARIO/chamados_sql_nosql.git
git push -u origin main
```
Substitua `SEU-USUARIO` pelo seu usuário do GitHub.

## 7. Respostas às questões para reflexão

### 1. Por que os dados principais dos chamados foram armazenados em um banco SQL?
Porque são informações organizadas e que possuem relações entre si, como usuários, categorias e chamados. O banco relacional permite utilizar tabelas, chaves primárias e estrangeiras, ajudando a manter a integridade e evitar informações inconsistentes.

### 2. Por que o histórico de atendimento foi armazenado em um banco NoSQL?
Porque o histórico é formado por registros de acontecimentos, comentários e alterações que podem variar de um atendimento para outro. O MongoDB armazena essas informações em documentos flexíveis, facilitando registrar novas movimentações sem precisar alterar a estrutura das tabelas SQL.

### 3. Quais são as principais diferenças entre os modelos relacional e documental?
O modelo relacional organiza os dados em tabelas com linhas, colunas e relacionamentos definidos. Já o modelo documental armazena informações em documentos, geralmente no formato semelhante a JSON, permitindo maior flexibilidade na estrutura dos registros.

### 4. Qual é a importância do Git e do histórico de commits no desenvolvimento de software?
O Git registra as mudanças feitas no código ao longo do desenvolvimento. Os commits identificam cada etapa por meio de mensagens, facilitando acompanhar o que foi alterado, localizar erros e recuperar versões anteriores. O GitHub permite armazenar e compartilhar o repositório remotamente.

## 8. Observação importante
A aplicação utiliza SQLite para os dados principais e MongoDB para o histórico. Para que a integração completa funcione, o serviço MongoDB precisa estar disponível. Se o MongoDB estiver desligado, as páginas principais ainda podem abrir, mas o histórico não será gravado nem consultado até a conexão ser restabelecida.
