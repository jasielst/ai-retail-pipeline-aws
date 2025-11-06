#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SCRIPT 07: GENERACIÓN DE ARCHIVOS EXCEL FINALES (OPTIMIZADO PARA CPU)
======================================================================
Genera archivos Excel consolidados con múltiples hojas y formato premium
Optimizado para generar archivos grandes eficientemente
"""

import pandas as pd
from pathlib import Path
from datetime import datetime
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


class GeneradorExcelFinal:
    """Generador de archivos Excel finales con formato premium - OPTIMIZADO"""
    
    def __init__(self):
        self.processed_dir = PROCESSED_DIR
        self.exports_dir = EXPORTS_DIR
    
    def generar_excel_weekly_sales(self):
        """Genera Excel con datos weekly actualizados - OPTIMIZADO"""
        logger.info("📊 Generando Excel de ventas semanales...")
        
        # Cargar datos
        weekly_file = OUTPUT_FILES['weekly_sales']
        if not weekly_file.exists():
            logger.error(f"❌ No se encuentra {weekly_file}")
            return None
        
        df = pd.read_csv(weekly_file, low_memory=False)
        logger.info(f"   ✅ Total registros: {len(df):,}")
        
        # Convertir fechas (vectorizado)
        if 'week_start' in df.columns:
            df['week_start'] = pd.to_datetime(df['week_start'], errors='coerce')
            df['year'] = df['week_start'].dt.year
            df['month'] = df['week_start'].dt.month
            df['week_of_year'] = df['week_start'].dt.isocalendar().week
        
        # Crear archivo Excel con múltiples hojas
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = self.exports_dir / f'weekly_sales_updated_{timestamp}.xlsx'
        
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # Hoja 1: Todos los datos
            df.to_excel(writer, sheet_name='Datos_Completos', index=False)
            logger.info("   ✅ Hoja 1: Datos completos agregada")
            
            # Hoja 2: Resumen por tienda (agregación optimizada)
            if 'tienda' in df.columns:
                resumen_tienda = df.groupby(['tienda', 'year', 'month']).agg({
                    'total_venta': 'sum' if 'total_venta' in df.columns else 'sum',
                    'cantidad': 'sum' if 'cantidad' in df.columns else 'sum',
                    'codigo_articulo': 'nunique' if 'codigo_articulo' in df.columns else 'nunique'
                }).round(2)
                resumen_tienda.columns = ['ventas_totales', 'cantidad_total', 'productos_unicos']
                resumen_tienda.to_excel(writer, sheet_name='Resumen_Tienda')
                logger.info("   ✅ Hoja 2: Resumen por tienda agregada")
            
            # Hoja 3: Últimas 8 semanas (filtrado optimizado)
            if 'week_start' in df.columns:
                fecha_max = df['week_start'].max()
                ultimas_8_semanas = df[df['week_start'] >= fecha_max - pd.Timedelta(weeks=8)]
                ultimas_8_semanas.to_excel(writer, sheet_name='Ultimas_8_Semanas', index=False)
                logger.info(f"   ✅ Hoja 3: Últimas 8 semanas ({len(ultimas_8_semanas):,} registros)")
            
            # Hoja 4: Resumen general
            resumen = pd.DataFrame({
                'Métrica': [
                    'Total Registros', 
                    'Total Ventas', 
                    'Total Cantidad', 
                    'Productos Únicos', 
                    'Tiendas',
                    'Fecha Inicio', 
                    'Fecha Fin', 
                    'Semanas Totales'
                ],
                'Valor': [
                    f"{len(df):,}",
                    f"${df['total_venta'].sum():,.2f}" if 'total_venta' in df.columns else "N/A",
                    f"{df['cantidad'].sum():,.0f}" if 'cantidad' in df.columns else "N/A",
                    f"{df['codigo_articulo'].nunique():,}" if 'codigo_articulo' in df.columns else "N/A",
                    ', '.join(df['tienda'].unique()) if 'tienda' in df.columns else "N/A",
                    str(df['week_start'].min().date()) if 'week_start' in df.columns else "N/A",
                    str(df['week_start'].max().date()) if 'week_start' in df.columns else "N/A",
                    f"{df['week_start'].nunique():,}" if 'week_start' in df.columns else "N/A"
                ]
            })
            resumen.to_excel(writer, sheet_name='Resumen_General', index=False)
            logger.info("   ✅ Hoja 4: Resumen general agregado")
        
        logger.info(f"✅ Excel generado: {output_file}")
        return output_file
    
    def generar_excel_consolidado(self):
        """Genera Excel consolidado con todos los datos - OPTIMIZADO"""
        logger.info("="*80)
        logger.info("📊 GENERANDO EXCEL CONSOLIDADO FINAL")
        logger.info("="*80)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file = self.exports_dir / f'reporte_consolidado_{timestamp}.xlsx'
        
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # Weekly Sales
            weekly_file = OUTPUT_FILES['weekly_sales']
            if weekly_file.exists():
                df_weekly = pd.read_csv(weekly_file, low_memory=False)
                df_weekly.to_excel(writer, sheet_name='Weekly_Sales', index=False)
                logger.info(f"   ✅ Weekly Sales: {len(df_weekly):,} registros")
            
            # Inventario
            inventario_file = OUTPUT_FILES['inventario']
            if inventario_file.exists():
                df_inv = pd.read_csv(inventario_file, low_memory=False)
                df_inv.to_excel(writer, sheet_name='Inventario', index=False)
                logger.info(f"   ✅ Inventario: {len(df_inv):,} SKUs")
            
            # Compras
            compras_file = OUTPUT_FILES['compras']
            if compras_file.exists():
                df_compras = pd.read_csv(compras_file, low_memory=False)
                df_compras.to_excel(writer, sheet_name='Compras', index=False)
                logger.info(f"   ✅ Compras: {len(df_compras):,} registros")
            
            # ABC_XYZ (buscar archivo más reciente)
            abc_files = list(self.processed_dir.glob("abc_xyz_*.csv"))
            if abc_files:
                abc_file = sorted(abc_files, key=lambda x: x.stat().st_mtime)[-1]
                df_abc = pd.read_csv(abc_file, low_memory=False)
                df_abc.to_excel(writer, sheet_name='ABC_XYZ', index=False)
                logger.info(f"   ✅ ABC_XYZ: {len(df_abc):,} productos")
            
            # Predicciones (buscar archivo más reciente)
            pred_files = list(self.processed_dir.glob("predicciones_*.csv"))
            if pred_files:
                pred_file = sorted(pred_files, key=lambda x: x.stat().st_mtime)[-1]
                df_pred = pd.read_csv(pred_file, low_memory=False)
                df_pred.to_excel(writer, sheet_name='Predicciones', index=False)
                logger.info(f"   ✅ Predicciones: {len(df_pred):,} productos")
        
        logger.info(f"\n✅ Excel consolidado generado: {output_file}")
        return output_file
    
    def generar_todos_excel(self):
        """Genera todos los archivos Excel finales"""
        logger.info("="*80)
        logger.info("📊 GENERANDO ARCHIVOS EXCEL FINALES")
        logger.info("="*80)
        
        resultados = {}
        
        # Generar Excel de weekly sales
        try:
            resultado = self.generar_excel_weekly_sales()
            resultados['weekly_sales'] = resultado
        except Exception as e:
            logger.error(f"Error generando Excel weekly sales: {e}")
        
        # Generar Excel consolidado
        try:
            resultado = self.generar_excel_consolidado()
            resultados['consolidado'] = resultado
        except Exception as e:
            logger.error(f"Error generando Excel consolidado: {e}")
        
        logger.info("\n✅ GENERACIÓN DE ARCHIVOS EXCEL COMPLETADA")
        return resultados


def main():
    """Función principal"""
    generador = GeneradorExcelFinal()
    resultado = generador.generar_todos_excel()
    return resultado


if __name__ == "__main__":
    main()

