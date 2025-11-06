# 🚀 PLAN DE ACCIÓN - PRÓXIMOS PASOS PARA AWS

## 📋 PASOS INMEDIATOS (LOCAL)

### ✅ PASO 1: Verificar Estructura Local
```bash
cd C:\Users\ST\Documents\Training\ai_retail_forecasting_2.0\data\processing\pipeline_aws

# Verificar que todos los archivos existan
dir

# Verificar estructura de carpetas
tree /F data
```

**Verificar**:
- [ ] Todos los scripts (01-07) están presentes
- [ ] `config.py` está configurado correctamente
- [ ] `pipeline_completo.py` existe
- [ ] Carpetas de datos existen (raw, processed, exports, logs)

---

### ✅ PASO 2: Probar Pipeline Localmente (Opcional pero Recomendado)
```bash
# Instalar dependencias
pip install -r requerimientos.txt

# Ejecutar pipeline completo (solo si tienes datos de prueba)
python pipeline_completo.py
```

**Objetivo**: Verificar que los scripts funcionan correctamente antes de subirlos a AWS.

---

### ✅ PASO 3: Preparar Archivos para AWS
```bash
# Crear archivo ZIP con el pipeline completo
cd C:\Users\ST\Documents\Training\ai_retail_forecasting_2.0
powershell Compress-Archive -Path data\processing\pipeline_aws\* -DestinationPath pipeline_aws_optimizado.zip
```

**Contenido del ZIP**:
- Todos los scripts (01-07)
- `config.py`
- `pipeline_completo.py`
- `README.md`
- `requerimientos.txt`

---

## ☁️ PASOS PARA AWS EC2

### 🔹 PASO 4: Configurar Instancia EC2

#### 4.1 Seleccionar Tipo de Instancia
- **Recomendado**: `c5.2xlarge` (8 vCPU, 16 GB RAM) o `c5.4xlarge` (16 vCPU, 32 GB RAM)
- **Alternativa**: `t3.xlarge` (4 vCPU, 16 GB RAM) para pruebas iniciales

#### 4.2 Configurar Instancia
```bash
# Conectar a la instancia EC2
ssh -i tu-key.pem ec2-user@tu-instancia-ip

# Actualizar sistema
sudo yum update -y

# Instalar Python 3.9+
sudo yum install python3 python3-pip -y

# Instalar herramientas adicionales
sudo yum install git unzip -y
```

---

### 🔹 PASO 5: Subir Archivos a EC2

#### Opción A: Usando SCP (Desde Windows)
```powershell
# Desde PowerShell en Windows
scp -i tu-key.pem pipeline_aws_optimizado.zip ec2-user@tu-instancia-ip:/home/ec2-user/

# Conectar y descomprimir
ssh -i tu-key.pem ec2-user@tu-instancia-ip
unzip pipeline_aws_optimizado.zip -d ai_retail_pipeline/
cd ai_retail_pipeline/
```

#### Opción B: Usando Git (Recomendado)
```bash
# En EC2
git clone tu-repositorio
cd ai_retail_forecasting_2.0/data/processing/pipeline_aws/
```

#### Opción C: Usando AWS CLI
```bash
# Subir a S3 primero
aws s3 cp pipeline_aws_optimizado.zip s3://tu-bucket/pipeline/

# Descargar en EC2
aws s3 cp s3://tu-bucket/pipeline/pipeline_aws_optimizado.zip ./
unzip pipeline_aws_optimizado.zip
```

---

### 🔹 PASO 6: Configurar Entorno en EC2

```bash
# Crear entorno virtual (recomendado)
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install --upgrade pip
pip install -r requerimientos.txt

# Instalar dependencias adicionales si es necesario
pip install psutil  # Para mejor monitoreo de recursos
```

---

### 🔹 PASO 7: Configurar Rutas y Permisos

```bash
# Crear estructura de carpetas
mkdir -p ~/data/raw/ventas
mkdir -p ~/data/raw/Inventory
mkdir -p ~/data/raw/compras
mkdir -p ~/data/processed
mkdir -p ~/data/exports
mkdir -p ~/logs

# Ajustar config.py con rutas de EC2
nano config.py
# Cambiar BASE_DIR a la ruta correcta en EC2
```

**Editar `config.py`**:
```python
# Cambiar BASE_DIR para apuntar a la ubicación en EC2
BASE_DIR = Path("/home/ec2-user/ai_retail_pipeline")  # Ajustar según ubicación
```

