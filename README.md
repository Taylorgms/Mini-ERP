# 📦 Mini ERP

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)

Sistema web de controle de estoque, iniciado no curso de Python/Django. Dá para cadastrar itens, separar as quantidades por tipo de estoque e publicar anúncios em um catálogo que mostra o que está disponível.

> 🚧 Projeto em desenvolvimento.

## 📸 Telas

**Catálogo de anúncios**

![Catálogo de anúncios](docs/catalogo.png)

**Itens por estoque**

![Itens separados por estoque](docs/estoques.png)

## ✨ O que ele faz

- Cadastro de itens com código, descrição e unidade de medida
- Cadastro de tipos de estoque (almoxarifado, montagem etc.)
- Quantidade de cada item em cada estoque
- Lista dos itens que ainda não estão em nenhum estoque
- Catálogo de anúncios com preço, busca e total disponível somando todos os estoques
- Painel administrativo do Django

## 🚀 Como rodar

Precisa do Python 3.12 ou mais novo. No Windows:

```bash
git clone https://github.com/Taylorgms/Mini-ERP.git
cd Mini-ERP
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
cd erp
..\.venv\Scripts\python manage.py migrate
..\.venv\Scripts\python manage.py createsuperuser
..\.venv\Scripts\python manage.py runserver
```

Depois abra http://127.0.0.1:8000. Nas próximas vezes, basta abrir o `erp\start.bat`.

A chave secreta do Django é criada sozinha na primeira execução e não vai para o Git.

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
