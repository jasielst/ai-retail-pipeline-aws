#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SCRIPT 03: PROCESAMIENTO DE ARCHIVOS DE COMPRAS (OPTIMIZADO PARA CPU)
======================================================================
Procesa archivos de compras y genera CSV consolidado
Optimizado con procesamiento eficiente y reglas críticas de extracción
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
import warnings
import logging
import re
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


class ProcesadorCompras:
    """Procesador de archivos de compras - OPTIMIZADO"""
    
    def __init__(self):
        self.raw_compras_dir = RAW_COMPRAS_DIR
        self.processed_dir = PROCESSED_DIR
        self.compras_files = COMPRAS_FILES
    
    def extraer_sku_y_descripcion(self, text: str) -> tuple:
        """Extrae SKU y descripción de texto combinado - REGLA CRÍTICA"""
        if pd.isna(text) or not text:
            return "", ""
            
        text = str(text).strip()
        
        # REGLA CRÍTICA 1: Buscar patrón [SKU] Descripción
        match = re.search(r'\[([^\]]+)\]\s*(.+)', text)
        if match:
            sku = match.group(1).strip()
            description = match.group(2).strip()
            return sku, description
        
        # REGLA CRÍTICA 2: Buscar código al inicio
        match = re.match(r'^([A-Z0-9\-]+)\s+(.+)', text)
        if match:
            return match.group(1).strip(), match.group(2).strip()
            
        return "", text
    
    def extraer_proveedor_info(self, text: str) -> tuple:
        """Extrae código y nombre del proveedor - REGLA CRÍTICA"""
        if pd.isna(text) or not text:
            return "", ""
            
        text = str(text).strip()
        
        # REGLA CRÍTICA: Buscar patrón [codigo] nombre
        match = re.search(r'\[(\d+)\]\s*(.+)', text)
        if match:
            codigo = match.group(1).strip()
            nombre = match.group(2).strip()
            return codigo, nombre
            
        return "", text
    
    def limpiar_precio(self, value) -> float:
        """Limpia y convierte precio a float - REGLA CRÍTICA"""
        if pd.isna(value):
            return 0.0
            
        if isinstance(value, (int, float)):
            return float(value)
            
        text = str(value).strip()
        text = text.replace('$', '').replace(',', '').replace(' ', '')
        
        try:
            return float(text)
        except:
            return 0.0
    
    def leer_archivo_compra(self, file_path: Path):
        """Lee archivo de compra detectando automáticamente el formato - REGLAS CRÍTICAS"""
        logger.info(f"\n📂 Leyendo archivo: {file_path.name}")
        
        try:
            # Leer sin header para analizar estructura
            df_raw = pd.read_excel(file_path, header=None, engine='openpyxl')
            logger.info(f"   Dimensiones: {df_raw.shape[0]} filas x {df_raw.shape[1]} columnas")
            
            records = []
            current_purchase = None
            
            # REGLA CRÍTICA: Buscar inicio de datos (saltar headers)
            start_row = 4  # Empezar desde fila 4 (después de headers)
            
            logger.info(f"   Iniciando lectura desde fila {start_row}")
            
            # Procesar filas (vectorizado donde sea posible)
            for idx in range(start_row, len(df_raw)):
                row = df_raw.iloc[idx]
                col_a = row.iloc[0] if df_raw.shape[1] > 0 else None
                
                if pd.isna(col_a):
                    continue
                
                col_a_str = str(col_a).upper().strip()
                
                # REGLA CRÍTICA 1: Detectar nueva compra (fecha en columna A)
                fecha_compra = None
                if col_a_str != 'PZA':
                    # Intentar parsear como fecha
                    try:
                        if isinstance(col_a, (pd.Timestamp, datetime)):
                            fecha_compra = col_a
                        else:
                            fecha_compra = pd.to_datetime(col_a)
                    except:
                        pass
                    
                    if fecha_compra is not None:
                        # REGLA CRÍTICA 2: Extraer proveedor (en columna G/6)
                        proveedor_text = ""
                        if df_raw.shape[1] > 6 and pd.notna(row.iloc[6]):
                            proveedor_text = str(row.iloc[6])
                        
                        proveedor_codigo, proveedor_nombre = self.extraer_proveedor_info(proveedor_text)
                        
                        total = 0.0
                        
                        current_purchase = {
                            'fecha': fecha_compra,
                            'proveedor_codigo': proveedor_codigo,
                            'proveedor_nombre': proveedor_nombre,
                            'total': total
                        }
                
                # REGLA CRÍTICA 3: Detectar línea de producto (PZA en columna A)
                elif col_a_str == 'PZA' and current_purchase:
                    # REGLA CRÍTICA 4: Cantidad en columna B (índice 1)
                    cantidad = 1
                    if df_raw.shape[1] > 1 and pd.notna(row.iloc[1]):
                        try:
                            cantidad = int(float(row.iloc[1]))
                        except:
                            cantidad = 1
                    
                    # REGLA CRÍTICA 5: SKU y descripción en columna D (índice 3)
                    sku_desc = ""
                    if df_raw.shape[1] > 3 and pd.notna(row.iloc[3]):
                        sku_desc = str(row.iloc[3])
                    
                    sku, descripcion = self.extraer_sku_y_descripcion(sku_desc)
                    
                    # REGLA CRÍTICA 6: Precio unitario - buscar en varias columnas posibles (18-26)
                    precio = 0.0
                    for col_idx in range(18, min(27, df_raw.shape[1])):
                        if pd.notna(row.iloc[col_idx]):
                            precio_temp = self.limpiar_precio(row.iloc[col_idx])
                            if precio_temp > 0:
                                precio = precio_temp
                                break
                    
                    if sku:
                        records.append({
                            'fecha': current_purchase['fecha'],
                            'proveedor_codigo': current_purchase['proveedor_codigo'],
                            'proveedor_nombre': current_purchase['proveedor_nombre'],
                            'sku': sku,
                            'descripcion': descripcion,
                            'cantidad': cantidad,
                            'precio_unitario': precio,
                            'total_compra': current_purchase['total']
                        })
            
            df_records = pd.DataFrame(records)
            
            if not df_records.empty and 'fecha' in df_records.columns:
                df_records['fecha'] = pd.to_datetime(df_records['fecha'])
                df_records['fecha_str'] = df_records['fecha'].dt.strftime('%d/%m/%Y')
            
            logger.info(f"   ✅ Extraídos {len(df_records):,} registros de compra")
            logger.info(f"   ✅ SKUs únicos: {df_records['sku'].nunique() if not df_records.empty else 0}")
            logger.info(f"   ✅ Proveedores únicos: {df_records['proveedor_nombre'].nunique() if not df_records.empty else 0}")
            
            return df_records
            
        except Exception as e:
            logger.error(f"   ❌ Error leyendo archivo: {e}")
            import traceback
            traceback.print_exc()
            return pd.DataFrame()
    
    def procesar_compras(self):
        """Procesa los archivos de compras y genera CSV consolidado - OPTIMIZADO"""
        logger.info("="*80)
        logger.info("🛒 PROCESANDO ARCHIVOS DE COMPRAS (OPTIMIZADO PARA CPU)")
        logger.info("="*80)
        
        todos_los_registros = []
        
        # Procesar archivos en paralelo si hay múltiples
        if PARALLEL_CONFIG['use_multiprocessing'] and len(self.compras_files) > 1:
            with ThreadPoolExecutor(max_workers=min(2, PARALLEL_CONFIG['max_workers'])) as executor:
                future_to_tienda = {
                    executor.submit(self.leer_archivo_compra, archivo_path): tienda
                    for tienda, archivo_path in self.compras_files.items()
                    if archivo_path.exists()
                }
                
                for future in future_to_tienda:
                    tienda = future_to_tienda[future]
                    try:
                        df_compra = future.result()
                        if not df_compra.empty:
                            df_compra['fuente'] = tienda
                            todos_los_registros.append(df_compra)
                    except Exception as e:
                        logger.error(f"Error procesando {tienda}: {e}")
        else:
            # Procesamiento secuencial
            for tienda, archivo_path in self.compras_files.items():
                if not archivo_path.exists():
                    logger.warning(f"⚠️ Archivo no encontrado: {archivo_path}")
                    continue
                
                df_compra = self.leer_archivo_compra(archivo_path)
                
                if not df_compra.empty:
                    # Agregar fuente (tienda del archivo)
                    fuente = tienda
                    df_compra['fuente'] = fuente
                    todos_los_registros.append(df_compra)
        
        if not todos_los_registros:
            logger.error("❌ No se pudieron extraer datos de compras")
            return None
        
        # Consolidar todos los registros (optimizado)
        df_compras_consolidado = pd.concat(todos_los_registros, ignore_index=True)
        
        # Ordenar por fecha, proveedor, SKU
        df_compras_consolidado = df_compras_consolidado.sort_values(
            ['fecha', 'proveedor_nombre', 'sku']
        ).reset_index(drop=True)
        
        # Columnas finales en orden
        columnas_finales = COLUMNS_COMPRAS
        df_final = df_compras_consolidado[columnas_finales].copy()
        
        # Validaciones
        logger.info("\n📊 VALIDACIÓN DE DATOS:")
        logger.info(f"   • Total registros: {len(df_final):,}")
        logger.info(f"   • SKUs únicos: {df_final['sku'].nunique():,}")
        logger.info(f"   • Proveedores únicos: {df_final['proveedor_nombre'].nunique():,}")
        logger.info(f"   • Rango de fechas: {df_final['fecha'].min().date()} a {df_final['fecha'].max().date()}")
        logger.info(f"   • Registros con precio > 0: {(df_final['precio_unitario'] > 0).sum():,}")
        logger.info(f"   • Registros con SKU válido: {(df_final['sku'] != '').sum():,}")
        
        # Guardar CSV
        output_file = OUTPUT_FILES['compras']
        df_final.to_csv(output_file, index=False, encoding='utf-8')
        logger.info(f"\n✅ Guardado: {output_file}")
        
        return df_final


def main():
    """Función principal"""
    procesador = ProcesadorCompras()
    resultado = procesador.procesar_compras()
    return resultado


if __name__ == "__main__":
    main()

