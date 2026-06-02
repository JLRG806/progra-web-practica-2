# Memoria del uso de IA — Análisis crítico

En este documento recojo errores reales que cometió la IA mientras me asistía en
el desarrollo, por qué su código era incorrecto o subóptimo y cómo lo corregí yo
a mano aplicando lo visto en clase. La IA aceleró el trabajo, pero la revisión
crítica y las decisiones fueron mías.

---

## Error 1 — Hashing con `passlib[bcrypt]` que rompe en tiempo de ejecución

**Qué generó la IA:**
```python
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
def hash_password(p): return pwd_context.hash(p)
```

**Por qué era incorrecto:**
Con las versiones actuales de `bcrypt` (4.x), `passlib` lanza al arrancar:
`AttributeError: module 'bcrypt' has no attribute '__about__'`. `passlib` lee un
atributo interno (`__about__.__version__`) que `bcrypt` eliminó en sus versiones
recientes. La IA generó código basado en tutoriales antiguos sin tener en cuenta
esta incompatibilidad de versiones: una **alucinación por datos desactualizados**.

**Corrección aplicada (`app/core/security.py`):**
Se eliminó `passlib` y se usa la librería `bcrypt` directamente, que es estable y
no depende de atributos internos de otra librería:
```python
import bcrypt
def hash_password(p): return bcrypt.hashpw(p.encode(), bcrypt.gensalt()).decode()
def verify_password(p, h): return bcrypt.checkpw(p.encode(), h.encode())
```
**Concepto de clase aplicado:** las contraseñas nunca se guardan en claro; se
almacena solo el hash con sal. La corrección mantiene el principio y elimina la
dependencia frágil.

---

## Error 2 — Consultas a la base de datos dentro de la capa de servicio

**Qué generó la IA:** al pedirle el `ProductService`, metió las consultas SQL
directamente en el servicio:
```python
class ProductService:
    def __init__(self, db: Session): self.db = db
    def get_product(self, id):
        return self.db.query(Product).filter(Product.id == id).first()  # ❌
```

**Por qué era subóptimo:**
Rompe la **separación de responsabilidades** exigida en el enunciado. El servicio
(lógica de negocio) quedaba acoplado a SQLAlchemy; cambiar de motor de BD o testear
la lógica con un repositorio simulado se volvía imposible sin reescribir el servicio.

**Corrección aplicada:**
Se introdujo la capa `repositories/`. El servicio recibe un `ProductRepository`
y solo orquesta reglas de negocio y excepciones de dominio; el repositorio es el
único que toca la BD:
```python
class ProductService:
    def __init__(self, repo: ProductRepository): self.repo = repo
    def get_product(self, id):
        product = self.repo.get_by_id(id)
        if product is None: raise NotFoundError(...)
        return product
```
**Concepto de clase aplicado:** patrón repositorio e inversión de dependencias.

---

## Error 3 — Uso de `datetime.utcnow()` (deprecado) en el JWT

**Qué generó la IA:**
```python
payload = {"exp": datetime.utcnow() + timedelta(minutes=60)}
```

**Por qué era incorrecto:**
`datetime.utcnow()` devuelve un datetime **sin información de zona horaria** y
está **deprecado desde Python 3.12** (emite `DeprecationWarning`). Usar fechas
naive para `exp` puede provocar cálculos de expiración ambiguos.

**Corrección aplicada (`app/core/security.py`):**
```python
now = datetime.now(timezone.utc)
payload = {"iat": now, "exp": now + expire_delta}
```
Fechas explícitamente en UTC, válidas en Python 3.12+.

---

## Error 4 — Clave secreta del JWT escrita en el código

**Qué generó la IA:**
```python
SECRET_KEY = "mysecretkey123"   # ❌ hardcodeada en el fuente
```

**Por qué era un fallo de seguridad:**
Una clave fija en el repositorio queda expuesta en el historial de Git y permite a
cualquiera **falsificar tokens** válidos. Es uno de los errores de seguridad más
comunes y la IA lo propuso sin advertirlo.

**Corrección aplicada:**
La `SECRET_KEY` se lee de variables de entorno mediante `pydantic-settings`
(`app/core/config.py`), el archivo `.env` está en `.gitignore` y se documenta
cómo generar una clave robusta con `secrets.token_urlsafe(48)`.
**Concepto de clase aplicado:** gestión de secretos fuera del código fuente.

---

## Conclusión

La IA me aceleró mucho el andamiaje del proyecto, pero **no es un oráculo**:
arrastra patrones desactualizados (Errores 1 y 3), tiende a generar código que
"funciona" pero viola la arquitectura que yo necesitaba (Error 2) e ignora
buenas prácticas de seguridad si no se las exijo explícitamente (Error 4). Mi
aportación estuvo en revisar críticamente cada sugerencia y corregirla con los
conceptos vistos en clase.
