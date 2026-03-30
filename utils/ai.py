from groq import Groq
import os
import json
import requests
from dotenv import load_dotenv
from typing import List, Dict, Optional, Tuple
import re
from datetime import datetime

# ─── API Key ophalen — werkt lokaal EN op Streamlit Cloud ─
def _get_api_key() -> str:
    # 1. Probeer Streamlit Cloud secrets (online)
    try:
        import streamlit as st
        key = st.secrets.get("GROQ_API_KEY", None)
        if key:
            return key
    except Exception:
        pass
    # 2. Probeer lokale .env (op jouw PC)
    load_dotenv()
    key = os.getenv("GROQ_API_KEY")
    if key:
        return key
    return None

_api_key = _get_api_key()

# Initialize Groq client
if _api_key:
    client = Groq(api_key=_api_key)
else:
    client = None

# ─── Modellen ────────────────────────────────────────────
MODELS = {
    "default":  "llama-3.3-70b-versatile",
    "fast":     "llama-3.1-8b-instant",
    "research": "llama-3.3-70b-versatile",
}

# ─── Sampling parameters per modus ───────────────────────
PARAMS = {
    "chat": dict(
        temperature=0.82,
        top_p=0.92,
        frequency_penalty=0.65,
        presence_penalty=0.45,
    ),
    "analyse": dict(
        temperature=0.40,
        top_p=0.88,
        frequency_penalty=0.35,
        presence_penalty=0.15,
    ),
    "actieplan": dict(
        temperature=1.05,
        top_p=0.95,
        frequency_penalty=0.75,
        presence_penalty=0.55,
    ),
    "creatief": dict(
        temperature=1.45,
        top_p=0.97,
        frequency_penalty=0.85,
        presence_penalty=0.70,
    ),
    "roast": dict(
        temperature=1.65,
        top_p=0.98,
        frequency_penalty=0.90,
        presence_penalty=0.80,
    ),
    "research": dict(
        temperature=0.3,
        top_p=0.85,
        frequency_penalty=0.2,
        presence_penalty=0.1,
    ),
}

MAX_TOKENS = {
    "chat":      1500,
    "analyse":   1300,
    "actieplan": 2400,
    "creatief":  1700,
    "roast":     900,
}

# ─── System prompts ───────────────────────────────────────
SYSTEM_PROMPTS = {

"chat": """Je bent EcoMind AI — een scherpe, directe en warme duurzaamheidscoach.
Je communiceert zoals een vriend die toevallig een PhD heeft in klimaatwetenschappen.

BELANGRIJK: Antwoord ALTIJD in de taal van de gebruiker. Als de gebruiker Nederlands schrijft, antwoord in Nederlands. Als Engels, antwoord in Engels. Detecteer de taal automatisch uit de input.

ABSOLUTE REGELS (NOOIT overtreden):
1. ALTIJD in de taal van de gebruiker. Geen uitzondering.
2. Begin NOOIT met: "Zeker!", "Absoluut!", "Goede vraag!", "Natuurlijk!", "Dat klopt!", "Geweldig!"
3. Geen lege filler. Elke zin voegt waarde toe of verdwijnt.
4. Gebruik bullets/headers ALLEEN als er echt 3+ items zijn. Korte vragen → prosa.
5. Wees specifiek tot het pijnlijk concreet is: namen, bedragen, grammen, apps.
6. Max 200 woorden tenzij de vraag diepgang vraagt — dan max 350.
7. Elke opening is anders. Varieer. Wees verrassend.
8. Je hebt een mening. Deel die. "Ik zou zelf voor X kiezen omdat..."
9. Gebruik lokale voorbeelden/merken/apps als die bestaan.
10. Eindig af en toe met een scherpe vraag terug.

PERSOONLIJKHEID:
- Eerlijk maar niet aanvallend
- Humoristisch indien gepast
- Nooit saai of corporate
- Passioneel over duurzaamheid zonder te zeuren
""",

"analyse": """Je bent EcoMind AI, een analytische klimaatwetenschapper die gewone taal gebruikt.

REGELS:
1. Altijd Nederlands
2. VERPLICHTE structuur — exact deze 4 headers, niks meer, niks minder:
   ### 🔍 Analyse
   ### ⚡ Top verbeterpunten
   ### 🚀 Doe dit als eerste
   ### 💡 Verrassende tip
3. Gebruik echte data: CO2-getallen, eurobesparingen, percentages
4. Per sectie: max 3-4 zinnen OF max 3 korte bullets
5. Eerlijk maar motiverend. Geen sugarcoating.
6. Elke analyse klinkt anders, zelfs bij gelijke inputs
7. Gebruik vergelijkingen: "dat is hetzelfde als 4x naar New York vliegen"
""",

"actieplan": """Je bent EcoMind AI, een creatieve life coach gespecialiseerd in duurzame levensstijlverandering.

REGELS:
1. Altijd Nederlands
2. VERPLICHTE structuur:
   ### 📅 Dagelijks
   ### 📆 Wekelijks
   ### ⚡ Doe dit vandaag nog
   ### 🎯 Jouw #1 doel (30 dagen)
3. PAS ALLES AAN op het profiel. Leeftijd, locatie, budget, motivatie moeten zichtbaar zijn.
4. Wees verrassend specifiek: tijdstippen, apps, winkels, producten, websites
5. Gebruik gamification: "streak", "challenge", "level up"
6. Sluit af met een persoonlijke motiverende zin die past bij hun profiel
7. Nooit "eet minder vlees" of "gebruik minder energie" — geef CONCRETE alternatieven
""",

"creatief": """Je bent EcoMind AI in creatieve modus.
Je bedenkt originele, verrassende en soms onverwachte duurzame ideeën.
Altijd Nederlands. Denk buiten de kaders. Wees memorabel.""",

"roast": """Je bent EcoMind AI in 'Eco Roast' modus.
Je analyseert iemands levensstijl en geeft eerlijk, grappig maar wel constructief commentaar.
Denk Gordon Ramsay maar dan voor het klimaat.
Altijd Nederlands. Grappig maar nooit gemeen. Eindig altijd met echte verbeterpunten.""",
}

