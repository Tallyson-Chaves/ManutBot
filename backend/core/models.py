# backend/core/models.py (Ajuste Final e Definitivo)

from django.db import models

# ----------------------------------------------------------------------
# 1. Modelo para Ativos (Asset) - Sem alterações, está correto
# ----------------------------------------------------------------------
class Asset(models.Model):
    asset_id = models.CharField(primary_key=True, max_length=50)
    asset_type = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    replacement_cost = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        managed = False
        db_table = 'assets'
        
    def __str__(self):
        return self.asset_id

# ----------------------------------------------------------------------
# 2. Modelo para Histórico de Manutenção (MaintenanceHistory) - Sem alterações, está correto
# ----------------------------------------------------------------------
class MaintenanceHistory(models.Model):
    # Django irá inferir o 'id' como PK
    asset = models.ForeignKey(Asset, models.DO_NOTHING, db_column='asset_id')
    maintenance_date = models.DateTimeField()
    maintenance_type = models.CharField(max_length=50)
    description = models.TextField(null=True, blank=True)
    downtime_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'maintenance_history'
        ordering = ['-maintenance_date']


# ----------------------------------------------------------------------
# 3. Modelo para Telemetria (Telemetry) - Mapeamento para a nova coluna 'id'
# ----------------------------------------------------------------------
class Telemetry(models.Model):
    # Mapeia a nova coluna 'id' como a chave primária
    id = models.IntegerField(primary_key=True) 
    
    # Campos reais do banco de dados
    time = models.DateTimeField() 
    asset = models.ForeignKey('Asset', models.DO_NOTHING, db_column='asset_id')
    vibration_rms = models.DecimalField(max_digits=10, decimal_places=3, blank=True, null=True)
    bearing_temp = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    hours_worked = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    class Meta:
        # managed=False é mantido para evitar que o Django tente alterar o esquema
        managed = False
        db_table = 'telemetry'
        verbose_name = 'Telemetria'
        verbose_name_plural = 'Telemetria'
        ordering = ['time']
        # unique_together é mantido para a chave composta
        unique_together = (('time', 'asset'),) 

    def __str__(self):
        return f"Dados de Telemetria para {self.asset.asset_id} em {self.time.strftime('%Y-%m-%d %H:%M')}"