#!/bin/bash
# Script de despliegue para EC2
# Ejecutar en la instancia EC2 después de subir los archivos

set -e  # Salir si hay errores

echo "🚀 Iniciando despliegue del pipeline en EC2..."

# Crear entorno virtual
echo "📦 Creando entorno virtual..."
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
echo "📥 Instalando dependencias..."
pip install --upgrade pip
pip install -r requerimientos.txt

# Crear directorios necesarios
echo "📁 Creando directorios..."
mkdir -p data/raw/ventas
mkdir -p data/raw/Inventory
mkdir -p data/raw/compras
mkdir -p data/processed
mkdir -p data/exports
mkdir -p logs

# Verificar instalación
echo "✅ Verificando instalación..."
python3 -c "import pandas, numpy, openpyxl; print('✅ Dependencias OK')"

echo "✅ Despliegue completado!"
echo "💡 Activa el entorno virtual con: source venv/bin/activate"
echo "💡 Ejecuta el pipeline con: python pipeline_completo.py"
