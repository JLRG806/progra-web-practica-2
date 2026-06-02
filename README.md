# Práctica 2 — Backend en Python (FastAPI), arquitectura limpia e IA

Backend que reemplaza al de la práctica anterior, desarrollado en **Python con
FastAPI**, con arquitectura en capas, autenticación **JWT**, validación estricta
con **Pydantic**, manejo global de excepciones y persistencia real en **SQLite
mediante SQLAlchemy** (patrón repositorio).

El contrato de la API está **alineado con el frontend Svelte 5** de la práctica
anterior (su `api.ts`): mismas rutas, métodos y estructura JSON, por lo que el
frontend conecta sin cambios en su lógica.

> ⚠️ **Puerto:** el frontend apunta a `http://localhost:3000/api`, así que el
> backend debe ejecutarse en el **puerto 3000** (ver comando más abajo).

---

## 1. Arquitectura y separación de responsabilidades

```
app/
├── main.py              # App, CORS, manejadores de error, /uploads y routers
├── core/
│   ├── config.py        # Configuración (variables de entorno)
│   ├── security.py      # Hashing (bcrypt) + JWT (PyJWT, con id/username/role)
│   ├── exceptions.py    # Excepciones de dominio + manejadores globales
│   └── files.py         # Guardado de imágenes subidas
├── db/
│   ├── database.py      # Engine, sesión y dependencia get_db
│   └── seed.py          # Datos iniciales (admin, usuario y productos)
├── models/              # Modelos ORM (Product, User, CartItem)
├── schemas/             # Validación Pydantic + serializadores al JSON del front
├── repositories/        # ÚNICA capa con acceso a datos (consultas SQL)
├── services/            # Lógica de negocio (auth, productos, usuarios, carrito)
├── dependencies/        # get_current_user / require_admin (JWT y roles)
└── routers/             # Capa HTTP delgada (auth, productos, cart, users)
```

Flujo de cada petición: `router → service → repository → BD`. El router no tiene
lógica de negocio ni SQL; el servicio no conoce HTTP; el repositorio es lo único
que usa SQLAlchemy.

---

## 2. Instalación y ejecución

Requisitos: **Python 3.11+**.

```bash
git clone <URL-del-repo>
cd practica2-backend

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# Edita .env y pon tu propia SECRET_KEY:
#   python -c "import secrets; print(secrets.token_urlsafe(48))"

# Arranca en el puerto 3000 (el que espera el frontend)
uvicorn app.main:app --reload --port 3000
```

- API en `http://localhost:3000`
- Documentación interactiva (Swagger): `http://localhost:3000/docs`
- Imágenes subidas: `http://localhost:3000/uploads/<archivo>`

Al primer arranque se crean las tablas y se siembran datos (solo si la BD está vacía).

### Credenciales sembradas

| Usuario   | Contraseña     | Rol   |
|-----------|----------------|-------|
| `admin`   | `admin1234`    | admin |
| `usuario` | `usuario1234`  | user  |

---

## 3. Partes del backend en uso (endpoints principales y roles)

> Esta sección responde al requisito de entrega: "indicar qué partes del backend
> se están utilizando (endpoints principales y roles necesarios)".

Roles del sistema: **`user`** (lectura de productos, su propio carrito y perfil)
y **`admin`** (todo lo anterior + CRUD completo de productos y usuarios). Todos
los endpoints cuelgan del prefijo **`/api`**. El token se envía como cabecera
`Authorization: Bearer <token>`.

### Autenticación

| Método | Ruta             | Acceso   | Entrada / Salida                          |
|--------|------------------|----------|-------------------------------------------|
| POST   | `/api/login`     | público  | `{username, password}` → `{ token }`      |
| POST   | `/api/register`  | público  | `{username, password}` → usuario (rol `user`) |

El JWT incluye `id`, `username` y `role` en su payload (el frontend lo decodifica
para mostrar el usuario en la cabecera).

### Productos

| Método | Ruta                   | Acceso      | Entrada                                   |
|--------|------------------------|-------------|-------------------------------------------|
| GET    | `/api/productos`       | autenticado | opcional `?name=` (búsqueda por nombre)   |
| POST   | `/api/productos`       | **admin**   | `multipart/form-data`: `nombre`, `precio`, `imagen` (archivo), `activo` |
| PUT    | `/api/productos/{id}`  | **admin**   | JSON `{ nombre, precio }`                 |
| DELETE | `/api/productos/{id}`  | **admin**   | —                                         |

Producto (salida): `{ _id, nombre, precio, imagen, activo }`.

### Carrito (del usuario autenticado)

| Método | Ruta                    | Acceso      | Entrada              |
|--------|-------------------------|-------------|----------------------|
| GET    | `/api/cart`             | autenticado | —                    |
| POST   | `/api/cart/add`         | autenticado | JSON `{ productId }` |
| DELETE | `/api/cart/{productId}` | autenticado | —                    |

Ítem de carrito (salida): `{ productId: <producto completo>, quantity }`.

### Usuarios

| Método | Ruta              | Acceso                    | Entrada                              |
|--------|-------------------|---------------------------|--------------------------------------|
| GET    | `/api/users`      | **admin**                 | —                                    |
| POST   | `/api/users`      | **admin**                 | JSON `{ username, password, role }`  |
| PUT    | `/api/users/{id}` | el propio usuario o admin | JSON `{ username?, password?, role? }` (rol solo admin) |
| DELETE | `/api/users/{id}` | **admin**                 | —                                    |

Usuario (salida): `{ _id, username, role }` — nunca se expone la contraseña.

### Formato de errores (unificado)

El frontend lee `body.message`, así que el mensaje va en el nivel superior:

```json
{ "message": "No existe el producto con id 9999.", "code": "NOT_FOUND" }
```

En validación (422) se añade además `details` con el detalle de Pydantic.
Códigos: `VALIDATION_ERROR` (422), `UNAUTHORIZED` (401), `FORBIDDEN` (403),
`NOT_FOUND` (404), `CONFLICT` (409), `INTERNAL_ERROR` (500).

---

## 4. Documentación del uso de IA

En la carpeta `docs/`:
- `IA_prompts.md` — registro de prompts e iteraciones.
- `IA_analisis_critico.md` — errores/alucinaciones de la IA y su corrección.
