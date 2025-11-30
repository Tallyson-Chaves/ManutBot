# mineracao-preditiva/data/train_random_forest.py

import pandas as pd
import numpy as np
import psycopg2
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import pickle
import os
from datetime import timedelta 

# --- 1. Configurações ---

DB_CONFIG = {
    "host": "localhost",
    "database": "db_manutbot",
    "user": "user_manutbot",
    "password": "password_segura",
    "port": "5432"
}

MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

# --- 2. Funções de Conexão e Extração de Dados ---

def fetch_training_data():
    """Conecta ao DB e extrai dados de telemetria e histórico de manutenção."""
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        
        # 1. Extrair dados de Telemetria (Features)
        telemetry_sql = "SELECT time, asset_id, vibration_rms, bearing_temp, hours_worked FROM telemetry ORDER BY time;"
        telemetry_df = pd.read_sql(telemetry_sql, conn, index_col='time', parse_dates=['time'])
        
        # 2. Extrair Histórico de Falhas (Para criar a Variável Alvo)
        maintenance_sql = """
            SELECT maintenance_date, asset_id, maintenance_type
            FROM maintenance_history
            WHERE maintenance_type = 'CORRETIVA'
            ORDER BY maintenance_date;
        """
        maintenance_df = pd.read_sql(maintenance_sql, conn, parse_dates=['maintenance_date'])
        
        return telemetry_df, maintenance_df

    except Exception as e:
        print(f"Erro ao extrair dados: {e}")
        return None, None
    finally:
        if conn:
            conn.close()

# --- 3. Engenharia de Atributos e Criação da Variável Alvo ---

def create_target_variable(telemetry_df, maintenance_df, horizon_hours=72):
    """Cria a variável alvo: 'failure_in_72h'."""
    print("Iniciando Engenharia de Atributos e criação da Variável Alvo...")
    
    # Cria uma coluna 'failure_in_72h' inicializada como 0 (Não Falha)
    telemetry_df['failure_in_72h'] = 0
    
    # Itera sobre cada registro de falha corretiva
    for index, row in maintenance_df.iterrows():
        asset_id = row['asset_id']
        failure_time = row['maintenance_date']
        
        # Define o período de risco (72 horas antes da falha)
        risk_start_time = failure_time - timedelta(hours=horizon_hours)
        
        # Seleciona os registros de telemetria que caem no período de risco
        mask = (telemetry_df.index >= risk_start_time) & \
               (telemetry_df.index < failure_time) & \
               (telemetry_df['asset_id'] == asset_id)
               
        # Marca esses registros como 1 (Falha Iminente)
        telemetry_df.loc[mask, 'failure_in_72h'] = 1
        
    # Limpeza final e Feature Engineering
    telemetry_df.dropna(inplace=True)
    
    # Cria features de janela (Rolling Mean) para suavizar o ruído
    telemetry_df['vibration_rms_mean_24h'] = telemetry_df.groupby('asset_id')['vibration_rms'].transform(lambda x: x.rolling(window=24).mean())
    telemetry_df['bearing_temp_mean_24h'] = telemetry_df.groupby('asset_id')['bearing_temp'].transform(lambda x: x.rolling(window=24).mean())
    
    telemetry_df.dropna(inplace=True)
    
    # O Random Forest não lida bem com strings, então vamos usar One-Hot Encoding para asset_id
    # No entanto, para simplificar o PoC, vamos treinar apenas com as features numéricas por enquanto
    
    return telemetry_df

# --- 4. Função de Treinamento do Modelo Random Forest ---

def train_random_forest(data_df):
    """Treina o modelo Random Forest."""
    
    # Define as Features (X) e a Variável Alvo (y)
    features = ['vibration_rms', 'bearing_temp', 'hours_worked', 
                'vibration_rms_mean_24h', 'bearing_temp_mean_24h']
    target = 'failure_in_72h'
    
    X = data_df[features]
    y = data_df[target]
    
    # Divisão em treino e teste
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3, random_state=42, stratify=y)
    
    print(f"Dados de Treino: {len(X_train)} amostras. Positivos: {y_train.sum()}")
    print(f"Dados de Teste: {len(X_test)} amostras. Positivos: {y_test.sum()}")
    
    # Inicializa e treina o modelo
    # Usamos class_weight='balanced' para lidar com o desbalanceamento (poucas falhas)
    model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
    model.fit(X_train, y_train)
    
    # Avaliação
    y_pred = model.predict(X_test)
    print("\nRelatório de Classificação no Conjunto de Teste:")
    print(classification_report(y_test, y_pred))
    
    return model

# --- 5. Função Principal ---

def main():
    # 1. Extrair os dados
    telemetry_df, maintenance_df = fetch_training_data()
    
    if telemetry_df is None or maintenance_df is None:
        print("Não foi possível carregar os dados. Abortando.")
        return

    # 2. Criar a variável alvo e features
    training_data = create_target_variable(telemetry_df, maintenance_df)
    
    # 3. Treinar o modelo
    rf_model = train_random_forest(training_data)
    
    if rf_model:
        # 4. Salvar o modelo treinado
        model_filename = os.path.join(MODEL_DIR, "random_forest_failure_predictor.pkl")
        with open(model_filename, 'wb') as pkl:
            pickle.dump(rf_model, pkl)
        print(f"\nModelo Random Forest salvo em: {model_filename}")

if __name__ == "__main__":
    main()
