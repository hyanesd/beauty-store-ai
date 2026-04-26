"""
Modulo del servicio de IA usando Google Gemini.

Asistente de belleza que recomienda productos de maquillaje
segun tipo de piel, tono y preferencias del usuario.
"""

import os
import asyncio
from typing import List

import google.generativeai as genai

from src.domain.entidades import ProductoMaquillaje, ContextoChat

# Modelos disponibles para fallback automatico
# Se prueban en orden hasta que uno funcione
MODELOS_DISPONIBLES = [
    "models/gemini-2.5-flash",
    "models/gemini-2.0-flash",
    "models/gemini-flash-latest"
]


class GeminiService:
    """
    Servicio de IA que usa Google Gemini para el asistente de belleza.

    Genera respuestas inteligentes sobre productos de maquillaje
    usando el catalogo disponible. Si un modelo falla por cuota
    o disponibilidad, intenta automaticamente con el siguiente.
    """

    def __init__(self) -> None:
        """
        Inicializa el servicio configurando el cliente de Gemini.

        Raises:
            ValueError: Si GEMINI_API_KEY no esta definida.
        """
        self.api_key = os.getenv("GEMINI_API_KEY")

        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY no esta configurada. "
                "Agregala en tu archivo .env"
            )

        genai.configure(api_key=self.api_key)

        self.modelo_activo = MODELOS_DISPONIBLES[0]

    async def generar_respuesta(
        self,
        mensaje_usuario: str,
        catalogo: List[ProductoMaquillaje],
        contexto: ContextoChat,
    ) -> str:
        """
        Genera una respuesta inteligente usando Gemini.

        Construye un prompt con el catalogo y el historial
        del usuario. Si un modelo falla por cuota o error,
        prueba automaticamente con el siguiente.

        Args:
            mensaje_usuario (str): Mensaje actual del cliente.
            catalogo (List[ProductoMaquillaje]): Productos disponibles.
            contexto (ContextoChat): Historial de conversacion.

        Returns:
            str: Respuesta generada por Gemini.

        Raises:
            Exception: Si todos los modelos fallan.
        """
        info_catalogo = self._formatear_catalogo(catalogo)
        historial = contexto.formatear_para_prompt()

        prompt = self._construir_prompt(
            mensaje_usuario,
            info_catalogo,
            historial,
        )

        loop = asyncio.get_event_loop()

        ultimo_error = None

        # Intentar con cada modelo disponible
        for nombre_modelo in MODELOS_DISPONIBLES:

            try:

                modelo = genai.GenerativeModel(
                    model_name=nombre_modelo
                )

                # Ejecutar en hilo para no romper async
                respuesta = await loop.run_in_executor(
                    None,
                    lambda: modelo.generate_content(prompt)
                )

                # Validar respuesta
                if hasattr(respuesta, "text") and respuesta.text:

                    self.modelo_activo = nombre_modelo

                    return respuesta.text.strip()

                raise Exception("Respuesta vacia")

            except Exception as e:

                print(
                    f"ERROR GEMINI ({nombre_modelo}):",
                    str(e)
                )

                error_str = str(e)

                # Intentar siguiente modelo
                if any(
                    c in error_str
                    for c in ["429", "404", "quota"]
                ):
                    ultimo_error = e
                    continue

                ultimo_error = e
                continue

        raise Exception(
            f"Todos los modelos fallaron. "
            f"Ultimo error: {ultimo_error}"
        )

    def _formatear_catalogo(
        self,
        catalogo: List[ProductoMaquillaje],
    ) -> str:
        """
        Convierte el catalogo a texto legible para Gemini.

        Args:
            catalogo: Lista de entidades ProductoMaquillaje disponibles en tienda.

        Returns:
            Cadena de texto con cada producto formateado en una linea,
            o un mensaje indicando que no hay productos disponibles.
        """
        if not catalogo:
            return "No hay productos disponibles."

        lineas = []

        for p in catalogo:

            disponibilidad = (
                f"Stock: {p.stock}"
                if p.stock > 0
                else "Agotado"
            )

            lineas.append(
                f"- {p.nombre} | {p.marca} | {p.categoria} | "
                f"Piel: {p.tipo_piel} | "
                f"Tono: {p.tono} | "
                f"${p.precio:.2f} | "
                f"{disponibilidad}"
            )

        return "\n".join(lineas)

    def _construir_prompt(
        self,
        mensaje: str,
        catalogo_txt: str,
        historial: str
    ) -> str:
        """
        Construye el prompt completo para enviar a Gemini.

        Incluye historial conversacional y reglas claras
        para mantener coherencia en las recomendaciones.

        Args:
            mensaje: Mensaje actual enviado por el cliente.
            catalogo_txt: Catalogo de productos formateado como texto.
            historial: Historial reciente de la conversacion formateado como texto.

        Returns:
            Cadena de texto con el prompt completo listo para enviar a Gemini.
        """
        seccion_historial = ""

        if historial:
            seccion_historial = f"""
CONVERSACION ANTERIOR:
{historial}

IMPORTANTE:
- Usa esta conversacion para entender el contexto del cliente.
- Si ya se estaba recomendando un tipo de producto (ej: base),
  intenta mantener ese tipo salvo que el cliente indique cambiar.
"""

        return f"""Eres BeautyBot, un asistente experto en maquillaje.

Tu objetivo es recomendar productos segun:
- tipo de piel
- tono
- categoria del producto

CATALOGO DISPONIBLE:
{catalogo_txt}

INSTRUCCIONES IMPORTANTES:

- Responde siempre en español
- Usa el historial para mantener coherencia
- Si el cliente menciona un tipo de producto (ej: base),
  intenta seguir recomendando ese mismo tipo
- Recomienda solo productos del catalogo
- Explica por que el producto es adecuado
- Menciona nombre, categoria, tipo de piel y tono
- Mantén respuestas claras y profesionales
- Máximo 3 párrafos

{seccion_historial}

MENSAJE DEL CLIENTE:
{mensaje}

RESPUESTA DE BEAUTYBOT:"""