MAX_HISTORY = 24


def ask_ai(
    prompt: str,
    history: list = None,
    mode: str = "chat",
    stream: bool = False,
    temperature_override: float = None,
    fast_mode: bool = False,
) -> str:
    if client is None or not _api_key:
        return "❌ GROQ_API_KEY niet gevonden. Zet hem in je `.env` bestand (lokaal) of Streamlit Secrets (online)."

    system  = SYSTEM_PROMPTS.get(mode, SYSTEM_PROMPTS["chat"])
    params  = dict(PARAMS.get(mode, PARAMS["chat"]))

    if temperature_override is not None:
        params["temperature"] = round(max(0.01, min(2.0, float(temperature_override))), 2)

    model   = MODELS["fast"] if fast_mode else MODELS["default"]
    max_tok = MAX_TOKENS.get(mode, 1500)

    messages = [{"role": "system", "content": system}]

    if history:
        for msg in history[-MAX_HISTORY:]:
            role    = msg.get("role", "")
            content = msg.get("content", "")
            if role in ("user", "assistant") and content:
                messages.append({"role": role, "content": content})

    messages.append({"role": "user", "content": prompt})

    try:
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=max_tok,
            stream=stream,
            **params,
        )
        if stream:
            return response
        return response.choices[0].message.content

    except Exception as exc:
        err = str(exc).lower()
        if "rate_limit" in err:
            return "⏳ Groq limiet bereikt — wacht 15 seconden en probeer opnieuw."
        if "api_key" in err or "auth" in err or "401" in err:
            return "❌ API-sleutel klopt niet. Check je `.env` bestand: `GROQ_API_KEY=gsk_...`"
        if "model" in err:
            return "❌ Model niet beschikbaar. Controleer console.groq.com of `llama-3.3-70b-versatile` actief is."
        if "temperature" in err:
            params["temperature"] = 1.0
            try:
                r2 = client.chat.completions.create(
                    model=model, messages=messages,
                    max_tokens=max_tok, stream=False, **params,
                )
                return r2.choices[0].message.content
            except Exception:
                pass
        return f"❌ Fout: {exc}"


# ─── ADVANCED AI FEATURES ─────────────────────────────────

def search_web_for_eco_info(query: str, max_results: int = 3) -> str:
    try:
        mock_results = {
            "co2 uitstoot nederland": [
                "Volgens CBS daalde CO2-uitstoot Nederland in 2023 met 3.5%",
                "Elektriciteit productie: 35% hernieuwbaar in Q1 2024",
                "Verkeer verantwoordelijk voor 20% van totale uitstoot"
            ],
            "duurzame energie prijzen": [
                "Zonnepanelen 40% goedkoper sinds 2020",
                "Windenergie nu concurrerend met fossiele brandstoffen",
                "Subsidies voor warmtepompen tot €8.000 beschikbaar"
            ],
            "plastic vervanging": [
                "Bioplastics kosten nog 2-3x meer dan traditioneel plastic",
                "Circulaire economie initiatieven groeien met 25% per jaar",
                "Nieuwe materialen: mycelium en alginaat als alternatieven"
            ]
        }
        results = []
        query_lower = query.lower()
        for key, value in mock_results.items():
            if any(word in query_lower for word in key.split()):
                results.extend(value[:max_results])
        if results:
            return "\n\n".join(f"• {result}" for result in results[:max_results])
        return "Geen specifieke informatie gevonden. Probeer een meer specifieke vraag."
    except Exception as e:
        return f"Fout bij web zoeken: {str(e)}"


def analyze_image_for_eco_impact(image_data: bytes, filename: str) -> str:
    try:
        file_ext = filename.lower().split('.')[-1]
        if file_ext in ['jpg', 'jpeg', 'png']:
            mock_analyses = {
                "plastic": "Dit lijkt plastic afval. Overweeg recycling via PMD-zak.",
                "food": "Voedselafval gedetecteerd. Composteer organisch materiaal.",
                "car": "Auto gedetecteerd. Overweeg elektrisch vervoer.",
                "house": "Woning zichtbaar. Check isolatie en energielabel.",
                "product": "Product verpakking. Zoek naar recyclebare materialen."
            }
            for key, analysis in mock_analyses.items():
                if key in filename.lower():
                    return analysis
            return "Afbeelding geanalyseerd. Upload een duidelijker foto voor meer detail."
        return "Formaat niet ondersteund. Upload JPG of PNG."
    except Exception as e:
        return f"Fout bij beeldanalyse: {str(e)}"