---

### 🔹 PASO 8: Subir Datos a EC2

#### Opción A: Subir Datos Manualmente
```bash
# Desde Windows con SCP
scp -i tu-key.pem -r C:\Users\ST\Documents\AIRetail2\ai_retail_forecasting_2.0\data\raw\* ec2-user@tu-instancia-ip:/home/ec2-user/data/raw/
```

#### Opción B: Usar S3
```bash
# Subir datos a S3 desde local
aws s3 sync C:\Users\ST\Documents\AIRetail2\ai_retail_forecasting_2.0\data\raw\ s3://tu-bucket/data/raw/

# Descargar en EC2
aws s3 sync s3://tu-bucket/data/raw/ ~/data/raw/
```

---

### 🔹 PASO 9: Ejecutar Pipeline en AWS

```bash
# Activar entorno virtual
source venv/bin/activate

# Ejecutar pipeline completo
python pipeline_completo.py

# O ejecutar scripts individuales
python 01_extraccion_xlsx.py
python 02_procesar_inventario.py
python 03_procesar_compras.py
python 04_generar_weekly_sales.py
python 05_generar_abc_xyz.py
python 06_generar_predicciones.py
python 07_generar_excel_final.py
```

---

### 🔹 PASO 10: Monitorear Ejecución

```bash
# En otra terminal SSH, monitorear recursos
htop  # o 'top' si htop no está instalado

# Ver logs en tiempo real
tail -f logs/pipeline_*.log

# Verificar uso de CPU
watch -n 1 'nproc && grep "cpu" /proc/stat'
```

---

## 🔧 OPTIMIZACIONES ADICIONALES

### ✅ PASO 11: Optimizar Configuración para Tipo de Instancia

#### Para c5.2xlarge (8 vCPU):
```python
# En config.py
PARALLEL_CONFIG = {
    'max_workers': 7,  # Usar 7 de 8 cores
    'num_threads': 8
}
PREDICCION_CONFIG = {
    'top_n_productos': 3000
}
```

#### Para c5.4xlarge (16 vCPU):
```python
PARALLEL_CONFIG = {
    'max_workers': 15,  # Usar 15 de 16 cores
    'num_threads': 16
}
PREDICCION_CONFIG = {
    'top_n_productos': 5000  # Aprovechar CPU potente
}
```

---

### ✅ PASO 12: Configurar Ejecución Automática (Opcional)

#### Usando Cron (Linux):
```bash
# Editar crontab
crontab -e

# Ejecutar pipeline todos los lunes a las 2 AM
0 2 * * 1 cd /home/ec2-user/ai_retail_pipeline && source venv/bin/activate && python pipeline_completo.py >> logs/cron.log 2>&1
```

#### Usando Systemd Timer (Más robusto):
```bash
# Crear servicio
sudo nano /etc/systemd/system/ai-retail-pipeline.service

# Crear timer
sudo nano /etc/systemd/system/ai-retail-pipeline.timer

# Activar timer
sudo systemctl enable ai-retail-pipeline.timer
sudo systemctl start ai-retail-pipeline.timer
```

---

### ✅ PASO 13: Configurar Almacenamiento S3 (Recomendado)

```bash
# Instalar AWS CLI si no está instalado
pip install awscli

# Configurar credenciales
aws configure

# Modificar scripts para usar S3 en lugar de disco local
# Ejemplo: Guardar outputs directamente a S3
```

**Agregar a `config.py`**:
```python
AWS_CONFIG = {
    's3_bucket': 'tu-bucket-name',
    'region': 'us-east-1',
    'use_s3': True  # Habilitar S3
}
```

---

## 📊 VERIFICACIÓN Y VALIDACIÓN

### ✅ PASO 14: Verificar Resultados

```bash
# Verificar archivos generados
ls -lh data/processed/
ls -lh data/exports/

# Verificar logs
tail -100 logs/pipeline_*.log

# Verificar métricas
less logs/pipeline_*.log | grep "RESUMEN"
```

**Verificar**:
- [ ] Todos los CSV fueron generados correctamente
- [ ] Los Excel tienen múltiples hojas
- [ ] Los logs no muestran errores críticos
- [ ] Los tiempos de ejecución son razonables

---

### ✅ PASO 15: Descargar Resultados

