#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SCRIPT DE VERIFICACIÓN Y PREPARACIÓN PARA AWS
=============================================
Verifica que el pipeline esté listo para desplegar en AWS
"""

import os
import sys
from pathlib import Path
import json

def verificar_estructura():
    """Verifica que todos los archivos necesarios existan"""
    print("="*80)
    print("VERIFICANDO ESTRUCTURA DEL PIPELINE")
    print("="*80)
    
    base_path = Path(__file__).parent
    
    archivos_requeridos = [
        'config.py',
        'pipeline_completo.py',
        '01_extraccion_xlsx.py',
        '02_procesar_inventario.py',
        '03_procesar_compras.py',
        '04_generar_weekly_sales.py',
        '05_generar_abc_xyz.py',
        '06_generar_predicciones.py',
        '07_generar_excel_final.py',
        'README.md',
        'requerimientos.txt'
    ]
    
    faltantes = []
    presentes = []
    
    for archivo in archivos_requeridos:
        ruta = base_path / archivo
        if ruta.exists():
            presentes.append(archivo)
            print(f"[OK] {archivo}")
        else:
            faltantes.append(archivo)
            print(f"[FALTA] {archivo} - NO ENCONTRADO")
    
    print(f"\nRESUMEN: {len(presentes)}/{len(archivos_requeridos)} archivos presentes")
    
    if faltantes:
        print(f"\n[ADVERTENCIA] FALTANTES: {len(faltantes)} archivos")
        return False
    else:
        print("\n[OK] Todos los archivos requeridos estan presentes")
        return True

def verificar_config():
    """Verifica que config.py tenga configuración válida"""
    print("\n" + "="*80)
    print("VERIFICANDO CONFIGURACION")
    print("="*80)
    
    base_path = Path(__file__).parent
    
    try:
        sys.path.insert(0, str(base_path))
        from config import (
            BASE_DIR, PARALLEL_CONFIG, PREDICCION_CONFIG,
            RAW_VENTAS_DIR, RAW_INVENTORY_DIR, RAW_COMPRAS_DIR,
            PROCESSED_DIR, EXPORTS_DIR, LOGS_DIR
        )
        
        print("[OK] config.py importado correctamente")
        print(f"   BASE_DIR: {BASE_DIR}")
        print(f"   Workers paralelos: {PARALLEL_CONFIG.get('max_workers', 'N/A')}")
        print(f"   Top productos: {PREDICCION_CONFIG.get('top_n_productos', 'N/A')}")
        
        # Verificar directorios
        directorios = {
            'RAW_VENTAS': RAW_VENTAS_DIR,
            'RAW_INVENTORY': RAW_INVENTORY_DIR,
            'RAW_COMPRAS': RAW_COMPRAS_DIR,
            'PROCESSED': PROCESSED_DIR,
            'EXPORTS': EXPORTS_DIR,
            'LOGS': LOGS_DIR
        }
        
        print("\nVERIFICANDO DIRECTORIOS:")
        for nombre, directorio in directorios.items():
            if directorio.exists():
                print(f"   [OK] {nombre}: {directorio}")
            else:
                print(f"   [ADVERTENCIA] {nombre}: {directorio} (no existe, se creara automaticamente)")
                directorio.mkdir(parents=True, exist_ok=True)
                print(f"      [OK] Creado: {directorio}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Error verificando config.py: {e}")
        return False

def verificar_dependencias():
    """Verifica que las dependencias principales estén instaladas"""
    print("\n" + "="*80)
    print("VERIFICANDO DEPENDENCIAS")
    print("="*80)
    
    dependencias = {
        'pandas': 'pandas',
        'numpy': 'numpy',
        'openpyxl': 'openpyxl',
        'pathlib': 'pathlib'
    }
    
    faltantes = []
    
    for nombre, modulo in dependencias.items():
        try:
            __import__(modulo)
            print(f"[OK] {nombre}")
        except ImportError:
            print(f"[FALTA] {nombre} - NO INSTALADO")
            faltantes.append(nombre)
    
    if faltantes:
        print(f"\n[ADVERTENCIA] DEPENDENCIAS FALTANTES: {', '.join(faltantes)}")
        print("TIP: Ejecuta: pip install -r requerimientos.txt")
        return False
    else:
        print("\n[OK] Todas las dependencias estan instaladas")
        return True

def generar_archivo_env_ejemplo():
    """Genera archivo .env.example para AWS"""
    print("\n" + "="*80)
    print("GENERANDO ARCHIVO .env.example")
    print("="*80)
    
    base_path = Path(__file__).parent
    env_example = base_path / '.env.example'
    
    contenido = """# Configuración para AWS
