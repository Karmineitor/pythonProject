from django.shortcuts import render
from ilustres.models import IlustresModel

def home(request):
    ilustresModel = IlustresModel.objects.all()
    return render(request, "home/home.html", {"IlustresModel": ilustresModel})