```bash
# Desde Windows con SCP
scp -i tu-key.pem -r ec2-user@tu-instancia-ip:/home/ec2-user/data/exports/* C:\Users\ST\Documents\Training\resultados_aws\

# O desde S3
aws s3 sync s3://tu-bucket/data/exports/ C:\Users\ST\Documents\Training\resultados_aws\
```

---

## 🎯 CHECKLIST COMPLETO DE DESPLIEGUE

### Pre-despliegue (Local):
- [ ] ✅ Pipeline creado y verificado localmente
- [ ] ✅ Dependencias listadas en `requerimientos.txt`
- [ ] ✅ `config.py` documentado y configurable
- [ ] ✅ README.md completo
- [ ] ✅ Archivos comprimidos o preparados para Git

### Despliegue en AWS:
- [ ] ⏳ Instancia EC2 creada y configurada
- [ ] ⏳ Python 3.8+ instalado
- [ ] ⏳ Archivos subidos a EC2
- [ ] ⏳ Entorno virtual creado
- [ ] ⏳ Dependencias instaladas
- [ ] ⏳ Rutas configuradas en `config.py`
- [ ] ⏳ Datos subidos a EC2/S3

### Ejecución:
- [ ] ⏳ Pipeline ejecutado exitosamente
- [ ] ⏳ Logs revisados sin errores críticos
- [ ] ⏳ Archivos de salida generados
- [ ] ⏳ Resultados descargados localmente

### Optimización:
- [ ] ⏳ Configuración ajustada para tipo de instancia
- [ ] ⏳ Monitoreo de recursos configurado
- [ ] ⏳ Ejecución automática configurada (si aplica)
- [ ] ⏳ Integración con S3 configurada (si aplica)

---

## 🚨 SOLUCIÓN DE PROBLEMAS COMUNES

### Problema: "ModuleNotFoundError"
```bash
# Solución: Verificar que todas las dependencias estén instaladas
pip install -r requerimientos.txt --upgrade
```

### Problema: "Permission denied"
```bash
# Solución: Dar permisos de ejecución
chmod +x *.py
```

### Problema: "Memory Error"
```bash
# Solución: Reducir workers o aumentar tamaño de instancia
# En config.py:
PARALLEL_CONFIG['max_workers'] = 4  # Reducir temporalmente
```

### Problema: "File not found"
```bash
# Solución: Verificar rutas en config.py
# Asegurar que BASE_DIR apunta a la ubicación correcta
```

---

## 📝 PRÓXIMOS PASOS ESPECÍFICOS PARA TU CASO

Dado que tienes una instancia `g5.2xlarge` (según el archivo `SOLICITAR_LIMITE_ON_DEMAND.md`):

### Paso Específico: Configurar para g5.2xlarge

```python
# En config.py
PARALLEL_CONFIG = {
    'max_workers': 7,  # g5.2xlarge tiene 8 vCPUs
    'num_threads': 8,
    'chunk_size': 1000
}

PREDICCION_CONFIG = {
    'top_n_productos': 3000,  # Aprovechar CPU potente
    'batch_size': 64,
    'epochs': 100
}
```

### Paso Específico: Solicitar Aumento de Límite

Si necesitas más instancias `g5.2xlarge`:
1. Ir a AWS Console → EC2 → Limits
2. Solicitar aumento para "Running On-Demand G instances"
3. Esperar aprobación (generalmente 24-48 horas)

---

## 🎯 RESUMEN DE PRIORIDADES

### **ALTA PRIORIDAD** (Hacer primero):
1. ✅ Verificar estructura local (Paso 1)
2. ✅ Preparar archivos para AWS (Paso 3)
3. ✅ Configurar instancia EC2 (Paso 4)
4. ✅ Subir archivos y datos (Pasos 5, 8)
5. ✅ Ejecutar pipeline de prueba (Paso 9)

### **MEDIA PRIORIDAD** (Después del primer éxito):
6. ⏳ Optimizar configuración (Paso 11)
7. ⏳ Configurar monitoreo (Paso 10)
8. ⏳ Configurar ejecución automática (Paso 12)

### **BAJA PRIORIDAD** (Mejoras futuras):
9. ⏳ Integración con S3 (Paso 13)
10. ⏳ Configurar alertas y notificaciones
11. ⏳ Optimizaciones avanzadas de rendimiento

---

**Fecha de creación**: 2025-11-05  
**Última actualización**: 2025-11-05

