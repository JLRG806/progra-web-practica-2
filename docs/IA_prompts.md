# Memoria del uso de IA — Registro de prompts e iteraciones

**Herramientas utilizadas:** ChatGPT (GPT-4) como asistente de consulta y
GitHub Copilot para autocompletado puntual en el editor.

**Cómo trabajé:** usé la IA como una herramienta de apoyo, no como generadora
ciega de código. Yo definí la arquitectura, tomé las decisiones de diseño y
revisé/corregí cada salida con los conceptos vistos en clase. A continuación
recojo los prompts clave que escribí y cómo los fui refinando cuando el primer
resultado no me sirvió.

---

## 1. Andamiaje del proyecto en capas

**Mi primer prompt:**
> "Dame una estructura de carpetas para un backend en FastAPI con CRUD de
> productos y usuarios."

**Qué pasó:** me devolvió un único `main.py` con las rutas, las consultas y la
lógica mezcladas. Funcionaba, pero incumplía el requisito de separación de
responsabilidades, así que lo descarté.

**Cómo lo refiné:**
> "No quiero todo en main.py. Reorganízalo en capas: una carpeta `routers` solo
> para el manejo HTTP, `services` para la lógica de negocio y `repositories`
> para el acceso a datos. Los routers no deben tener consultas SQL ni reglas de
> negocio, solo llamar a los servicios."

**Resultado:** la estructura que finalmente monté (`routers/`, `services/`,
`repositories/`, `models/`, `schemas/`, `core/`). La lección fue que tenía que
**nombrar yo cada capa y su responsabilidad**; pedir "buena arquitectura" a
secas no servía de nada.

---

## 2. Compatibilidad con mi frontend Svelte (lo que más iteré)

Esto fue lo más importante, porque el frontend de la práctica anterior no se
podía tocar. Tuve que asegurarme de que el backend respetara el contrato.

**Mi prompt:**
> "Mi frontend en Svelte 5 ya consume una API (te paso el `api.ts`). Tengo que
> respetar su contrato EXACTO: el login es `POST /api/login` con
> `{username, password}` y devuelve `{ token }`; los productos están en
> `/api/productos` con campos en español `{ _id, nombre, precio, imagen, activo }`
> y se crean con `multipart/form-data` (subida de imagen); hay un carrito en
> `/api/cart`; los roles son `user` y `admin`. Ajusta los modelos, esquemas y
> rutas a esto."

**Qué corregí a mano:** la primera versión me había puesto campos en inglés
(`name`, `price`) y un login que devolvía un objeto con el usuario. Lo cambié yo
para que los campos fueran en español, el id se expusiera como `_id` (string), el
login devolviera solo `{ token }` (con `username` y `role` dentro del JWT para
poder decodificarlos en la cabecera) y para que el POST de producto aceptara
`multipart/form-data`. También añadí el recurso Carrito que faltaba.

---

## 3. Configuración de JWT

**Mi prompt inicial:**
> "Implementa login con JWT en FastAPI."

**Qué pasó:** usó `OAuth2PasswordRequestForm`, que espera datos de formulario.
Mi frontend manda las credenciales como **JSON**, así que el login fallaba.

**Cómo lo refiné:**
> "El login recibe JSON, no form-data. Cámbialo para que use un esquema Pydantic
> como body y que el token se lea de la cabecera Authorization con HTTPBearer.
> Usa PyJWT, no python-jose."

**Resultado:** `LoginRequest` como esquema y `HTTPBearer` para extraer el token.
Así mantuve la compatibilidad sin tocar el frontend.

---

## 4. Protección de rutas por rol

**Mi prompt:**
> "Crea dependencias reutilizables `get_current_user` y `require_admin` que
> validen el JWT, devuelvan 401 si falta o es inválido el token y 403 si el
> usuario no es admin."

**Qué corregí:** el primer resultado solo leía el rol del payload del token. Lo
cambié para que `get_current_user` **recargue el usuario real desde la BD**, de
forma que si borro un usuario o le cambio el rol, su token antiguo deje de dar
acceso.

---

## 5. Manejo global de excepciones

**Mi prompt:**
> "Quiero un manejador global de errores que capture mis excepciones de negocio
> y las de validación de Pydantic y las devuelva todas con el mismo formato
> JSON `{error: {code, message}}`, más un 500 genérico para lo no previsto."

**Resultado:** las clases de `core/exceptions.py` y su registro en `main.py`.
Tuve que pedirle expresamente que **reempaquetara también el 422 de Pydantic**,
porque por defecto salía con otro formato distinto al del resto de la API.

---

## 6. Persistencia con SQLAlchemy y patrón repositorio

**Mi prompt:**
> "Sustituye las listas en memoria por SQLite con SQLAlchemy 2.0. Encapsula todo
> el acceso a datos en clases repositorio; los servicios NO deben importar
> SQLAlchemy."

**Qué corregí:** la IA seguía colando consultas en la capa de servicio (lo
detallo en `IA_analisis_critico.md`). Lo separé yo introduciendo de verdad la
capa de repositorios.
