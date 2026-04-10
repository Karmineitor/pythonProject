from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import IlustresModel
from .forms import IlustresForm
from rest_framework import viewsets
from .serializer import IlustresSerializer


def index(request):
    """Renderiza la página principal de Personajes Ilustres.

    Recupera todos los personajes de la base de datos y los pasa
    al template famosos.html bajo la clave 'IlustresModel'.
    """
    ilustresModel = IlustresModel.objects.all()
    return render(request, "ilustres/famosos.html", {"IlustresModel": ilustresModel})


@login_required
def agregar(request):
    """Muestra el formulario para agregar un nuevo personaje ilustre.

    Solo accesible para usuarios autenticados. Redirige al login si no hay sesión.
    """
    if request.method == 'POST':
        form = IlustresForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('ilustres:index')
    else:
        form = IlustresForm()
    return render(request, 'ilustres/agregar.html', {'form': form})


class IlustresViewSet(viewsets.ModelViewSet):
    """API REST para gestionar Personajes Ilustres.

    Provee operaciones CRUD completas sobre IlustresModel.

    Endpoints (bajo /ilustres/api/ilustres/):
        GET    /          — Lista todos los personajes
        POST   /          — Crea un nuevo personaje
        GET    /{id}/     — Obtiene un personaje por ID
        PUT    /{id}/     — Reemplaza un personaje por ID
        PATCH  /{id}/     — Actualiza campos de un personaje por ID
        DELETE /{id}/     — Elimina un personaje por ID

    Campos del modelo:
        src_image (str)                — URL de la imagen del personaje
        nombre_completo_iluste (str)   — Nombre completo
        descripcion_ilustre (str)      — Descripción o biografía breve
    """
    queryset = IlustresModel.objects.all()
    serializer_class = IlustresSerializer