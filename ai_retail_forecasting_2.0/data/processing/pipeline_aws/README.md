# 🚀 PIPELINE AWS OPTIMIZADO PARA CPU - AI RETAIL FORECASTING 2.0

## 📋 DESCRIPCIÓN GENERAL

Este pipeline consolidado está **optimizado para instancias AWS con mayor poder de CPU**, permitiendo entrenamientos más complejos y procesamiento de grandes volúmenes de datos.

### Características Optimizadas:
- ⚡ **Procesamiento paralelo** con múltiples workers
- 🚀 **Optimizaciones vectorizadas** para mejor rendimiento
- 💪 **Configuración para CPU potente** (3000+ productos procesados)
- 📊 **Manejo eficiente de memoria** para datasets grandes

## 📁 ESTRUCTURA DE CARPETAS

```
pipeline_aws/
├── README.md                          # Este archivo
├── requerimientos.txt                 # Dependencias Python
├── 01_extraccion_xlsx.py             # Script de extracción (OPTIMIZADO)
├── 02_procesar_inventario.py         # Script de inventario (OPTIMIZADO)
├── 03_procesar_compras.py            # Script de compras (OPTIMIZADO)
├── 04_generar_weekly_sales.py        # Script weekly_sales (OPTIMIZADO)
├── 05_generar_abc_xyz.py             # Script ABC-XYZ (OPTIMIZADO)
├── 06_generar_predicciones.py        # Script predicciones (OPTIMIZADO)
├── 07_generar_excel_final.py         # Script Excel final (OPTIMIZADO)
├── pipeline_completo.py               # Script orquestador (OPTIMIZADO)
└── config.py                          # Configuración centralizada
```

## 🚀 INSTALACIÓN Y CONFIGURACIÓN

### Requisitos Previos:
- Python 3.8+
- pandas >= 1.5.0
- numpy >= 1.24.0
- openpyxl >= 3.0.0
- pathlib (incluido en Python 3.4+)

### Instalación:
```bash
cd ai_retail_forecasting_2.0/data/processing/pipeline_aws
pip install -r requerimientos.txt
```

### Configuración:
Editar `config.py` para ajustar rutas y parámetros según tu entorno AWS.

## 💻 USO

### Ejecución Completa del Pipeline:
```bash
python pipeline_completo.py
```

### Ejecución Individual de Módulos:
```bash
# Solo extracción de datos
python 01_extraccion_xlsx.py

# Solo procesamiento de inventario
python 02_procesar_inventario.py

# Solo procesamiento de compras
python 03_procesar_compras.py

# Solo generación de weekly_sales
python 04_generar_weekly_sales.py

# Solo generación de ABC_XYZ
python 05_generar_abc_xyz.py

# Solo generación de predicciones
python 06_generar_predicciones.py

# Solo generación de Excel
python 07_generar_excel_final.py
```

## 🔧 CONFIGURACIÓN PARA AWS

### Variables de Entorno:
```bash
export AWS_S3_BUCKET="tu-bucket-s3"
export AWS_REGION="us-east-1"
export USE_S3="true"  # Habilitar almacenamiento S3
export AWS_INSTANCE_TYPE="c5.2xlarge"  # Tipo de instancia
```

### Configuración de CPU Potente:
Editar `config.py` para ajustar:
```python
PARALLEL_CONFIG = {
    'max_workers': min(multiprocessing.cpu_count() - 1, 8),
    'use_multiprocessing': True,
    'num_threads': multiprocessing.cpu_count()
}

PREDICCION_CONFIG = {
    'top_n_productos': 3000,  # Aumentado para CPU potente
    'batch_size': 64,
    'epochs': 100
}
```

## 📊 OPTIMIZACIONES IMPLEMENTADAS

### 1. Procesamiento Paralelo:
- Uso de `ProcessPoolExecutor` para múltiples archivos
- `ThreadPoolExecutor` para operaciones I/O
- Configuración automática basada en CPU count

### 2. Operaciones Vectorizadas:
- Uso intensivo de operaciones pandas/numpy vectorizadas
- Evita loops Python cuando es posible
- Operaciones batch para mejor rendimiento

### 3. Gestión de Memoria:
- `low_memory=False` solo cuando es necesario
- Chunking para archivos grandes
- Limpieza de memoria después de operaciones pesadas

### 4. Configuración para CPU Potente:
- Aumento de `top_n_productos` a 3000+
- Más épocas para entrenamiento LSTM (100)
- Batch size optimizado (64)

## 📁 ARCHIVOS GENERADOS

### Archivos CSV (en `data/processed/`):
- `weekly_sales_octubre_2025.csv`
- `inventario_unificado_octubre_2025.csv`
- `compras_octubre_2025.csv`
- `abc_xyz_*.csv`
- `predicciones_*.csv`

### Archivos Excel (en `data/exports/`):
- `ABC_XYZ_ADVANCED_GENERAL_*.xlsx`
- `weekly_sales_updated_*.xlsx`
- `predicciones_jit_premium_*.xlsx`
- `reporte_consolidado_*.xlsx`

## 📊 MONITOREO Y LOGS

Todos los scripts generan logs detallados:
- Logs se guardan en `logs/pipeline_YYYYMMDD_HHMMSS.log`
- Incluyen información de progreso, errores y métricas
- Incluyen estadísticas de rendimiento

## ⚠️ NOTAS IMPORTANTES

1. **Rutas de Archivos**: Asegúrate de que las rutas en `config.py` apunten a los directorios correctos en AWS
2. **Dependencias**: Todos los scripts dependen de archivos anteriores en el pipeline
3. **Memoria**: El procesamiento puede requerir memoria considerable con datasets grandes
4. **Tiempo de Ejecución**: Con CPU potente, el pipeline completo puede tardar 15-30 minutos

## 🐛 SOLUCIÓN DE PROBLEMAS

### Error: "Archivo no encontrado"
- Verificar rutas en `config.py`
- Asegurar que los archivos de entrada existen en S3 o EC2

### Error: "Memory Error"
- Aumentar tamaño de instancia EC2
- Procesar por tiendas separadas
- Reducir `top_n_productos` temporalmente

### Error: "Worker timeout"
- Aumentar timeout en configuración
- Reducir número de workers si hay problemas de estabilidad

## 📈 RENDIMIENTO ESPERADO

### Con Instancia c5.2xlarge (8 vCPU):
- Extracción: 2-5 minutos
- Procesamiento: 3-8 minutos
- Análisis ABC-XYZ: 5-10 minutos
- Predicciones: 10-20 minutos
- **Total**: 20-45 minutos

### Con Instancia c5.4xlarge (16 vCPU):
- **Total**: 15-30 minutos (mejor paralelización)

---

**Última actualización**: Noviembre 2025  
**Versión**: 2.0.0 (Optimizado para CPU)

