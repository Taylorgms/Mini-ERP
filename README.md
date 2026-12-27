# 🛒 Mini ERP

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)

Sistema web de controle de estoque, iniciado no curso de Python/Django, com exemplos de um supermercado. Dá para cadastrar itens, separar as quantidades por tipo de estoque e publicar anúncios com foto em um catálogo que mostra o que está disponível.

> 🚧 Projeto em desenvolvimento.

## 📸 Telas

**Store**

![Store dividida por categoria](docs/catalogo.png)

**Itens por estoque**

![Itens separados por estoque](docs/estoques.png)

**Anúncios**

![Lista de anúncios](docs/anuncios.png)

**Cadastro**

![Cadastro de item](docs/cadastro.png)

## ✨ O que ele faz

- Cadastro de itens com código, descrição e unidade de medida, já escolhendo o estoque e a quantidade
- Botão **Novo** em todas as telas, atalhos para criar um item direto no estoque e opção de salvar e já criar outro
- Cadastro de tipos de estoque (hortifruti, padaria, bebidas etc.)
- Edição e exclusão de itens, estoques, quantidades e anúncios, com confirmação
- Quantidade de cada item em cada estoque
- Lista dos itens que ainda não estão em nenhum estoque
- Store dividida por categoria, com busca que ignora acentos, filtro e ordenação
- Catálogo de anúncios com foto, preço, busca e total disponível somando todos os estoques
- Painel administrativo do Django

## 🚀 Como rodar

Precisa do Python 3.12 ou mais novo. No Windows:

```bash
git clone https://github.com/Taylorgms/Mini-ERP.git
cd Mini-ERP
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
cd erp
copy banco_exemplo.sqlite3 db.sqlite3
..\.venv\Scripts\python manage.py createsuperuser
..\.venv\Scripts\python manage.py runserver
```

O `banco_exemplo.sqlite3` já vem com 30 produtos, os estoques e os anúncios com foto. Ele não tem nenhum usuário: o `createsuperuser` cria o seu, para entrar no Admin.

Prefere começar do zero? No lugar do `copy`, rode `python manage.py migrate` (e `python manage.py popular_mercado`, se quiser os produtos de exemplo).

As fotos são de licença livre, com os [créditos aqui](erp/producao/exemplos/CREDITOS.md).

Depois abra http://127.0.0.1:8000. Nas próximas vezes, basta abrir o `erp\start.bat`.

A chave secreta do Django é criada sozinha na primeira execução e não vai para o Git.

Para rodar os testes, use `..\.venv\Scripts\python manage.py test`.

## 📁 Organização

```
erp/
  erp/          Configurações e rotas principais
  producao/     Itens, estoques e anúncios (models, views, forms e telas)
  start.bat     Atalho para ligar o sistema no Windows
docs/           Imagens deste README
```

---

Feito por **[Taylor Gomes](https://github.com/Taylorgms)** 💙
