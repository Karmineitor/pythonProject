from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from .models import IlustresModel
from .forms import IlustresForm
from rest_framework import viewsets, permissions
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
            with transaction.atomic():
                profile.tokens -= 1
                profile.save()
                form.save()
            return redirect('ilustres:index')
    else:
        form = IlustresForm()
    return render(request, 'ilustres/agregar.html', {'form': form})


class IlustresViewSet(viewsets.ModelViewSet):
    queryset = IlustresModel.objects.all()
    serializer_class = IlustresSerializer
    permission_classes = [permissions.IsAuthenticated]