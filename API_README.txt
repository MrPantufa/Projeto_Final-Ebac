
API REST (DRF) endpoints principais:
- /api/posts/ [GET, POST] (auth para POST)
- /api/posts/{id}/ [GET, PATCH, DELETE] (dono para alterar/deletar)
- /api/posts/{id}/like/ [POST] (auth)
- /api/posts/{id}/unlike/ [POST] (auth)
- /api/comments/ [POST] (auth)  | [GET] lista todos
- /api/comments/{id}/ [GET, DELETE] (dono para deletar)
- /api/profiles/ [GET] (lista)
- /api/profiles/{id}/ [GET] (detalhe)
- /api/profiles/{id}/followers/ [GET]
- /api/profiles/{id}/following/ [GET]
- /api/profiles/{id}/follow/ [POST] (auth)
- /api/profiles/{id}/unfollow/ [POST] (auth)

Autenticação via sessão (login em /login/). Para testar no navegador, use o DRF browsable API.
