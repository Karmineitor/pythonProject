"""Cliente de la API pública de Jobicy (https://jobicy.com/jobs-rss-feed).

Endpoint: https://jobicy.com/api/v2/remote-jobs — no requiere API key.
Los resultados se cachean 15 minutos por término de búsqueda para no
saturar la API.
"""
import logging
from datetime import datetime

import requests
from django.core.cache import cache

logger = logging.getLogger(__name__)

JOBICY_URL = 'https://jobicy.com/api/v2/remote-jobs'
CACHE_TTL = 60 * 15
LIMITE_RESULTADOS = 50

TIPOS_EMPLEO = {
    'full-time': 'Tiempo completo',
    'part-time': 'Medio tiempo',
    'contract': 'Contrato',
    'freelance': 'Freelance',
    'internship': 'Prácticas',
    'temporary': 'Temporal',
}


def buscar_vacantes(query=''):
    """Devuelve una lista de vacantes remotas de desarrollo de software.

    Retorna None si la API no está disponible (para distinguirlo de una
    búsqueda sin resultados).
    """
    query = query.strip()
    cache_key = f'vacantes:{query.lower()}'
    vacantes = cache.get(cache_key)
    if vacantes is not None:
        return vacantes

    params = {'industry': 'dev', 'count': LIMITE_RESULTADOS}
    if query:
        params['tag'] = query

    try:
        respuesta = requests.get(JOBICY_URL, params=params, timeout=10)
        # Jobicy responde 404 cuando la búsqueda no tiene resultados
        if respuesta.status_code == 404:
            datos = []
        else:
            respuesta.raise_for_status()
            datos = respuesta.json().get('jobs', [])
    except (requests.RequestException, ValueError):
        logger.exception('Error consultando la API de Jobicy')
        return None

    vacantes = [_parsear_vacante(v) for v in datos]
    cache.set(cache_key, vacantes, CACHE_TTL)
    return vacantes


def _parsear_vacante(datos):
    return {
        'titulo': datos.get('jobTitle', ''),
        'empresa': datos.get('companyName', ''),
        'logo': datos.get('companyLogo', ''),
        'ubicacion': datos.get('jobGeo', ''),
        'tipo': ', '.join(_traducir_tipo(t) for t in datos.get('jobType') or []),
        'nivel': datos.get('jobLevel', ''),
        'salario': _formatear_salario(datos),
        'fecha': _parsear_fecha(datos.get('pubDate', '')),
        'url': datos.get('url', ''),
        'resumen': datos.get('jobExcerpt', ''),
        'etiquetas': (datos.get('jobIndustry') or [])[:6],
    }


def _traducir_tipo(valor):
    return TIPOS_EMPLEO.get(str(valor).lower(), valor)


def _formatear_salario(datos):
    minimo = datos.get('annualSalaryMin')
    maximo = datos.get('annualSalaryMax')
    moneda = datos.get('salaryCurrency') or ''
    try:
        if minimo and maximo:
            return f'{int(minimo):,} – {int(maximo):,} {moneda}/año'.strip()
        if minimo:
            return f'desde {int(minimo):,} {moneda}/año'.strip()
    except (ValueError, TypeError):
        pass
    return ''


def _parsear_fecha(valor):
    try:
        return datetime.fromisoformat(valor).date()
    except (ValueError, TypeError):
        return None
