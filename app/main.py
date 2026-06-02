"""
Punto de entrada FastAPI.

Responsabilidad única: crear la app, configurar CORS, registrar los manejadores
globales de errores, servir las imágenes subidas y montar los routers bajo /api.
La lógica vive en services/, los datos en repositories/, el HTTP en routers/.
"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.exceptions import register_exception_handlers
from app.core.files import UPLOAD_DIR
from app.db.database import Base, SessionLocal, engine
from app.db.seed import seed

# Importar los modelos asegura que SQLAlchemy registre sus tablas.
from app.models import cart as _cart  # noqa: F401
from app.models import product as _product  # noqa: F401
from app.models import user as _user  # noqa: F401
from app.routers import auth, cart, products, users


@asynccontextmanager
async def lifespan(_: FastAPI):
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()
    yield


app = FastAPI(title=settings.APP_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

# Imágenes subidas accesibles en http://localhost:3000/uploads/<archivo>
os.makedirs(UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

# Routers bajo /api  ->  /api/login, /api/register, /api/productos, /api/cart, /api/users
app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(products.router, prefix=settings.API_PREFIX)
app.include_router(cart.router, prefix=settings.API_PREFIX)
app.include_router(users.router, prefix=settings.API_PREFIX)


@app.get("/", tags=["health"])
def health_check():
    return {"status": "ok", "app": settings.APP_NAME}
