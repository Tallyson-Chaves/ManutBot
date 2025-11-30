from django.shortcuts import render

# Create your views here.
# backend/core/views.py

from rest_framework import viewsets
from django_filters.rest_framework import DjangoFilterBackend # Importe o backend de filtro
from .models import Asset, MaintenanceHistory, Telemetry
from .serializers import AssetSerializer, MaintenanceHistorySerializer, TelemetrySerializer

# ViewSet para Ativos
class AssetViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint que permite que os ativos sejam visualizados.
    Usamos ReadOnlyModelViewSet pois o frontend apenas consumirá a lista de ativos.
    """
    queryset = Asset.objects.all()
    serializer_class = AssetSerializer

# ViewSet para Histórico de Manutenção
class MaintenanceHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint que permite que o histórico de manutenção seja visualizado.
    """
    queryset = MaintenanceHistory.objects.all()
    serializer_class = MaintenanceHistorySerializer

    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['asset'] # Permite filtrar pelo campo 'asset' (que é a FK para asset_id)


# ViewSet para Telemetria (Simulação de Ingestão/Consulta)
class TelemetryViewSet(viewsets.ReadOnlyModelViewSet):
    """
    API endpoint que permite que os dados de telemetria sejam visualizados.
    No futuro, este ViewSet pode ser estendido para permitir a ingestão de novos dados.
    """
    queryset = Telemetry.objects.all()
    serializer_class = TelemetrySerializer

    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['asset'] # Permite filtrar pelo campo 'asset' (que é a FK para asset_id)
# backend/core/views.py (Adicionar no final do arquivo)

from rest_framework.decorators import api_view
from rest_framework.response import Response
from .prediction_service import predict_failure_probability

@api_view(['GET'])
def prediction_view(request, asset_id):
    """
    Endpoint para obter a probabilidade de falha de um ativo.
    """
    result, status_code = predict_failure_probability(asset_id)
    return Response(result, status=status_code)
