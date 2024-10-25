from django.shortcuts import render
from .models import IlustresModel
from rest_framework import viewsets
from .serializer import IlustresSerializer


# Create your views here.
def index(request):
    ilustresModel = IlustresModel.objects.all();
    return render(request, "famosos.html", {"IlustresModel": ilustresModel})

class IlustresViewSet(viewsets.ModelViewSet):
    queryset = IlustresModel.objects.all()
    serializer_class = IlustresSerializer