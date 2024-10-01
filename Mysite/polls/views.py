from django.shortcuts import render, HttpResponse
from .models import Question


def index(request):
    question = Question.objects.all()
    return render(request, "polls.html", {"Question": question})