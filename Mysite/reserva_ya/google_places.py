import logging
import requests
from django.conf import settings

PLACES_BASE = "https://maps.googleapis.com/maps/api/place"
logger = logging.getLogger(__name__)


def search_places(query):
    key = getattr(settings, 'GOOGLE_PLACES_API_KEY', '')
    if not key:
        logger.warning("GOOGLE_PLACES_API_KEY no configurada — search_places retorna vacío")
        return []
    try:
        r = requests.get(
            f"{PLACES_BASE}/textsearch/json",
            params={"query": query, "key": key, "language": "es"},
            timeout=5,
        )
        data = r.json()
        status = data.get("status")
        if status != "OK":
            logger.error("Google Places textsearch status: %s — %s", status, data.get("error_message", ""))
            return []
        results = data.get("results", [])
        return [
            {
                "place_id": p["place_id"],
                "nombre": p["name"],
                "direccion": p.get("formatted_address", ""),
            }
            for p in results[:10]
        ]
    except Exception as e:
        logger.exception("Error llamando Google Places textsearch: %s", e)
        return []


def _distancia_metros(lat1, lng1, lat2, lng2):
    from math import radians, sin, cos, asin, sqrt
    lat1, lng1, lat2, lng2 = map(radians, (lat1, lng1, lat2, lng2))
    a = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lng2 - lng1) / 2) ** 2
    return 6371000 * 2 * asin(sqrt(a))


def _nearby_search(lat, lng, params_extra, max_dist=None):
    key = getattr(settings, 'GOOGLE_PLACES_API_KEY', '')
    if not key:
        logger.warning("GOOGLE_PLACES_API_KEY no configurada — nearby search retorna vacío")
        return []
    try:
        r = requests.get(
            f"{PLACES_BASE}/nearbysearch/json",
            params={
                "location": f"{lat},{lng}",
                "type": "establishment",
                "key": key,
                "language": "es",
                **params_extra,
            },
            timeout=5,
        )
        data = r.json()
        status = data.get("status")
        if status not in ("OK", "ZERO_RESULTS"):
            logger.error("Google Places nearbysearch status: %s — %s", status, data.get("error_message", ""))
            return []
        resultados = []
        for p in data.get("results", []):
            if {"locality", "political", "neighborhood", "sublocality"} & set(p.get("types", [])):
                continue
            loc = p.get("geometry", {}).get("location", {})
            try:
                distancia = _distancia_metros(lat, lng, loc["lat"], loc["lng"])
            except (KeyError, TypeError):
                continue
            if max_dist is not None and distancia > max_dist:
                continue
            resultados.append({
                "place_id": p["place_id"],
                "nombre": p["name"],
                "direccion": p.get("vicinity", ""),
                "distancia_m": round(distancia),
            })
            if len(resultados) == 12:
                break
        return resultados
    except Exception as e:
        logger.exception("Error llamando Google Places nearbysearch: %s", e)
        return []


def nearby_places(lat, lng, max_dist=500):
    """Lugares ordenados del más cercano al más lejano, hasta max_dist metros.

    rankby=distance es incompatible con radius, así que el límite se
    aplica localmente con las coordenadas de cada resultado.
    """
    return _nearby_search(lat, lng, {"rankby": "distance"}, max_dist=max_dist)


def nearby_places_prominentes(lat, lng, radius=1500):
    """Lugares cercanos ordenados por prominencia (popularidad en Google)."""
    return _nearby_search(lat, lng, {"radius": radius})


def get_place_details(place_id):
    key = getattr(settings, 'GOOGLE_PLACES_API_KEY', '')
    if not key:
        logger.warning("GOOGLE_PLACES_API_KEY no configurada — get_place_details retorna vacío")
        return {}
    try:
        r = requests.get(
            f"{PLACES_BASE}/details/json",
            params={
                "place_id": place_id,
                "fields": "name,formatted_address,formatted_phone_number,opening_hours",
                "key": key,
                "language": "es",
            },
            timeout=5,
        )
        data = r.json()
        status = data.get("status")
        if status != "OK":
            logger.error("Google Places details status: %s — %s", status, data.get("error_message", ""))
            return {}
        result = data.get("result", {})
        horario = {}
        for p in result.get("opening_hours", {}).get("periods", []):
            day = p["open"]["day"]
            iso_day = 7 if day == 0 else day
            close_time = p.get("close", {}).get("time", "2359")
            horario[str(iso_day)] = {
                "apertura": f"{p['open']['time'][:2]}:{p['open']['time'][2:]}",
                "cierre": f"{close_time[:2]}:{close_time[2:]}",
            }
        return {
            "nombre": result.get("name", ""),
            "direccion": result.get("formatted_address", ""),
            "telefono": result.get("formatted_phone_number", ""),
            "horario": horario,
        }
    except Exception as e:
        logger.exception("Error llamando Google Places details: %s", e)
        return {}
