#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SCRIPT 04: GENERACIÓN DE WEEKLY_SALES (OPTIMIZADO PARA CPU)
===========================================================
Genera archivo weekly_sales.csv consolidado con todas las semanas disponibles
Optimizado para procesamiento eficiente con múltiples cores
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
import warnings
import logging
import sys

sys.path.append(str(Path(__file__).parent))
from config import *

warnings.filterwarnings('ignore')

logging.basicConfig(
    level=getattr(logging, LOG_CONFIG['level']),
    format=LOG_CONFIG['format']
)
logger = logging.getLogger(__name__)


class GeneradorWeeklySales:
    """Generador de archivo weekly_sales consolidado - OPTIMIZADO"""
    
    def __init__(self):
        self.processed_dir = PROCESSED_DIR
    
    def procesar_weekly_sales(self, fecha_limite_str=None):
        """
        Genera weekly_sales.csv con TODAS las semanas disponibles (sin filtro de fecha)
        OPTIMIZADO para procesamiento eficiente
        
        Args:
            fecha_limite_str: Si es None, usa TODAS las semanas disponibles
        """
        logger.info("="*80)
        logger.info("📊 PROCESANDO WEEKLY_SALES (TODAS LAS SEMANAS) - OPTIMIZADO")
        logger.info("="*80)
        
        try:
            # Cargar weekly_sales existente
            weekly_file = self.processed_dir / "weekly_sales.csv"
            
            if not weekly_file.exists():
                logger.error(f"❌ No se encuentra {weekly_file}")
                logger.info("   💡 Intentando buscar archivo en ubicaciones alternativas...")
                
                # Buscar archivo weekly_sales en otras ubicaciones
                posibles_rutas = [
                    self.processed_dir / "weekly_sales_standard.csv",
                    self.processed_dir / "weekly_sales_octubre_2025.csv",
                    BASE_DIR / "ai_retail_forecasting_2.0" / "data" / "processed" / "weekly_sales.csv"
                ]
                
                for ruta in posibles_rutas:
                    if ruta.exists():
                        weekly_file = ruta
                        logger.info(f"   ✅ Archivo encontrado en: {ruta}")
                        break
                
                if not weekly_file.exists():
                    logger.error("❌ No se encontró archivo weekly_sales en ninguna ubicación")
                    return None
            
            # Leer con optimizaciones de memoria
            df = pd.read_csv(weekly_file, low_memory=False)
            logger.info(f"✅ Cargado {len(df):,} registros desde weekly_sales.csv")
            
            # Verificar columnas disponibles
            logger.info(f"   Columnas disponibles: {list(df.columns)}")
            
            # USAR TODAS LAS SEMANAS DISPONIBLES - SIN FILTRO
            if fecha_limite_str is None:
                logger.info("📅 Usando TODAS las semanas disponibles (sin filtro)")
                df_filtrado = df.copy()
            else:
                # Si se especifica fecha límite, usar el código original
                fecha_limite = pd.to_datetime(fecha_limite_str)
                dias_desde_lunes = fecha_limite.weekday()
                lunes_semana_limite = fecha_limite - timedelta(days=dias_desde_lunes)
                
                # Manejar diferentes formatos de fecha (vectorizado)
                if 'week_start' in df.columns:
                    df['week_start'] = pd.to_datetime(df['week_start'], errors='coerce')
                    fecha_max_en_datos = df['week_start'].max()
                    if fecha_max_en_datos <= lunes_semana_limite:
                        df_filtrado = df[df['week_start'] <= lunes_semana_limite].copy()
                        logger.info(f"📅 Formato: week_start (lunes de semana)")
                        logger.info(f"📅 Filtrado hasta semana del {lunes_semana_limite.strftime('%Y-%m-%d')}")
                    else:
                        df_filtrado = df.copy()
                        logger.info(f"📅 Usando todos los datos disponibles hasta {fecha_max_en_datos.strftime('%Y-%m-%d')}")
                else:
                    fecha_col = None
                    for col in df.columns:
                        if 'fecha' in col.lower() or 'date' in col.lower() or 'week' in col.lower():
                            fecha_col = col
                            break
                    
                    if fecha_col:
                        df['week_start'] = pd.to_datetime(df[fecha_col], errors='coerce')
                        df['week_start'] = df['week_start'] - pd.to_timedelta(df['week_start'].dt.weekday, unit='d')
                        df_filtrado = df[df['week_start'] <= lunes_semana_limite].copy()
                    else:
                        df_filtrado = df.copy()
                        if 'week_start' not in df_filtrado.columns:
                            df_filtrado['week_start'] = pd.NaT
            
            # Asegurar que week_start existe y está en formato datetime (vectorizado)
            if 'week_start' not in df_filtrado.columns:
                # Buscar columna de fecha
                fecha_col = None
                for col in df_filtrado.columns:
                    if 'fecha' in col.lower() or 'date' in col.lower() or 'week' in col.lower():
                        fecha_col = col
                        break
                
                if fecha_col:
                    df_filtrado['week_start'] = pd.to_datetime(df_filtrado[fecha_col], errors='coerce')
                    # Convertir a lunes de semana (vectorizado)
                    df_filtrado['week_start'] = df_filtrado['week_start'] - pd.to_timedelta(df_filtrado['week_start'].dt.weekday, unit='d')
                else:
                    logger.warning("   ⚠️ No se encuentra columna de fecha, creando week_start como NaT")
                    df_filtrado['week_start'] = pd.NaT
            
            # Convertir week_start a datetime si no lo es (vectorizado)
            if 'week_start' in df_filtrado.columns:
                df_filtrado['week_start'] = pd.to_datetime(df_filtrado['week_start'], errors='coerce')
            
            logger.info(f"✅ Registros procesados: {len(df_filtrado):,}")
            
            # Estadísticas (optimizadas)
            logger.info("\n📊 ESTADÍSTICAS:")
            logger.info(f"   • Total registros: {len(df_filtrado):,}")
            
            if 'codigo_articulo' in df_filtrado.columns:
                logger.info(f"   • Productos únicos: {df_filtrado['codigo_articulo'].nunique():,}")
            
            if df_filtrado['week_start'].notna().any():
                logger.info(f"   • Período: {df_filtrado['week_start'].min().date()} a {df_filtrado['week_start'].max().date()}")
                logger.info(f"   • Semanas únicas: {df_filtrado['week_start'].nunique():,}")
            
            if 'tienda' in df_filtrado.columns:
                for tienda in sorted(df_filtrado['tienda'].unique()):
                    df_tienda = df_filtrado[df_filtrado['tienda'] == tienda]
                    semanas_tienda = df_tienda['week_start'].nunique() if df_tienda['week_start'].notna().any() else 0
                    logger.info(f"   • {tienda}: {len(df_tienda):,} registros, {semanas_tienda} semanas")
            
            # Guardar archivo con TODAS las semanas
            output_file = OUTPUT_FILES['weekly_sales']
            df_filtrado.to_csv(output_file, index=False, encoding='utf-8')
            logger.info(f"\n✅ Guardado: {output_file}")
            logger.info(f"   ✅ Archivo contiene TODAS las semanas disponibles")
            
            return df_filtrado
            
        except Exception as e:
            logger.error(f"❌ Error procesando weekly_sales: {e}")
            import traceback
            traceback.print_exc()
            return None


def main():
    """Función principal"""
    generador = GeneradorWeeklySales()
    resultado = generador.procesar_weekly_sales(fecha_limite_str=None)
    return resultado


if __name__ == "__main__":
    main()

