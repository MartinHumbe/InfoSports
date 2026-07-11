import os
import requests
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Cargar variables secretas
load_dotenv()

app = FastAPI(title="GOALCOMMAND API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuración API-Football
API_KEY_FOOTBALL = os.getenv("API_FOOTBALL_KEY")
HEADERS_FOOTBALL = {"x-apisports-key": API_KEY_FOOTBALL}
BASE_URL_FOOTBALL = "https://v3.football.api-sports.io"

# Configuración directa API REST Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"

@app.get("/api/partido-en-vivo/{id_partido}")
def obtener_y_analizar_partido(id_partido: int):
    # 1. Obtener datos reales de API-Football
    url_football = f"{BASE_URL_FOOTBALL}/fixtures?id={id_partido}"
    respuesta_fb = requests.get(url_football, headers=HEADERS_FOOTBALL)
    datos = respuesta_fb.json()
    
    if not datos.get("response"):
        return {"error": "Partido no encontrado"}
    
    partido = datos["response"][0]
    
    resultado_limpio = {
        "liga": partido["league"]["name"],
        "equipo_local": partido["teams"]["home"]["name"],
        "equipo_visitante": partido["teams"]["away"]["name"],
        "goles_local": partido["goals"]["home"],
        "goles_visitante": partido["goals"]["away"],
        "estado": partido["fixture"]["status"]["short"],
        "minuto": partido["fixture"]["status"]["elapsed"]
    }
    
    # 2. Enviar los datos a la IA mediante POST request puro
    prompt = f"""
    Eres un analista experto en datos deportivos. Analiza este partido actual:
    {resultado_limpio['equipo_local']} ({resultado_limpio['goles_local']}) vs {resultado_limpio['equipo_visitante']} ({resultado_limpio['goles_visitante']}).
    Minuto: {resultado_limpio['minuto']}. Liga: {resultado_limpio['liga']}.
    
    Dame una breve recomendación de 2 líneas sobre qué esperar en el resto del partido para una estrategia de apuestas (parley). 
    No uses formato markdown, solo texto plano.
    """
    
    payload_gemini = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    headers_gemini = {"Content-Type": "application/json"}
    
    try:
        respuesta_gemini = requests.post(GEMINI_URL, json=payload_gemini, headers=headers_gemini)
        datos_ia = respuesta_gemini.json()
        texto_ia = datos_ia["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        texto_ia = "Análisis IA no disponible temporalmente."
    
    # 3. Empaquetar todo y enviarlo al Frontend
    return {
        "datos_partido": resultado_limpio,
        "analisis_ia": texto_ia
    }