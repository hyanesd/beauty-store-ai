"""
Modulo principal de la API REST de Beauty Store AI.

Define la aplicacion FastAPI, los middlewares y todos los endpoints
para la gestion de productos de maquillaje y el chat con BeautyBot.
"""
from datetime import datetime
from typing import List

from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import uuid

from src.infrastructure.db.base_datos import obtener_sesion, inicializar_bd
from src.infrastructure.repositories.repositorio_productos import RepositorioSQLProductos
from src.infrastructure.repositories.repositorio_chat import RepositorioSQLChat
from src.infrastructure.llm_providers.gemini_service import GeminiService

from src.application.servicio_productos import ServicioProductos
from src.application.servicio_chat import ServicioChat

from src.application.dtos import (
    ProductoDTO,
    FiltroProductoDTO,
    VentaDTO,
    ResultadoVentaDTO,
    SolicitudChatDTO,
    RespuestaChatDTO,
    HistorialMensajeDTO,
)

from src.domain.excepciones import (
    ProductoNoEncontrado,
    DatosProductoInvalidos,
    ErrorServicioChat,
)

app = FastAPI(
    title="Beauty Store AI",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def al_iniciar():
    """Inicializa la base de datos al arrancar la aplicacion."""
    inicializar_bd()


@app.get("/")
def inicio():
    """Retorna el estado basico de la API."""
    return {"status": "ok", "api": "Beauty Store AI"}


@app.get("/health")
def health():
    """Verifica que el servicio este activo y retorna la hora actual."""
    return {
        "estado": "activo",
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/productos", response_model=List[ProductoDTO])
def listar_productos(
    categoria: str = Query(default=None),
    tipo_piel: str = Query(default=None),
    tono: str = Query(default=None),
    db: Session = Depends(obtener_sesion),
):
    """Lista los productos del catalogo con filtros opcionales por categoria, tipo de piel y tono."""
    repo = RepositorioSQLProductos(db)
    servicio = ServicioProductos(repo)

    filtro = FiltroProductoDTO(
        categoria=categoria,
        tipo_piel=tipo_piel,
        tono=tono,
    )

    return servicio.buscar_con_filtros(filtro)


@app.get("/productos/disponibles", response_model=List[ProductoDTO])
def disponibles(db: Session = Depends(obtener_sesion)):
    """Lista unicamente los productos con stock disponible."""
    repo = RepositorioSQLProductos(db)
    servicio = ServicioProductos(repo)
    return servicio.listar_disponibles()


@app.get("/productos/{producto_id}", response_model=ProductoDTO)
def obtener_producto(producto_id: int, db: Session = Depends(obtener_sesion)):
    """Retorna el detalle de un producto por su ID. Lanza 404 si no existe."""
    repo = RepositorioSQLProductos(db)
    servicio = ServicioProductos(repo)

    try:
        return servicio.buscar_por_id(producto_id)
    except ProductoNoEncontrado as e:
        raise HTTPException(status_code=404, detail=e.mensaje)


@app.post("/productos/{producto_id}/comprar", response_model=ResultadoVentaDTO)
def comprar(
    producto_id: int,
    datos: VentaDTO,
    db: Session = Depends(obtener_sesion),
):
    """Procesa la compra de un producto reduciendo su stock. Lanza 404 o 400 si hay error."""
    repo = RepositorioSQLProductos(db)
    servicio = ServicioProductos(repo)

    try:
        return servicio.procesar_venta(producto_id, datos.cantidad)
    except ProductoNoEncontrado as e:
        raise HTTPException(status_code=404, detail=e.mensaje)
    except DatosProductoInvalidos as e:
        raise HTTPException(status_code=400, detail=e.mensaje)


@app.post("/chat", response_model=RespuestaChatDTO)
async def chat(solicitud: SolicitudChatDTO, db: Session = Depends(obtener_sesion)):
    """Procesa un mensaje del cliente y retorna la respuesta de BeautyBot."""
    repo_prod = RepositorioSQLProductos(db)
    repo_chat = RepositorioSQLChat(db)

    # Generar sesion_id automaticamente
    if not solicitud.sesion_id:
        solicitud.sesion_id = str(uuid.uuid4())

    try:
        ia = GeminiService()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error inicializando IA: {str(e)}")

    servicio = ServicioChat(
        repositorio_productos=repo_prod,
        repositorio_chat=repo_chat,
        servicio_ia=ia,
    )

    try:
        return await servicio.procesar_mensaje(solicitud)
    except ErrorServicioChat as e:
        raise HTTPException(status_code=500, detail=e.mensaje)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error inesperado: {str(e)}")


@app.get("/chat/historial/{sesion_id}", response_model=List[HistorialMensajeDTO])
def historial(sesion_id: str, db: Session = Depends(obtener_sesion)):
    """Retorna el historial de mensajes de una sesion de chat."""
    repo_prod = RepositorioSQLProductos(db)
    repo_chat = RepositorioSQLChat(db)

    servicio = ServicioChat(
        repositorio_productos=repo_prod,
        repositorio_chat=repo_chat,
        servicio_ia=None,
    )

    return servicio.obtener_historial(sesion_id)


@app.delete("/chat/historial/{sesion_id}")
def limpiar(sesion_id: str, db: Session = Depends(obtener_sesion)):
    """Elimina todos los mensajes de una sesion de chat."""
    repo = RepositorioSQLChat(db)
    eliminados = repo.eliminar_historial_sesion(sesion_id)
    return {"eliminados": eliminados}