# backend/mineracao_api/urls.py

from django.contrib import admin
from django.urls import path, include
from rest_framework import routers
from core import views

# Cria um roteador para registrar os ViewSets
router = routers.DefaultRouter()
router.register(r'assets', views.AssetViewSet)
router.register(r'maintenance', views.MaintenanceHistoryViewSet)
router.register(r'telemetry', views.TelemetryViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    # Inclui as rotas da API geradas pelo roteador
    path('api/v1/', include(router.urls)),
]
# backend/mineracao_api/urls.py (Adicionar no final da lista urlpatterns)

from django.urls import path, include
from core import views # Certifique-se de que views está importado

# ... (router.register lines)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include(router.urls)),
    
    # NOVO ENDPOINT DE PREVISÃO
    path('api/v1/predict/<str:asset_id>/', views.prediction_view, name='predict_failure'),
]
