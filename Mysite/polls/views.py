from django.shortcuts import render, HttpResponse
from .models import Question
from .models import Choice


def index(request):
    question = Question.objects.all()
    choices = Choice.objects.all()
    return render(request, "polls/polls.html", {"Question": question, "Choices": choices})