AWS_S3_BUCKET=tu-bucket-s3
AWS_REGION=us-east-1
USE_S3=false
AWS_INSTANCE_TYPE=c5.2xlarge

# Rutas en EC2 (ajustar según tu configuración)
EC2_DATA_PATH=/home/ec2-user/data
EC2_BASE_DIR=/home/ec2-user/ai_retail_pipeline

# Configuración de procesamiento
MAX_WORKERS=7
TOP_N_PRODUCTOS=3000
"""
    
    env_example.write_text(contenido, encoding='utf-8')
    print(f"[OK] Archivo creado: {env_example}")
    print("TIP: Copia este archivo a .env y configura segun tu entorno")

def generar_script_despliegue():
    """Genera script bash para despliegue en EC2"""
    print("\n" + "="*80)
    print("GENERANDO SCRIPT DE DESPLIEGUE PARA EC2")
    print("="*80)
    
    base_path = Path(__file__).parent
    script = base_path / 'desplegar_en_ec2.sh'
    
    contenido = """#!/bin/bash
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
"""
    
    script.write_text(contenido, encoding='utf-8')
    
    # Dar permisos de ejecución (solo en Linux)
    if sys.platform != 'win32':
        import stat
        script.chmod(script.stat().st_mode | stat.S_IEXEC)
    
    print(f"[OK] Script creado: {script}")
    print("TIP: Sube este script a EC2 y ejecuta: bash desplegar_en_ec2.sh")

def generar_checklist():
    """Genera checklist de despliegue"""
    print("\n" + "="*80)
    print("GENERANDO CHECKLIST DE DESPLIEGUE")
    print("="*80)
    
    base_path = Path(__file__).parent
    checklist = base_path / 'CHECKLIST_DESPLIEGUE.md'
    
    contenido = """# ✅ CHECKLIST DE DESPLIEGUE EN AWS

## PRE-DESPLIEGUE
- [ ] Pipeline verificado localmente
- [ ] Archivos comprimidos o preparados para Git
- [ ] Credenciales AWS configuradas

## CONFIGURACIÓN EC2
- [ ] Instancia EC2 creada (c5.2xlarge o superior)
- [ ] Python 3.8+ instalado
- [ ] Archivos subidos a EC2
- [ ] Script de despliegue ejecutado

## CONFIGURACIÓN DEL PIPELINE
- [ ] Entorno virtual creado
- [ ] Dependencias instaladas
- [ ] config.py ajustado con rutas correctas
- [ ] Directorios de datos creados

## DATOS
- [ ] Archivos de ventas subidos
- [ ] Archivos de inventario subidos
- [ ] Archivos de compras subidos

## EJECUCIÓN
- [ ] Pipeline ejecutado exitosamente
- [ ] Logs revisados sin errores críticos
- [ ] Archivos de salida generados
- [ ] Resultados descargados localmente

## OPTIMIZACIÓN
- [ ] Configuración ajustada para tipo de instancia
- [ ] Monitoreo de recursos configurado
- [ ] Ejecución automática configurada (opcional)
"""
    
    checklist.write_text(contenido, encoding='utf-8')
    print(f"[OK] Checklist creado: {checklist}")

def main():
    """Función principal"""
    import sys
    import io
    # Configurar stdout para UTF-8 en Windows
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    
    print("\n" + "="*80)
    print("VERIFICACION Y PREPARACION PARA AWS")
    print("="*80)
    
    resultados = {
        'estructura': verificar_estructura(),
        'config': verificar_config(),
        'dependencias': verificar_dependencias()
    }
    
    # Generar archivos de ayuda
    generar_archivo_env_ejemplo()
    generar_script_despliegue()
    generar_checklist()
    
    # Resumen final
    print("\n" + "="*80)
    print("RESUMEN FINAL")
    print("="*80)
    
    todas_ok = all(resultados.values())
    
    for nombre, resultado in resultados.items():
        estado = "[OK]" if resultado else "[FALLO]"
        print(f"   {estado} - {nombre.capitalize()}")
    
    if todas_ok:
        print("\n[OK] Pipeline listo para desplegar en AWS!")
        print("\nPROXIMOS PASOS:")
        print("   1. Revisar PROXIMOS_PASOS_AWS.md para guia completa")
        print("   2. Subir archivos a EC2")
        print("   3. Ejecutar script de despliegue en EC2")
        print("   4. Ejecutar pipeline_completo.py")
    else:
        print("\n[ADVERTENCIA] Hay problemas que resolver antes de desplegar")
        print("   Revisa los errores arriba y corrijelos")
    
    return 0 if todas_ok else 1

if __name__ == "__main__":
    sys.exit(main())

