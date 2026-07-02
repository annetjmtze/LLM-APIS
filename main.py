from anthropic import Anthropic, APIError
from dotenv import load_dotenv, find_dotenv
import json
import os
import sys

# Cargar variables
print(f"Ejecutando script desde: {os.getcwd()}")
dotenv_path = find_dotenv()
if not dotenv_path:
    print("\nAdvertencia: No se pudo encontrar el archivo .env.")
    print("Asegúrate de que el archivo se llame exactamente '.env' (y no '.env.txt') y esté en la carpeta actual.")
else:
    print(f"Archivo .env encontrado, cargando variables desde: {dotenv_path}")
    load_dotenv(dotenv_path=dotenv_path)

# Obtener la API key
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    print("\nError: La variable de entorno ANTHROPIC_API_KEY no está configurada o no se pudo leer.")
    print("Verifica que el archivo .env esté en la carpeta correcta y que el script se ejecute desde allí.")
    sys.exit(1)

# Crear cliente
client = Anthropic(api_key=api_key)

# Pedir medicamento
medicamento = input("Escribe un medicamento: ")

try:
    # Solicitud
    print("\nConsultando al asistente...")
    respuesta = client.messages.create(
        model="claude-haiku-4-5-20251001", # Modelo actualizado
        max_tokens=300,
        system="""
Eres un asistente experto en medicamentos en México.
Da una descripción breve.
Tu respuesta DEBE ser únicamente un objeto JSON válido, sin texto adicional antes o después.
El JSON debe tener la siguiente estructura:
{
  "nombre ingresado": "string",
  "nombre_generico": "string",
  "uso_principal": "string",
  "requiere_receta": boolean
}
""",
        messages=[
            {
                "role": "user",
                "content": medicamento
            }
        ]
    )

    print("\nRespuesta:")
    print(respuesta.content[0].text)
    # Parsear la respuesta JSON
    respuesta_texto = respuesta.content[0].text

# Eliminar Markdown si existe
    respuesta_texto = respuesta_texto.replace("```json", "")
    respuesta_texto = respuesta_texto.replace("```", "")
    respuesta_texto = respuesta_texto.strip()

    datos_medicamento = json.loads(respuesta_texto)

    print("\n--- Ficha del Medicamento ---")
    print(f"Nombre ingresado: {datos_medicamento.get('nombre ingresado', 'No disponible')}")
    print(f"Nombre genérico: {datos_medicamento.get('nombre_generico', 'No disponible')}")
    print(f"Uso Principal: {datos_medicamento.get('uso_principal', 'No disponible')}")
    
    requiere_receta = datos_medicamento.get('requiere_receta', None)
    print(f"Requiere Receta: {'Sí' if requiere_receta else 'No' if requiere_receta is not None else 'No disponible'}")

except json.JSONDecodeError:
    print("\nError: La respuesta de la API no fue un JSON válido.")
except APIError as e:
    print(f"\nOcurrió un error con la API de Anthropic: {e}")
except Exception as e:
    print(f"\nOcurrió un error inesperado: {e}")