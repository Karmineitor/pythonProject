from django import forms
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError
from .models import IlustresModel


class IlustresForm(forms.ModelForm):
    class Meta:
        model = IlustresModel
        fields = ['src_image', 'nombre_completo_iluste', 'descripcion_ilustre']

    def clean_src_image(self):
        url = self.cleaned_data.get('src_image', '').strip()
        if not url.startswith(('http://', 'https://')):
            raise ValidationError('La URL de la imagen debe comenzar con http:// o https://')
        validator = URLValidator(schemes=['http', 'https'])
        try:
            validator(url)
        except ValidationError:
            raise ValidationError('Ingresa una URL válida.')
        return url
