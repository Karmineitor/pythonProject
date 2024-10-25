from rest_framework import serializers
from .models import IlustresModel

class IlustresSerializer(serializers.ModelSerializer):
    class Meta:
        model = IlustresModel
        fields = '__all__'