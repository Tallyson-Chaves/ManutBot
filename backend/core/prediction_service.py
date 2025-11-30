# backend/core/prediction_service.py

import pickle
import os
import pandas as pd
import numpy as np
from django.db import connection
from datetime import datetime, timedelta
from django.conf import settings 

# Diretório onde os modelos estão salvos (relativo ao diretório raiz do projeto)
MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'models')
#MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'models')


def load_model(model_name):
    """Carrega um modelo treinado do disco."""
    model_path = os.path.join(MODEL_DIR, model_name)
    if not os.path.exists(model_path):
        print(f"ERRO: Modelo não encontrado em {model_path}")
        return None
    with open(model_path, 'rb') as pkl:
        return pickle.load(pkl)

def fetch_latest_telemetry(asset_id, lookback_hours=72):
    """Busca os dados de telemetria mais recentes para o ativo."""
    
    # Usamos a conexão direta do Django para executar SQL puro
    with connection.cursor() as cursor:
        # Busca os últimos 'lookback_hours' de dados
        cursor.execute(f"""
            SELECT time, vibration_rms, bearing_temp, hours_worked
            FROM telemetry
            WHERE asset_id = %s
            ORDER BY time DESC
            LIMIT %s;
        """, [asset_id, lookback_hours])
        
        columns = [col[0] for col in cursor.description]
        data = cursor.fetchall()
        
    if not data:
        return None
        
    df = pd.DataFrame(data, columns=columns)
    df.set_index('time', inplace=True)
    df.sort_index(inplace=True)
    
    # Cria features de janela (Rolling Mean) - Deve ser o mesmo do treinamento
    df['vibration_rms_mean_24h'] = df['vibration_rms'].rolling(window=24).mean()
    df['bearing_temp_mean_24h'] = df['bearing_temp'].rolling(window=24).mean()
    
    # Retorna apenas a última linha (o estado atual)
    return df.iloc[-1]

def predict_failure_probability(asset_id):
    """Executa a previsão de falha para o ativo."""
    
    # 1. Carregar os modelos
    rf_model = load_model("random_forest_failure_predictor.pkl")
    # arima_model = load_model(f"arima_model_{asset_id}.pkl") # Se o ARIMA for por ativo
    
    if rf_model is None:
        return {"error": "Modelos de ML não carregados."}, 500
        
    # 2. Buscar o estado atual do ativo
    latest_data = fetch_latest_telemetry(asset_id)
    
    if latest_data is None:
        return {"error": f"Dados de telemetria não encontrados para o ativo {asset_id}."}, 404
        
    # 3. Preparar o vetor de features (Deve ser o mesmo do treinamento)
    features = ['vibration_rms', 'bearing_temp', 'hours_worked', 
                'vibration_rms_mean_24h', 'bearing_temp_mean_24h']
    
    # Cria um DataFrame de uma linha para a previsão
    X_pred = pd.DataFrame([latest_data[features].values], columns=features)
    
    # 4. Executar a previsão
    # predict_proba retorna a probabilidade para cada classe [Prob_Nao_Falha, Prob_Falha]
    probabilities = rf_model.predict_proba(X_pred)[0]
    
    # Probabilidade de falha (classe 1)
    failure_probability = round(probabilities[1] * 100, 2)
    
    # 5. Retornar o resultado
    return {
        "asset_id": asset_id,
        "prediction_time": datetime.now().isoformat(),
        "failure_probability_72h": failure_probability,
        "status": "RISCO" if failure_probability > 50 else "NORMAL"
    }, 200
