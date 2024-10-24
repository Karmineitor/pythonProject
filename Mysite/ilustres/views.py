from django.shortcuts import render
from .models import IlustresModel


# Create your views here.
def index(request):
    ilustresModel = IlustresModel.objects.all();
    return render(request, "famosos.html", {"IlustresModel": ilustresModel})