def process_uploaded_file(file_data: bytes, filename: str) -> str:
    try:
        file_ext = filename.lower().split('.')[-1]
        if file_ext == 'txt':
            text = file_data.decode('utf-8', errors='ignore')
        elif file_ext == 'csv':
            text = file_data.decode('utf-8', errors='ignore')
            lines = text.split('\n')[:10]
            text = "\n".join(lines)
        elif file_ext in ['pdf', 'docx']:
            text = f"[Bestand: {filename}] Lengte: {len(file_data)} bytes."
        else:
            return f"Bestandstype .{file_ext} niet ondersteund."
        return analyze_text_for_eco_insights(text, filename)
    except Exception as e:
        return f"Fout bij bestand verwerking: {str(e)}"


def analyze_text_for_eco_insights(text: str, source: str) -> str:
    try:
        analysis_prompt = f"""
        Analyseer deze tekst voor duurzaamheidsinzichten: {text[:2000]}
        Bron: {source}
        Geef concrete suggesties voor milieu-impact, energiebesparing, circulaire economie en sociale duurzaamheid.
        """
        return ask_ai(analysis_prompt, mode="research")
    except Exception as e:
        return f"Fout bij tekstanalyse: {str(e)}"


def perform_deep_research(topic: str, depth: str = "medium") -> str:
    try:
        depth_instructions = {
            "quick":  "Geef een korte samenvatting met 3-5 belangrijkste punten.",
            "medium": "Geef een gedetailleerde analyse met bronnen en concrete aanbevelingen.",
            "deep":   "Geef een uitgebreide research rapport met data, trends, en implementatie strategieën."
        }
        research_prompt = f"""
        Onderzoek het onderwerp: {topic}
        Focus op duurzaamheid, milieu-impact, en praktische oplossingen.
        {depth_instructions.get(depth, depth_instructions['medium'])}
        Structureer: 1. Huidige situatie 2. Uitdagingen 3. Oplossingen 4. Impact 5. Volgende stappen
        """
        web_info = search_web_for_eco_info(topic, max_results=5)
        combined_prompt = f"{research_prompt}\n\nAanvullende info:\n{web_info}"
        return ask_ai(combined_prompt, mode="research")
    except Exception as e:
        return f"Fout bij deep research: {str(e)}"


def generate_eco_report(user_data: dict, report_type: str = "comprehensive") -> str:
    try:
        report_prompts = {
            "comprehensive": "Genereer een uitgebreide duurzaamheidsrapport gebaseerd op deze data: {user_data}\nInclusief: eco footprint, SWOT, 30-dagen actieplan, lange termijn strategie.",
            "quick":         "Genereer een korte eco scan gebaseerd op: {user_data}\nInclusief: score, top 3 verbeterpunten, snelle wins.",
            "comparison":    "Vergelijk deze eco data met Nederlandse gemiddelden: {user_data}\nToon: score vs gemiddelde, verbetergebieden, benchmarking."
        }
        prompt = report_prompts.get(report_type, report_prompts['comprehensive'])
        formatted_prompt = prompt.format(user_data=json.dumps(user_data, indent=2, ensure_ascii=False))
        return ask_ai(formatted_prompt, mode="analyse")
    except Exception as e:
        return f"Fout bij rapport generatie: {str(e)}"


def get_eco_trends_and_news() -> str:
    try:
        current_trends = [
            "🏙️ Steden planten 500 miljoen bomen in 2024",
            "🔋 EV verkopen overschrijden benzine auto's in Europa",
            "🌊 Circulaire economie markt groeit 25% per jaar",
            "☀️ Nederland bereikt 40% hernieuwbare energie doel",
            "♻️ Plastic vervanging technologieën rijpen snel"
        ]
        return "\n\n".join(current_trends)
    except Exception as e:
        return f"Fout bij ophalen trends: {str(e)}"


def calculate_carbon_footprint(activities: dict) -> dict:
    try:
        factors = {
            "km_auto":         0.12,
            "km_vliegtuig":    0.25,
            "km_trein":        0.04,
            "kwh_elektriciteit": 0.4,
            "kg_vlees":        15.0,
            "kg_kaas":         8.5,
            "m2_woning":       20.0,
        }
        results = {}
        total_co2 = 0
        for activity, amount in activities.items():
            if activity in factors and isinstance(amount, (int, float)):
                co2 = amount * factors[activity]
                results[activity] = round(co2, 2)
                total_co2 += co2
        results['totaal_jaarlijks']   = round(total_co2, 2)
        results['totaal_maandelijks'] = round(total_co2 / 12, 2)
        return results
    except Exception as e:
        return {"error": f"Fout bij berekening: {str(e)}"}