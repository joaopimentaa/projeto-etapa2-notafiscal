\# GSKD - Etapa 2



\## Projeto Administrativo-Financeiro



Este documento descreve a aplicação da metodologia GSKD/Get Shit Done na Etapa 2 do projeto acadêmico.



\---



\## G — Goal / Objetivo



Implementar a análise dos dados extraídos na Etapa 1, consultando o banco de dados e registrando automaticamente uma conta a pagar.



O sistema deve receber os dados extraídos da nota fiscal, verificar se fornecedor, faturado e classificação da despesa já existem no banco, criar os registros ausentes e lançar o movimento financeiro com sua parcela.



\---



\## S — Scope / Escopo



A Etapa 2 contempla:



\- Consultar se o fornecedor existe no banco de dados.

\- Consultar se o faturado existe no banco de dados.

\- Consultar se a classificação da despesa existe no banco de dados.

\- Exibir na tela se cada item existe ou não.

\- Criar fornecedor, faturado e classificação quando não existirem.

\- Criar um novo registro em MovimentoContas.

\- Criar um novo registro em ParcelaContas.

\- Informar ao usuário que o lançamento foi realizado com sucesso.



Fora do escopo desta etapa:



\- Controle completo de contas a receber.

\- Baixa de parcelas pagas.

\- Exclusão de cadastros.

\- Relatórios financeiros avançados.



\---



\## K — Knowledge / Conhecimento



Conhecimentos e componentes usados:



\- Python

\- Django

\- Django ORM

\- PostgreSQL

\- Docker

\- Templates HTML do Django

\- Extração de dados via Agent1/Gemini

\- Models: Pessoa, Classificacao, MovimentoContas e ParcelaContas



Regras consideradas:



\- Cadastros não devem ser excluídos.

\- Cadastros devem ser inativados.

\- Cadastros inativos podem ser reativados.

\- Um movimento pode possuir uma ou mais parcelas.

\- Um movimento pode possuir uma ou mais classificações.



\---



\## D — Delivery / Entrega



Ao final da Etapa 2, a entrega deve conter:



\- Projeto Django funcionando.

\- Banco PostgreSQL configurado.

\- Consulta de fornecedor, faturado e despesa.

\- Criação automática de registros inexistentes.

\- Criação de MovimentoContas.

\- Criação de ParcelaContas.

\- Mensagem de sucesso para o usuário.

\- Docker configurado.

\- Código no GitHub.

\- Link do GitHub e do Docker postados no Classroom.



\---



\## Fluxo de execução da Etapa 2



1\. Usuário envia a nota fiscal em PDF.

2\. O Agent1 extrai os dados principais.

3\. O sistema consulta o fornecedor no banco.

4\. O sistema consulta o faturado no banco.

5\. O sistema consulta a classificação da despesa no banco.

6\. O sistema informa na tela quais registros existem ou não.

7\. O sistema cria os registros ausentes.

8\. O sistema cria o movimento de contas a pagar.

9\. O sistema cria a parcela vinculada ao movimento.

10\. O sistema exibe mensagem de lançamento realizado com sucesso.



\---



\## Checklist GSKD



\### Planejar



\- \[x] Entender o enunciado da Etapa 2.

\- \[x] Identificar entidades afetadas.

\- \[x] Definir banco PostgreSQL.

\- \[x] Manter Django como framework principal.



\### Construir



\- \[x] Ajustar settings.py.

\- \[x] Ajustar agent\_extracaodados.py.

\- \[x] Criar models.

\- \[x] Configurar admin.

\- \[ ] Criar migrations.

\- \[ ] Criar service da Etapa 2.

\- \[ ] Ajustar views.

\- \[ ] Ajustar templates.



\### Verificar



\- \[ ] Testar envio de PDF.

\- \[ ] Testar consulta de fornecedor.

\- \[ ] Testar consulta de faturado.

\- \[ ] Testar consulta de classificação.

\- \[ ] Testar criação de movimento.

\- \[ ] Testar criação de parcela.

\- \[ ] Testar mensagem final ao usuário.



\### Entregar



\- \[ ] Criar Dockerfile.

\- \[ ] Criar docker-compose.yml.

\- \[ ] Testar projeto via Docker.

\- \[ ] Subir projeto no GitHub.

\- \[ ] Postar links no Classroom.

