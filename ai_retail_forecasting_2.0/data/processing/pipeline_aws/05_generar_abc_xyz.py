#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SCRIPT 05: GENERACIÓN DE ABC_XYZ (OPTIMIZADO PARA CPU)
=====================================================
Genera análisis ABC_XYZ con estrategias de reorden e inventario real
Optimizado para procesamiento eficiente con múltiples cores
"""

import pandas as pd
import numpy as np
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


class GeneradorABCXYZ:
    """Generador de análisis ABC_XYZ - OPTIMIZADO"""
    
    def __init__(self):
        self.processed_dir = PROCESSED_DIR
        self.exports_dir = EXPORTS_DIR
        self.abc_thresholds = ABC_THRESHOLDS
        self.xyz_thresholds = XYZ_THRESHOLDS
        self.xyz_weights = XYZ_WEIGHTS
        self.estrategias_reorden = ESTRATEGIAS_REORDEN
    
    def cargar_datos(self):
        """Carga datos necesarios para ABC_XYZ - OPTIMIZADO"""
        logger.info("📂 Cargando datos...")
        
        # Cargar weekly_sales
        weekly_file = OUTPUT_FILES['weekly_sales']
        if not weekly_file.exists():
            logger.error(f"❌ No se encuentra {weekly_file}")
            return None, None
        
        df_ventas = pd.read_csv(weekly_file, low_memory=False)
        logger.info(f"   ✅ Ventas: {len(df_ventas):,} registros")
        
        # Cargar inventario
        inventario_file = OUTPUT_FILES['inventario']
        df_inventario = None
        if inventario_file.exists():
            df_inventario = pd.read_csv(inventario_file, low_memory=False)
            logger.info(f"   ✅ Inventario: {len(df_inventario):,} SKUs")
        else:
            logger.warning(f"   ⚠️ No se encuentra inventario: {inventario_file}")
        
        return df_ventas, df_inventario
    
    def calcular_abc(self, df_productos):
        """Calcula clasificación ABC - OPTIMIZADO CON VECTORIZACIÓN"""
        logger.info("📊 Calculando clasificación ABC...")
        
        # Ordenar por ventas totales descendente
        df_productos = df_productos.sort_values('total_venta', ascending=False)
        
        # Calcular porcentaje acumulado (vectorizado)
        df_productos['ventas_acum'] = df_productos['total_venta'].cumsum()
        total_ventas = df_productos['total_venta'].sum()
        df_productos['ventas_acum_pct'] = (df_productos['ventas_acum'] / total_ventas) * 100
        
        # Clasificar ABC (vectorizado con condiciones)
        df_productos['ABC'] = 'C'
        df_productos.loc[df_productos['ventas_acum_pct'] <= self.abc_thresholds['A'], 'ABC'] = 'A'
        mask_b = (
            (df_productos['ventas_acum_pct'] > self.abc_thresholds['A']) & 
            (df_productos['ventas_acum_pct'] <= self.abc_thresholds['B'])
        )
        df_productos.loc[mask_b, 'ABC'] = 'B'
        
        logger.info(f"   ✅ ABC calculado:")
        logger.info(f"      • A: {(df_productos['ABC'] == 'A').sum():,}")
        logger.info(f"      • B: {(df_productos['ABC'] == 'B').sum():,}")
        logger.info(f"      • C: {(df_productos['ABC'] == 'C').sum():,}")
        
        return df_productos
    
    def calcular_xyz(self, df_productos):
        """Calcula clasificación XYZ - OPTIMIZADO CON VECTORIZACIÓN"""
        logger.info("📊 Calculando clasificación XYZ...")
        
        # Calcular CV (coeficiente de variación) - vectorizado
        df_productos['cv'] = df_productos['std_cantidad'] / (df_productos['mean_cantidad'] + 1e-6)
        
        # Normalizar CV (0-1) - vectorizado
        max_cv = df_productos['cv'].max()
        if max_cv > 0:
            df_productos['cv_normalizado'] = df_productos['cv'] / max_cv
        else:
            df_productos['cv_normalizado'] = 0
        
        # Normalizar frecuencia (0-1) - vectorizado
        max_freq = df_productos['frecuencia'].max()
        if max_freq > 0:
            df_productos['frecuencia_normalizada'] = df_productos['frecuencia'] / max_freq
        else:
            df_productos['frecuencia_normalizada'] = 0
        
        # Calcular score XYZ ponderado - vectorizado
        df_productos['xyz_score'] = (
            df_productos['cv_normalizado'] * self.xyz_weights['cv_weight'] +
            df_productos['frecuencia_normalizada'] * self.xyz_weights['frequency_weight']
        )
        
        # Clasificar XYZ - vectorizado
        df_productos['XYZ'] = 'Z'
        df_productos.loc[df_productos['xyz_score'] > self.xyz_thresholds['X'], 'XYZ'] = 'X'
        mask_y = (
            (df_productos['xyz_score'] > self.xyz_thresholds['Y']) & 
            (df_productos['xyz_score'] <= self.xyz_thresholds['X'])
        )
        df_productos.loc[mask_y, 'XYZ'] = 'Y'
        
        logger.info(f"   ✅ XYZ calculado:")
        logger.info(f"      • X: {(df_productos['XYZ'] == 'X').sum():,}")
        logger.info(f"      • Y: {(df_productos['XYZ'] == 'Y').sum():,}")
        logger.info(f"      • Z: {(df_productos['XYZ'] == 'Z').sum():,}")
        
        return df_productos
    
    def generar_abc_xyz(self):
        """Genera análisis completo ABC_XYZ - OPTIMIZADO"""
        logger.info("="*80)
        logger.info("📊 GENERANDO ANÁLISIS ABC_XYZ (OPTIMIZADO PARA CPU)")
        logger.info("="*80)
        
        # Cargar datos
        df_ventas, df_inventario = self.cargar_datos()
        if df_ventas is None:
            return None
        
        # Preparar datos (vectorizado)
        df_ventas['week_start'] = pd.to_datetime(df_ventas['week_start'], errors='coerce')
        
        # Agregar por producto (optimizado con groupby)
        logger.info("📊 Agregando datos por producto...")
        df_productos = df_ventas.groupby('codigo_articulo').agg({
            'cantidad': ['sum', 'mean', 'std', 'count'],
            'total_venta': 'sum',
            'descripcion': 'first',
            'tienda': lambda x: ', '.join(x.unique())
        }).reset_index()
        
        df_productos.columns = [
            'codigo_articulo', 'total_cantidad', 'mean_cantidad', 'std_cantidad',
            'semanas_activas', 'total_venta', 'descripcion', 'tiendas'
        ]
        
        # Calcular frecuencia (semanas con ventas / semanas totales) - vectorizado
        semanas_totales = df_ventas['week_start'].nunique()
        df_productos['frecuencia'] = df_productos['semanas_activas'] / semanas_totales
        
        # Calcular ABC
        df_productos = self.calcular_abc(df_productos)
        
        # Calcular XYZ
        df_productos = self.calcular_xyz(df_productos)
        
        # Combinar ABC-XYZ (vectorizado)
        df_productos['ABC_XYZ'] = df_productos['ABC'] + df_productos['XYZ']
        
        # Agregar inventario si está disponible (usando map para mejor rendimiento)
        if df_inventario is not None:
            df_inventario = df_inventario.set_index('codigo_articulo')
            df_productos['stock_avenida'] = df_productos['codigo_articulo'].map(
                df_inventario.get('existencias_avenida', pd.Series())
            ).fillna(0)
            df_productos['stock_oratorio'] = df_productos['codigo_articulo'].map(
                df_inventario.get('existencias_oratorio', pd.Series())
            ).fillna(0)
            df_productos['stock_total'] = df_productos['stock_avenida'] + df_productos['stock_oratorio']
        
        # Ordenar por ABC y ventas
        df_productos = df_productos.sort_values(['ABC', 'total_venta'], ascending=[True, False])
        
        # Guardar CSV
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file_csv = self.processed_dir / f"abc_xyz_{timestamp}.csv"
        df_productos.to_csv(output_file_csv, index=False, encoding='utf-8')
        logger.info(f"\n✅ Guardado CSV: {output_file_csv}")
        
        # Guardar Excel con formato (optimizado)
        output_file_excel = self.exports_dir / f"ABC_XYZ_ADVANCED_GENERAL_{timestamp}.xlsx"
        with pd.ExcelWriter(output_file_excel, engine='openpyxl') as writer:
            df_productos.to_excel(writer, sheet_name='RESUMEN_GENERAL', index=False)
            
            # Hojas por clasificación ABC
            for abc in ['A', 'B', 'C']:
                df_abc = df_productos[df_productos['ABC'] == abc]
                if not df_abc.empty:
                    df_abc.to_excel(writer, sheet_name=f'ABC_{abc}', index=False)
        
        logger.info(f"✅ Guardado Excel: {output_file_excel}")
        
        # Estadísticas finales
        logger.info("\n📊 ESTADÍSTICAS FINALES:")
        logger.info(f"   • Total productos: {len(df_productos):,}")
        for abc in ['A', 'B', 'C']:
            for xyz in ['X', 'Y', 'Z']:
                count = len(df_productos[(df_productos['ABC'] == abc) & (df_productos['XYZ'] == xyz)])
                if count > 0:
                    logger.info(f"   • {abc}{xyz}: {count:,} productos")
        
        return df_productos


def main():
    """Función principal"""
    generador = GeneradorABCXYZ()
    resultado = generador.generar_abc_xyz()
    return resultado


if __name__ == "__main__":
    main()

