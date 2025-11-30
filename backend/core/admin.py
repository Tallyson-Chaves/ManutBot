# backend/core/admin.py (Ajuste no TelemetryAdmin)

from django.contrib import admin
from .models import Asset, MaintenanceHistory, Telemetry

# Admin customizado para Telemetry (somente leitura)
class TelemetryAdmin(admin.ModelAdmin):
    # O campo 'id' agora existe e pode ser usado
    list_display = ('id', 'time', 'asset', 'vibration_rms', 'bearing_temp')
    
    # O @property id no modelo deve resolver o erro de link
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return True
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def get_readonly_fields(self, request, obj=None):
        return [f.name for f in self.model._meta.fields]

# Registra os modelos
admin.site.register(Asset)
admin.site.register(MaintenanceHistory)
admin.site.register(Telemetry, TelemetryAdmin)
