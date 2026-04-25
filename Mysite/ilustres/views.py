import os
import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.core.paginator import Paginator
from django.conf import settings
from .models import IlustresModel
from .forms import IlustresForm
from rest_framework import viewsets, permissions
from .serializer import IlustresSerializer
from payments.models import UserProfile


def index(request):
    todos = IlustresModel.objects.all().order_by('-id')
    paginator = Paginator(todos, 9)
    page = request.GET.get('page', 1)
    ilustresModel = paginator.get_page(page)
    return render(request, "ilustres/famosos.html", {"IlustresModel": ilustresModel})


@login_required
def agregar(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if profile.tokens < 1:
        messages.error(request, 'No tienes tokens suficientes. Compra tokens para agregar un personaje.')
        return redirect('payments:select_package')
    if request.method == 'POST':
        form = IlustresForm(request.POST)
        image_file = request.FILES.get('image_file')
        if image_file:
            ext = os.path.splitext(image_file.name)[1].lower()
            filename = f"{uuid.uuid4().hex}{ext}"
            media_dir = os.path.join(settings.MEDIA_ROOT, 'ilustres')
            os.makedirs(media_dir, exist_ok=True)
            filepath = os.path.join(media_dir, filename)
            with open(filepath, 'wb+') as f:
                for chunk in image_file.chunks():
                    f.write(chunk)
            form.data = form.data.copy()
            form.data['src_image'] = f"{settings.MEDIA_URL}ilustres/{filename}"
            form = IlustresForm(form.data)
        if form.is_valid():
            with transaction.atomic():
                profile.tokens -= 1
                profile.save()
                personaje = form.save(commit=False)
                personaje.usuario = request.user
                personaje.save()
            return redirect('ilustres:index')
    else:
        form = IlustresForm()
    return render(request, 'ilustres/agregar.html', {'form': form})


@login_required
def editar(request, pk):
    personaje = get_object_or_404(IlustresModel, pk=pk)
    if personaje.usuario != request.user:
        messages.error(request, 'No tienes permiso para editar este personaje.')
        return redirect('ilustres:index')
    if request.method == 'POST':
        form = IlustresForm(request.POST, instance=personaje)
        if form.is_valid():
            form.save()
            return redirect('ilustres:index')
    else:
        form = IlustresForm(instance=personaje)
    return render(request, 'ilustres/agregar.html', {'form': form, 'editando': True})


@login_required
def eliminar(request, pk):
    personaje = get_object_or_404(IlustresModel, pk=pk)
    if personaje.usuario != request.user:
        messages.error(request, 'No tienes permiso para eliminar este personaje.')
        return redirect('ilustres:index')
    if request.method == 'POST':
        personaje.delete()
        messages.success(request, 'Personaje eliminado correctamente.')
        return redirect('ilustres:index')
    return render(request, 'ilustres/confirmar_eliminar.html', {'personaje': personaje})


class IlustresViewSet(viewsets.ModelViewSet):
    queryset = IlustresModel.objects.all()
    serializer_class = IlustresSerializer
    permission_classes = [permissions.IsAuthenticated]