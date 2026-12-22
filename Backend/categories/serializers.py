from .models import Catogeory
from rest_framework import serializers


class CatogeorySerializer(serializers.ModelSerializer):
    class Meta:
        model=Catogeory
        fields='__all__'

        