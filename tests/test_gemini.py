"""
Script de prueba para verificar la conexion con Google Gemini.

Carga la API Key desde el archivo .env, configura el cliente de Gemini
y realiza una peticion de prueba para confirmar que el servicio responde
correctamente antes de levantar la aplicacion.
"""
import os
from dotenv import load_dotenv
import google.generativeai as genai

# Cargar variables desde .env
load_dotenv()

# Obtener API key
api_key = os.getenv("GEMINI_API_KEY")
print("API KEY detectada:", bool(api_key))

# Mostrar inicio de la key 
if api_key:
    print("API KEY empieza por:", api_key[:6])

# Configurar Gemini
genai.configure(api_key=api_key)

try:
    print("\nProbando modelo Gemini...\n")
    # Modelo que existe en mi cuenta
    modelo = genai.GenerativeModel(
        "models/gemini-2.5-flash"
    )
    respuesta = modelo.generate_content(
        "Responde solo: hola"
    )
    print("RESPUESTA GEMINI:")
    print(respuesta.text)

except Exception as e:
    print("\nERROR GEMINI:")
    print(str(e))