#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SCRIPT 02: PROCESAMIENTO DE INVENTARIO (OPTIMIZADO PARA CPU)
=============================================================
Procesa archivos de inventario de ambas tiendas y genera CSV unificado
Optimizado para procesamiento eficiente con múltiples cores
"""

import pandas as pd
import numpy as np
from pathlib import Path
import warnings
import logging
import sys
from concurrent.futures import ThreadPoolExecutor

sys.path.append(str(Path(__file__).parent))
from config import *

warnings.filterwarnings('ignore')

logging.basicConfig(
    level=getattr(logging, LOG_CONFIG['level']),
    format=LOG_CONFIG['format']
)
logger = logging.getLogger(__name__)


class ProcesadorInventario:
    """Procesador de inventarios de ambas tiendas - OPTIMIZADO"""
    
    def __init__(self):
        self.raw_inventory_dir = RAW_INVENTORY_DIR
        self.processed_dir = PROCESSED_DIR
        self.inventory_files = INVENTORY_FILES
    
    def procesar_archivo_inventario(self, archivo_path: Path, tienda: str):
        """Procesa un archivo de inventario específico - OPTIMIZADO"""
        logger.info(f"\n📂 Procesando inventario: {tienda}")
        
        if not archivo_path.exists():
            logger.warning(f"⚠️ Archivo no encontrado: {archivo_path}")
            return None
        
        try:
            # Para AVENIDA, necesita leer con header en fila 3
            if 'avenida' in archivo_path.name.lower():
                df_raw = pd.read_excel(archivo_path, header=None, engine='openpyxl')
                
                # Buscar fila con "Clave"
                header_row = None
                for i in range(min(10, len(df_raw))):
                    if pd.notna(df_raw.iloc[i, 0]) and str(df_raw.iloc[i, 0]).strip() == 'Clave':
                        header_row = i
                        break
                
                if header_row is not None:
                    df = pd.read_excel(archivo_path, header=header_row, engine='openpyxl')
                    df = df.iloc[1:].copy()
                else:
                    df = pd.read_excel(archivo_path, header=3, engine='openpyxl')
                    df = df.iloc[1:].copy()
                
                # Columnas específicas de AVENIDA
                sku_col = df.columns[0]  # "Clave"
                desc_col = df.columns[2] if len(df.columns) > 2 else None  # "Descripción"
                
                # Buscar columna de existencias (última columna numérica con valores positivos)
                qty_col = None
                for col in reversed(df.columns):
                    if pd.api.types.is_numeric_dtype(df[col]):
                        if df[col].sum() > 0:
                            qty_col = col
                            break
                
                if not qty_col:
                    qty_col = df.columns[17] if len(df.columns) > 17 else None
                
            else:
                # Para ORATORIO, leer normalmente
                df = pd.read_excel(archivo_path, engine='openpyxl')
                
                # Buscar columnas por patrones (vectorizado)
                sku_col = None
                desc_col = None
                qty_col = None
                
                for col in df.columns:
                    col_lower = str(col).lower()
                    if 'clave' in col_lower or 'codigo' in col_lower or 'sku' in col_lower:
                        sku_col = col
                    elif 'desc' in col_lower:
                        desc_col = col
                    elif 'exis' in col_lower or 'stock' in col_lower or 'cantidad' in col_lower:
                        qty_col = col
                
                # Si no se encontraron por nombre, buscar por posición/tipo
                if not sku_col:
                    sku_col = df.columns[0]
                
                if not qty_col:
                    for col in df.columns:
                        if pd.api.types.is_numeric_dtype(df[col]):
                            if df[col].sum() > 0:
                                qty_col = col
                                break
                
                if not desc_col:
                    for col in df.columns:
                        if col != sku_col and col != qty_col:
                            if df[col].dtype == 'object':
                                desc_col = col
                                break
            
            # Crear DataFrame limpio (operaciones vectorizadas)
            df_clean = pd.DataFrame()
            df_clean['codigo_articulo'] = df[sku_col].astype(str).str.strip()
            
            if qty_col:
                df_clean['existencias'] = pd.to_numeric(df[qty_col], errors='coerce').fillna(0)
                # Filtrar valores irrazonables (vectorizado)
                max_reasonable = 1000000
                df_clean.loc[df_clean['existencias'] > max_reasonable, 'existencias'] = 0
            else:
                df_clean['existencias'] = 0
            
            if desc_col:
                df_clean['descripcion'] = df[desc_col].astype(str).str.strip()
            else:
                df_clean['descripcion'] = ''
            
            # Filtrar registros válidos (vectorizado)
            mask_valido = (
                df_clean['codigo_articulo'].notna() &
                (df_clean['codigo_articulo'] != 'nan') &
                (df_clean['codigo_articulo'] != '')
            )
            df_clean = df_clean[mask_valido].copy()
            
            # Corregir existencias negativas (vectorizado)
            df_clean.loc[df_clean['existencias'] < 0, 'existencias'] = 0
            
            logger.info(f"   ✅ {len(df_clean):,} SKUs procesados")
            logger.info(f"   ✅ Columnas detectadas: SKU={sku_col}, Existencias={qty_col}, Desc={desc_col}")
            
            return df_clean
            
        except Exception as e:
            logger.error(f"   ❌ Error procesando {tienda}: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def procesar_inventario(self):
        """Procesa inventarios de ambas tiendas y genera CSV unificado - OPTIMIZADO"""
        logger.info("="*80)
        logger.info("📦 PROCESANDO INVENTARIOS (OPTIMIZADO PARA CPU)")
        logger.info("="*80)
        
        inventarios_por_tienda = {}
        
        # Procesar inventarios en paralelo si hay múltiples
        if PARALLEL_CONFIG['use_multiprocessing'] and len(self.inventory_files) > 1:
            with ThreadPoolExecutor(max_workers=min(2, PARALLEL_CONFIG['max_workers'])) as executor:
                future_to_tienda = {
                    executor.submit(self.procesar_archivo_inventario, archivo_path, tienda): tienda
                    for tienda, archivo_path in self.inventory_files.items()
                }
                
                for future in future_to_tienda:
                    tienda = future_to_tienda[future]
                    try:
                        df_inv = future.result()
                        if df_inv is not None:
                            inventarios_por_tienda[tienda] = df_inv
                    except Exception as e:
                        logger.error(f"Error procesando {tienda}: {e}")
        else:
            # Procesamiento secuencial
            for tienda, archivo_path in self.inventory_files.items():
                df_inv = self.procesar_archivo_inventario(archivo_path, tienda)
                if df_inv is not None:
                    inventarios_por_tienda[tienda] = df_inv
        
        if not inventarios_por_tienda:
            logger.error("❌ No se pudieron procesar inventarios")
            return None
        
        # Unificar inventarios (optimizado)
        logger.info("\n📊 UNIFICANDO INVENTARIOS...")
        
        # Obtener todos los SKUs únicos (más eficiente con set union)
        todos_skus = set()
        for df_inv in inventarios_por_tienda.values():
            todos_skus.update(df_inv['codigo_articulo'].unique())
        
        logger.info(f"   Total SKUs únicos: {len(todos_skus):,}")
        
        # Crear DataFrame unificado
        df_unificado = pd.DataFrame()
        df_unificado['codigo_articulo'] = sorted(todos_skus)
        
        # Agregar existencias por tienda (usando map para mejor rendimiento)
        for tienda in TIENDAS:
            if tienda in inventarios_por_tienda:
                df_tienda = inventarios_por_tienda[tienda].set_index('codigo_articulo')
                df_unificado[f'existencias_{tienda.lower()}'] = df_unificado['codigo_articulo'].map(
                    df_tienda['existencias']
                ).fillna(0)
            else:
                df_unificado[f'existencias_{tienda.lower()}'] = 0
        
        # Calcular total (vectorizado)
        df_unificado['existencias_total'] = (
            df_unificado['existencias_avenida'] + 
            df_unificado['existencias_oratorio']
        )
        
        # Agregar descripción (preferir de ORATORIO, luego AVENIDA)
        descripciones = {}
        for tienda in ['ORATORIO', 'AVENIDA']:
            if tienda in inventarios_por_tienda:
                df_tienda = inventarios_por_tienda[tienda].set_index('codigo_articulo')
                for sku, desc in df_tienda['descripcion'].items():
                    if sku not in descripciones or not descripciones[sku]:
                        descripciones[sku] = desc
        
        df_unificado['descripcion'] = df_unificado['codigo_articulo'].map(descripciones).fillna('')
        
        # Ordenar por código
        df_unificado = df_unificado.sort_values('codigo_articulo').reset_index(drop=True)
        
        # Columnas finales en orden
        columnas_finales = COLUMNS_INVENTARIO
        df_final = df_unificado[columnas_finales].copy()
        
        # Validaciones
        logger.info("\n📊 VALIDACIÓN DE INVENTARIO:")
        logger.info(f"   • Total SKUs: {len(df_final):,}")
        logger.info(f"   • SKUs con stock en AVENIDA: {(df_final['existencias_avenida'] > 0).sum():,}")
        logger.info(f"   • SKUs con stock en ORATORIO: {(df_final['existencias_oratorio'] > 0).sum():,}")
        logger.info(f"   • SKUs con stock total > 0: {(df_final['existencias_total'] > 0).sum():,}")
        logger.info(f"   • Stock total AVENIDA: {df_final['existencias_avenida'].sum():,.0f}")
        logger.info(f"   • Stock total ORATORIO: {df_final['existencias_oratorio'].sum():,.0f}")
        logger.info(f"   • Stock total consolidado: {df_final['existencias_total'].sum():,.0f}")
        
        # Guardar CSV
        output_file = OUTPUT_FILES['inventario']
        df_final.to_csv(output_file, index=False, encoding='utf-8')
        logger.info(f"\n✅ Guardado: {output_file}")
        
        return df_final


def main():
    """Función principal"""
    procesador = ProcesadorInventario()
    resultado = procesador.procesar_inventario()
    return resultado


if __name__ == "__main__":
    main()

