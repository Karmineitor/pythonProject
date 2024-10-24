from django.contrib import admin

from .models import Question
from .models import Choice

# Register your models here.
admin.site.register(Question)
#add Choice model to the admin site
admin.site.register(Choice)