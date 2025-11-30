# manutbot/data/train_arima.py

import pandas as pd
import numpy as np
import psycopg2
from statsmodels.tsa.arima.model import ARIMA
import pickle
import os

# --- 1. Configurações ---

DB_CONFIG = {
    "host": "localhost",
    "database": "db_manutbot",
    "user": "user_manutbot",
    "password": "password_segura",
    "port": "5432"
}

# Diretório para salvar os modelos treinados
MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

# Ativo de exemplo para treinamento (use um dos IDs gerados no 4.1.3)
TARGET_ASSET_ID = "EXC-01" 

# --- 2. Funções de Conexão e Extração de Dados ---

def fetch_telemetry_data(asset_id):
    """Conecta ao DB e extrai a série temporal de horas trabalhadas."""
    print(f"Extraindo dados de horas trabalhadas para o ativo: {asset_id}")
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        
        # Consulta SQL para extrair 'time' e 'hours_worked'
        sql = f"""
            SELECT time, hours_worked
            FROM telemetry
            WHERE asset_id = '{asset_id}'
            ORDER BY time;
        """
        
        df = pd.read_sql(sql, conn, index_col='time', parse_dates=['time'])
        
        # Pré-processamento: Garante que a série temporal é numérica e remove NaNs
        df['hours_worked'] = pd.to_numeric(df['hours_worked'], errors='coerce')
        df.dropna(inplace=True)
        
        # O ARIMA requer uma série temporal com frequência definida
        df = df.asfreq('H') # Define a frequência como horária (H)
        df['hours_worked'].fillna(method='ffill', inplace=True) # Preenche NaNs com o valor anterior
        
        print(f"Dados extraídos: {len(df)} registros.")
        return df['hours_worked']

    except Exception as e:
        print(f"Erro ao extrair dados: {e}")
        return None
    finally:
        if conn:
            conn.close()

# --- 3. Função de Treinamento do Modelo ARIMA ---

def train_arima_model(series, order=(5, 1, 0)):
    """Treina o modelo ARIMA com a ordem especificada."""
    print(f"Iniciando treinamento do modelo ARIMA com ordem {order}...")
    
    # O ARIMA é sensível a dados estacionários. O 'd' (diferenciação) em (p, d, q)
    # é 1 para séries não estacionárias como 'hours_worked' acumuladas.
    try:
        model = ARIMA(series, order=order)
        model_fit = model.fit()
        print("Treinamento concluído com sucesso.")
        return model_fit
    except Exception as e:
        print(f"Erro durante o treinamento do ARIMA: {e}")
        return None

# --- 4. Função Principal ---

def main():
    # 1. Extrair os dados
    series = fetch_telemetry_data(TARGET_ASSET_ID)
    
    if series is None or series.empty:
        print("Não foi possível carregar os dados. Abortando.")
        return

    # 2. Treinar o modelo
    # Ordem (p, d, q) - Exemplo: (5, 1, 0)
    # p=5 (termos autorregressivos), d=1 (diferenciação para estacionaridade), q=0 (termos de média móvel)
    arima_model = train_arima_model(series, order=(5, 1, 0))
    
    if arima_model:
        # 3. Salvar o modelo treinado
        model_filename = os.path.join(MODEL_DIR, f"arima_model_{TARGET_ASSET_ID}.pkl")
        with open(model_filename, 'wb') as pkl:
            pickle.dump(arima_model, pkl)
        print(f"Modelo ARIMA salvo em: {model_filename}")

if __name__ == "__main__":
    main()
