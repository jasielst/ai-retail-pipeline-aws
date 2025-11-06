#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SCRIPT 01: EXTRACCIÓN DE DATOS DESDE ARCHIVOS XLSX (OPTIMIZADO PARA CPU)
========================================================================
Extrae y procesa datos de ventas semanales desde archivos Excel
Optimizado para aprovechar múltiples cores de CPU mediante procesamiento paralelo
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import warnings
import logging
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from functools import partial
import multiprocessing

# Agregar path para importar config
sys.path.append(str(Path(__file__).parent))
from config import *

warnings.filterwarnings('ignore')

# Configurar pandas para usar múltiples threads
pd.set_option('mode.copy_on_write', False)
os.environ['NUMEXPR_MAX_THREADS'] = str(PARALLEL_CONFIG['num_threads'])

# Configurar logging
logging.basicConfig(
    level=getattr(logging, LOG_CONFIG['level']),
    format=LOG_CONFIG['format']
)
logger = logging.getLogger(__name__)


class ExtractorXLSX:
    """Clase para extraer datos de archivos XLSX de ventas - OPTIMIZADO PARA CPU"""
    
    def __init__(self):
        self.base_path = BASE_DIR
        self.raw_ventas_dir = RAW_VENTAS_DIR
        self.processed_dir = PROCESSED_DIR
        self.max_workers = PARALLEL_CONFIG['max_workers']
        
    def detectar_archivos_ventas(self):
        """Detecta todos los archivos XLSX de ventas"""
        logger.info("🔍 Buscando archivos de ventas...")
        
        archivos = []
        
        # Buscar en directorio de ventas
        if self.raw_ventas_dir.exists():
            archivos.extend(list(self.raw_ventas_dir.glob("*.xlsx")))
            archivos.extend(list(self.raw_ventas_dir.glob("*.xls")))
        
        # Buscar también en subdirectorios
        for subdir in ['tienda_1', 'tienda_2', 'AVENIDA', 'ORATORIO']:
            subdir_path = self.raw_ventas_dir / subdir
            if subdir_path.exists():
                archivos.extend(list(subdir_path.glob("*.xlsx")))
                archivos.extend(list(subdir_path.glob("*.xls")))
        
        logger.info(f"✅ Encontrados {len(archivos)} archivos de ventas")
        return archivos
    
    def detectar_tienda_desde_nombre(self, filename: str) -> str:
        """Detecta la tienda desde el nombre del archivo"""
        filename_lower = filename.lower()
        
        if 'orat' in filename_lower or 'oratorio' in filename_lower:
            return 'ORATORIO'
        elif 'aveni' in filename_lower or 'avenida' in filename_lower:
            return 'AVENIDA'
        
        # Intentar detectar desde path
        return 'ORATORIO'  # Default
    
    def leer_archivo_excel(self, file_path: Path):
        """Lee un archivo Excel de ventas - Método optimizado"""
        logger.debug(f"📂 Leyendo archivo: {file_path.name}")
        
        try:
            # Intentar leer con diferentes métodos
            df = None
            
            # Método 1: Leer directamente con engine optimizado
            try:
                # Usar openpyxl para mejor rendimiento
                df = pd.read_excel(file_path, engine='openpyxl')
            except:
                try:
                    df = pd.read_excel(file_path, engine='xlrd')
                except:
                    pass
            
            # Método 2: Leer sin header y detectar
            if df is None or df.empty:
                try:
                    df_raw = pd.read_excel(file_path, header=None, engine='openpyxl')
                    # Buscar fila de encabezados
                    for i in range(min(10, len(df_raw))):
                        if any('codigo' in str(c).lower() or 'clave' in str(c).lower() 
                               for c in df_raw.iloc[i]):
                            df = pd.read_excel(file_path, header=i, engine='openpyxl')
                            break
                except:
                    pass
            
            if df is None or df.empty:
                logger.warning(f"⚠️ No se pudo leer {file_path.name}")
                return None
            
            # Detectar tienda
            tienda = self.detectar_tienda_desde_nombre(file_path.name)
            
            # Normalizar columnas
            df.columns = [str(c).strip().lower() for c in df.columns]
            
            # Mapear columnas comunes
            column_mapping = {
                'codigo': 'codigo_articulo',
                'clave': 'codigo_articulo',
                'sku': 'codigo_articulo',
                'descripcion': 'descripcion',
                'desc': 'descripcion',
                'cantidad': 'cantidad',
                'qty': 'cantidad',
                'total': 'total_venta',
                'venta': 'total_venta',
                'precio': 'precio_unitario',
                'fecha': 'fecha',
                'date': 'fecha',
                'week': 'week_start',
                'semana': 'week_start'
            }
            
            # Renombrar columnas
            for old_col, new_col in column_mapping.items():
                if old_col in df.columns and new_col not in df.columns:
                    df = df.rename(columns={old_col: new_col})
            
            # Agregar tienda si no existe
            if 'tienda' not in df.columns:
                df['tienda'] = tienda
            
            # Intentar extraer fecha del nombre del archivo o datos
            if 'week_start' not in df.columns and 'fecha' not in df.columns:
                # Intentar extraer del nombre
                import re
                fecha_match = re.search(r'(\d{4})[_-]?(\d{2})[_-]?(\d{2})', file_path.name)
                if fecha_match:
                    try:
                        fecha = pd.to_datetime(f"{fecha_match.group(1)}-{fecha_match.group(2)}-{fecha_match.group(3)}")
                        df['week_start'] = fecha
                    except:
                        pass
            
            logger.debug(f"   ✅ Leídos {len(df)} registros de {tienda}")
            return df
            
        except Exception as e:
            logger.error(f"   ❌ Error leyendo {file_path.name}: {e}")
            return None
    
    def leer_archivo_wrapper(self, file_path):
        """Wrapper para procesamiento paralelo"""
        return self.leer_archivo_excel(file_path)
    
    def procesar_archivos_paralelo(self, archivos):
        """Procesa archivos en paralelo usando múltiples cores"""
        logger.info(f"⚡ Procesando {len(archivos)} archivos en paralelo ({self.max_workers} workers)...")
        
        todos_los_datos = []
        
        if PARALLEL_CONFIG['use_multiprocessing'] and len(archivos) > 1:
            # Procesamiento paralelo para múltiples archivos
            with ProcessPoolExecutor(max_workers=self.max_workers) as executor:
                # Enviar todos los trabajos
                future_to_file = {
                    executor.submit(self.leer_archivo_excel, archivo): archivo 
                    for archivo in archivos
                }
                
                # Procesar resultados conforme se completan
                completed = 0
                for future in as_completed(future_to_file):
                    completed += 1
                    archivo = future_to_file[future]
                    try:
                        df = future.result()
                        if df is not None and not df.empty:
                            todos_los_datos.append(df)
                            logger.info(f"   ✅ [{completed}/{len(archivos)}] {archivo.name}")
                        else:
                            logger.warning(f"   ⚠️ [{completed}/{len(archivos)}] {archivo.name} - Sin datos")
                    except Exception as e:
                        logger.error(f"   ❌ [{completed}/{len(archivos)}] {archivo.name}: {e}")
        else:
            # Procesamiento secuencial si hay pocos archivos o multiprocessing deshabilitado
            for archivo in archivos:
                df = self.leer_archivo_excel(archivo)
                if df is not None and not df.empty:
                    todos_los_datos.append(df)
        
        return todos_los_datos
    
    def procesar_todos_archivos(self):
        """Procesa todos los archivos de ventas encontrados - OPTIMIZADO"""
        logger.info("="*80)
        logger.info("🚀 INICIANDO EXTRACCIÓN DE ARCHIVOS XLSX (OPTIMIZADO PARA CPU)")
        logger.info(f"⚡ Workers paralelos: {self.max_workers}")
        logger.info("="*80)
        
        archivos = self.detectar_archivos_ventas()
        
        if not archivos:
            logger.error("❌ No se encontraron archivos de ventas")
            return None
        
        # Procesar archivos en paralelo
        todos_los_datos = self.procesar_archivos_paralelo(archivos)
        
        if not todos_los_datos:
            logger.error("❌ No se pudieron extraer datos de ningún archivo")
            return None
        
        # Consolidar todos los datos (optimizado con concat)
        logger.info("📊 Consolidando datos...")
        df_consolidado = pd.concat(todos_los_datos, ignore_index=True)
        
        # Limpiar y normalizar
        df_consolidado = self.limpiar_datos(df_consolidado)
        
        # Guardar resultado intermedio
        output_file = self.processed_dir / "ventas_extraidas_raw.csv"
        df_consolidado.to_csv(output_file, index=False, encoding='utf-8')
        
        logger.info(f"\n✅ EXTRACCIÓN COMPLETADA")
        logger.info(f"   📊 Total registros: {len(df_consolidado):,}")
        logger.info(f"   🏪 Tiendas: {df_consolidado['tienda'].nunique()}")
        logger.info(f"   📦 Productos únicos: {df_consolidado['codigo_articulo'].nunique()}")
        logger.info(f"   💾 Guardado en: {output_file}")
        
        return df_consolidado
    
    def limpiar_datos(self, df: pd.DataFrame) -> pd.DataFrame:
        """Limpia y normaliza los datos extraídos - OPTIMIZADO"""
        logger.info("🧹 Limpiando y normalizando datos...")
        
        # Operaciones vectorizadas para mejor rendimiento
        # Convertir códigos a string
        if 'codigo_articulo' in df.columns:
            df['codigo_articulo'] = df['codigo_articulo'].astype(str).str.strip()
        
        # Filtrar registros inválidos (vectorizado)
        mask_valido = (
            df['codigo_articulo'].notna() & 
            (df['codigo_articulo'] != '') & 
            (df['codigo_articulo'] != 'nan')
        )
        df = df[mask_valido].copy()
        
        # Normalizar cantidades (vectorizado)
        if 'cantidad' in df.columns:
            df['cantidad'] = pd.to_numeric(df['cantidad'], errors='coerce').fillna(0)
            df = df[df['cantidad'] > 0]  # Solo registros con ventas
        
        # Normalizar fechas (vectorizado)
        if 'week_start' in df.columns:
            df['week_start'] = pd.to_datetime(df['week_start'], errors='coerce')
        
        # Normalizar tienda (vectorizado)
        if 'tienda' in df.columns:
            df['tienda'] = df['tienda'].str.upper()
            df['tienda'] = df['tienda'].replace({
                'ORAT': 'ORATORIO',
                'AVENI': 'AVENIDA'
            })
        
        logger.info(f"   ✅ Datos limpios: {len(df):,} registros")
        return df


def main():
    """Función principal"""
    extractor = ExtractorXLSX()
    resultado = extractor.procesar_todos_archivos()
    return resultado


if __name__ == "__main__":
    main()

