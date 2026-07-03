from django.shortcuts import render

from .services import buscar_vacantes


def vacantes(request):
    query = request.GET.get('q', '')
    resultados = buscar_vacantes(query)
    return render(request, 'vacantes/vacantes.html', {
        'query': query,
        'vacantes': resultados,
        'error_api': resultados is None,
    })
