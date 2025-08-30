# Projeto Final — Twiclone (Django)

Rede social simples inspirada no X/Twitter.  
**Back-end e front-end** monolítico com **Django + templates** (Bootstrap).

## Stack
- Python 3.11+ / Django 5
- SQLite (desenvolvimento)
- Bootstrap 5 (UI)

## Funcionalidades
- **Autenticação:** signup, login, logout (logout por **POST**).
- **Perfil:** editar display name e avatar, troca de senha.
- **Postagens:** criar, listar no feed.
- **Interações:** curtir/descurtir; comentar; **excluir comentário** (autor do comentário ou dono do post).
- **Social:** seguir/deixar de seguir; contadores; **feed mostra apenas seguidos**.
- **UX:** navegação global; “preservar rolagem” ao curtir/comentar/excluir.

## Como rodar localmente

> Pré-requisitos: Python 3.11+ (Windows PowerShell 5.1 ou Bash).

```bash

git clone <repo_url>
cd "projeto final"   

# venv
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

# dependências
pip install -r requirements.txt

# migrações e servidor
python manage.py migrate
python manage.py runserver


Abra http://127.0.0.1:8000/
 no navegador.
(Para parar o servidor: Ctrl + C no terminal.)

URLs principais

Home/feed: /

Explorar: /explore/

Cadastro: /signup/

Login: /login/

Editar perfil: /settings/profile/

Trocar senha: /password_change/

Perfil público: /profile/<username>/

Observações

O logout é por POST – use o botão Sair do menu.

Acessar /logout/ via GET retorna 405 (Method Not Allowed) e é o comportamento esperado.

Estado do projeto

OK: autenticação, perfil, seguir/feed, posts, likes, comentários, UI com templates.

Pendente: deploy online (entrega local).

Licença

Uso acadêmico.