from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import IlustresModel
from .forms import IlustresForm
from rest_framework import viewsets
from .serializer import IlustresSerializer
from payments.models import UserProfile


def index(request):
    ilustresModel = IlustresModel.objects.all()
    return render(request, "ilustres/famosos.html", {"IlustresModel": ilustresModel})


@login_required
def agregar(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if profile.tokens < 1:
        messages.error(request, 'No tienes tokens suficientes. Compra tokens para agregar un personaje.')
        return redirect('payments:select_package')
    if request.method == 'POST':
        form = IlustresForm(request.POST)
        if form.is_valid():
            profile.tokens -= 1
            profile.save()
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