#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CONFIGURACIÓN CENTRALIZADA - PIPELINE AWS OPTIMIZADO PARA CPU
===============================================================
Configuración centralizada para todos los scripts del pipeline
Optimizado para instancias AWS con mayor poder de CPU
"""

from pathlib import Path
import os
import multiprocessing

# Directorio base del proyecto
BASE_DIR = Path(__file__).parent.parent.parent.parent.parent

# Rutas de datos
DATA_DIR = BASE_DIR / "ai_retail_forecasting_2.0" / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
EXPORTS_DIR = DATA_DIR / "exports"
LOGS_DIR = BASE_DIR / "ai_retail_forecasting_2.0" / "logs"

# Crear directorios si no existen
for directory in [PROCESSED_DIR, EXPORTS_DIR, LOGS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Rutas específicas de archivos raw
RAW_VENTAS_DIR = RAW_DIR / "ventas"
RAW_INVENTORY_DIR = RAW_DIR / "Inventory"
RAW_COMPRAS_DIR = RAW_DIR / "compras"

# Rutas de archivos de inventario
INVENTORY_FILES = {
    'AVENIDA': RAW_INVENTORY_DIR / "Existencias_avenida.xlsx",
    'ORATORIO': RAW_INVENTORY_DIR / "Existencias_Oratorio.xlsx"
}

# Rutas de archivos de compras
COMPRAS_FILES = {
    'ORATORIO': RAW_COMPRAS_DIR / "RepGeneralComorat2025gral.xlsx",
    'AVENIDA': RAW_COMPRAS_DIR / "RepGeneralComaveni2025gral.xlsx"
}

# Archivos de salida procesados
OUTPUT_FILES = {
    'weekly_sales': PROCESSED_DIR / "weekly_sales_octubre_2025.csv",
    'inventario': PROCESSED_DIR / "inventario_unificado_octubre_2025.csv",
    'compras': PROCESSED_DIR / "compras_octubre_2025.csv"
}

# Configuración de ABC_XYZ
ABC_THRESHOLDS = {
    'A': 60.0,  # A hasta 60% ventas acumuladas
    'B': 80.0   # B hasta 80%, C > 80%
}

XYZ_THRESHOLDS = {
    'X': 0.5,   # X > 0.5 (estable)
    'Y': 0.4    # Y 0.4-0.5 (moderado), Z ≤ 0.4 (variable)
}

XYZ_WEIGHTS = {
    'cv_weight': 0.7,       # 70% peso para CV
    'frequency_weight': 0.3  # 30% peso para frecuencia
}

# Configuración de estrategias de reorden
ESTRATEGIAS_REORDEN = {
    'conservadora': {'factor_seguridad': 1.5, 'cobertura_dias': 21},
    'agresiva': {'factor_seguridad': 1.0, 'cobertura_dias': 7},
    'adaptativa': {'factor_seguridad': 1.2, 'cobertura_dias': 14}
}

# Configuración de predicciones - OPTIMIZADO PARA CPU POTENTE
PREDICCION_CONFIG = {
    'semanas_prediccion': 8,
    'min_semanas_historia': 26,
    'min_cantidad_total': 20,
    'min_venta_total': 100,
    'top_n_productos': 3000,  # Aumentado para aprovechar CPU potente
    'batch_size': 64,  # Tamaño de batch para entrenamiento LSTM
    'epochs': 100,  # Más épocas para mejor precisión
    'early_stopping_patience': 15
}

# Configuración de procesamiento paralelo - OPTIMIZADO PARA CPU POTENTE
PARALLEL_CONFIG = {
    'max_workers': min(multiprocessing.cpu_count() - 1, 8),  # Usar casi todos los cores
    'chunk_size': 1000,  # Tamaño de chunk para procesamiento paralelo
    'use_multiprocessing': True,  # Habilitar multiprocessing
    'num_threads': multiprocessing.cpu_count()  # Threads para pandas/numpy
}

# Configuración de logging
LOG_CONFIG = {
    'level': 'INFO',
    'format': '%(asctime)s - %(levelname)s - %(message)s',
    'file': LOGS_DIR / "pipeline_{timestamp}.log"
}

# Configuración AWS (opcional)
AWS_CONFIG = {
    's3_bucket': os.getenv('AWS_S3_BUCKET', ''),
    'region': os.getenv('AWS_REGION', 'us-east-1'),
    'use_s3': os.getenv('USE_S3', 'false').lower() == 'true',
    'instance_type': os.getenv('AWS_INSTANCE_TYPE', 't3.xlarge'),
    'enable_gpu': False  # Usar CPU optimizado
}

# Configuración de tiendas
TIENDAS = ['AVENIDA', 'ORATORIO']

# Configuración de columnas esperadas
COLUMNS_WEEKLY_SALES = [
    'codigo_articulo', 'descripcion', 'tienda', 'week_start',
    'cantidad', 'total_venta', 'total_compra', 'departamento'
]

COLUMNS_INVENTARIO = [
    'codigo_articulo', 'descripcion', 'existencias_avenida',
    'existencias_oratorio', 'existencias_total'
]

COLUMNS_COMPRAS = [
    'fecha', 'fecha_str', 'proveedor_codigo', 'proveedor_nombre',
    'sku', 'descripcion', 'cantidad', 'precio_unitario',
    'total_compra', 'fuente'
]

# Configuración de memoria - OPTIMIZADO PARA INSTANCIAS POTENTES
MEMORY_CONFIG = {
    'pandas_memory_limit': '8GB',  # Límite de memoria para pandas
    'enable_memory_profiling': True,  # Habilitar profiling de memoria
    'gc_frequency': 1000  # Frecuencia de garbage collection
}

