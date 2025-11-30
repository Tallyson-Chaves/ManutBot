# mineracao-preditiva/data/generate_data.py (Versão Corrigida)

import pandas as pd
import numpy as np
from faker import Faker
import psycopg2
from datetime import datetime, timedelta
import random

# --- 1. Configurações e Conexão com o Banco de Dados ---

# Configurações do Banco de Dados (devem ser as mesmas do docker-compose.yml)
DB_CONFIG = {
    "host": "localhost",
    "database": "db_manutbot",
    "user": "user_manutbot",
    "password": "password_segura",
    "port": "5432"
}

# Lista de 30 equipamentos fictícios
ASSET_LIST = []
EQUIPMENT_TEMPLATES = [
    {"prefix": "EXC", "type": "Escavadeira Hidráulica", "cost": 5000000},
    {"prefix": "TRK", "type": "Caminhão Fora de Estrada", "cost": 3000000},
    {"prefix": "BLD", "type": "Trator de Esteira", "cost": 1500000},
]

# Gera 10 ativos de cada tipo (total de 30)
for template in EQUIPMENT_TEMPLATES:
    for i in range(1, 11):
        ASSET_LIST.append({
            "id": f"{template['prefix']}-{i:02d}",
            "type": template['type'],
            "model": f"{template['prefix']}830E", # Adiciona um modelo fictício
            "cost": template['cost']
        })

# --- 2. Funções de Geração de Dados ---

def generate_asset_data():
    """Gera dados da tabela de Ativos."""
    print("Gerando dados de Ativos...")
    assets_df = pd.DataFrame(ASSET_LIST)
    assets_df.rename(columns={'id': 'asset_id', 'type': 'asset_type', 'cost': 'replacement_cost'}, inplace=True)
    return assets_df[['asset_id', 'asset_type', 'model', 'replacement_cost']] # Seleciona colunas

def generate_maintenance_history(assets_df, num_records=1000):
    """Gera dados do Histórico de Manutenção."""
    print("Gerando Histórico de Manutenção...")
    fake = Faker('pt_BR')
    
    start_date = datetime.now() - timedelta(days=365 * 3) # 3 anos de histórico
    
    data = []
    for _ in range(num_records):
        asset_id = random.choice(assets_df['asset_id'].tolist())
        maintenance_date = fake.date_time_between(start_date=start_date, end_date="now")
        
        is_failure = random.choices([True, False], weights=[0.15, 0.85], k=1)[0]
        
        if is_failure:
            m_type = "CORRETIVA"
            description = f"Falha crítica no componente {fake.word().upper()}"
        else:
            m_type = random.choice(["PREVENTIVA", "PREDITIVA"])
            description = f"Manutenção {m_type} de rotina."
            
        data.append({
            'asset_id': asset_id,
            'maintenance_date': maintenance_date,
            'maintenance_type': m_type,
            'description': description,
            'downtime_hours': round(random.uniform(1, 48), 2)
        })
        
    return pd.DataFrame(data).sort_values(by='maintenance_date').reset_index(drop=True)

def generate_telemetry_data(assets_df, days=365):
    """Gera dados de Séries Temporais (Telemetria) para o TimescaleDB."""
    print(f"Gerando {days} dias de dados de Telemetria (Séries Temporais)...")
    
    start_time = datetime.now() - timedelta(days=days)
    end_time = datetime.now()
    
    time_range = pd.date_range(start=start_time, end=end_time, freq='H')
    
    data = []
    for asset_id in assets_df['asset_id']:
        base_vibration = random.uniform(0.5, 1.5)
        base_temp = random.uniform(50, 70)
        
        degradation_factor = np.linspace(0, 0.1, len(time_range))
        
        for i, timestamp in enumerate(time_range):
            vibration = base_vibration + np.random.normal(0, 0.1) + degradation_factor[i]
            temperature = base_temp + np.random.normal(0, 2) + degradation_factor[i] * 10
            
            hours_worked = round(i * random.uniform(0.05, 0.15), 2)
            
            data.append({
                'time': timestamp,
                'asset_id': asset_id,
                'vibration_rms': round(vibration, 3),
                'bearing_temp': round(temperature, 2),
                'hours_worked': hours_worked
            })
            
    return pd.DataFrame(data)

# --- 3. Funções de Criação de Tabela e Carga de Dados ---

def create_tables(conn):
    """Cria as tabelas no PostgreSQL, incluindo a Hypertable do TimescaleDB."""
    print("Criando tabelas...")
    cur = conn.cursor()
    
    # Tabela de Ativos
    cur.execute("""
        CREATE TABLE IF NOT EXISTS assets (
            asset_id VARCHAR(50) PRIMARY KEY,
            asset_type VARCHAR(100) NOT NULL,
            model VARCHAR(100) NOT NULL,
            replacement_cost NUMERIC NOT NULL
        );
    """)
    
    # Tabela de Histórico de Manutenção
    cur.execute("""
        CREATE TABLE IF NOT EXISTS maintenance_history (
            id SERIAL PRIMARY KEY,
            asset_id VARCHAR(50) REFERENCES assets(asset_id),
            maintenance_date TIMESTAMP WITHOUT TIME ZONE NOT NULL,
            maintenance_type VARCHAR(50) NOT NULL,
            description TEXT,
            downtime_hours NUMERIC
        );
    """)
    
    # Tabela de Telemetria (Séries Temporais)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS telemetry (
            time TIMESTAMP WITHOUT TIME ZONE NOT NULL,
            asset_id VARCHAR(50) REFERENCES assets(asset_id),
            vibration_rms NUMERIC,
            bearing_temp NUMERIC,
            hours_worked NUMERIC
        );
    """)
    
    # Converte a tabela de telemetria em uma TimescaleDB Hypertable
    cur.execute("SELECT create_hypertable('telemetry', 'time', if_not_exists => TRUE);")
    
    conn.commit()
    print("Tabelas criadas com sucesso.")

def insert_data(conn, df, table_name):
    """Insere dados de um DataFrame em uma tabela."""
    print(f"Inserindo {len(df)} registros na tabela {table_name}...")
    cur = conn.cursor()
    
    cols = ','.join(list(df.columns))
    placeholders = ','.join(['%s'] * len(df.columns))
    
    sql = f"INSERT INTO {table_name} ({cols}) VALUES ({placeholders})"
    
    data_to_insert = [tuple(row) for row in df.values]
    cur.executemany(sql, data_to_insert)
    
    conn.commit()
    print(f"Dados inseridos em {table_name} com sucesso.")

# --- 4. Função Principal ---

def main():
    # 1. Geração dos DataFrames
    assets_df = generate_asset_data()
    maintenance_df = generate_maintenance_history(assets_df)
    telemetry_df = generate_telemetry_data(assets_df)

    # 2. Conexão com o Banco de Dados
    conn = None
    try:
        print("Tentando conectar ao banco de dados...")
        conn = psycopg2.connect(**DB_CONFIG)
        print("Conexão bem-sucedida.")

        # 3. Criação das Tabelas
        create_tables(conn)

        # 4. Inserção dos Dados
        insert_data(conn, assets_df, 'assets')
        insert_data(conn, maintenance_df, 'maintenance_history')
        insert_data(conn, telemetry_df, 'telemetry')

    except Exception as e:
        print(f"Erro durante a execução: {e}")
        print("Certifique-se de que o contêiner do Docker Compose (passo 4.1.2) está rodando.")
    finally:
        if conn:
            conn.close()
            print("Conexão com o banco de dados fechada.")

if __name__ == "__main__":
    main()
