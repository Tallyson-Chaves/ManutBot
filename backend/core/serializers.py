# backend/core/serializers.py

from rest_framework import serializers
from .models import Asset, MaintenanceHistory, Telemetry

# Serializer para o modelo Asset
class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset
        # Campos que serão expostos na API
        fields = ['asset_id', 'asset_type', 'model', 'replacement_cost']

# Serializer para o modelo MaintenanceHistory
class MaintenanceHistorySerializer(serializers.ModelSerializer):
    # Usamos StringRelatedField para exibir o ID do ativo ao invés da chave primária
    asset = serializers.StringRelatedField() 
    
    class Meta:
        model = MaintenanceHistory
        fields = '__all__' # Expor todos os campos

# Serializer para o modelo Telemetry
class TelemetrySerializer(serializers.ModelSerializer):
    asset = serializers.StringRelatedField()
    
    class Meta:
        model = Telemetry
        fields = '__all__'
