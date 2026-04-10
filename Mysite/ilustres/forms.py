from django import forms
from .models import IlustresModel


class IlustresForm(forms.ModelForm):
    class Meta:
        model = IlustresModel
        fields = ['src_image', 'nombre_completo_iluste', 'descripcion_ilustre']
