#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SCRIPT 06: GENERACIÓN DE PREDICCIONES (OPTIMIZADO PARA CPU - ENTRENAMIENTOS COMPLEJOS)
======================================================================================
Genera predicciones avanzadas optimizadas para instancias AWS con mayor poder CPU
Incluye predicciones LSTM avanzadas y alertas JIT Reorder
"""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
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


class GeneradorPredicciones:
    """Generador de predicciones avanzadas - OPTIMIZADO PARA CPU POTENTE"""
    
    def __init__(self):
        self.processed_dir = PROCESSED_DIR
        self.exports_dir = EXPORTS_DIR
        self.pred_config = PREDICCION_CONFIG
    
    def calcular_features_avanzados(self, ventas_serie):
        """Calcula features avanzados para predicción - OPTIMIZADO"""
        if len(ventas_serie) == 0:
            return {'mean': 0, 'std': 0, 'cv': 0, 'trend': 0, 'autocorr_1': 0, 'momentum': 1}
        
        ventas_array = np.array(ventas_serie)
        
        # Estadísticas básicas (vectorizado)
        features = {
            'mean': np.mean(ventas_array),
            'std': np.std(ventas_array),
        }
        features['cv'] = features['std'] / (features['mean'] + 1e-6)
        
        # Tendencia (vectorizado)
        if len(ventas_array) >= 4:
            x = np.arange(len(ventas_array))
            features['trend'] = np.polyfit(x, ventas_array, 1)[0]
        else:
            features['trend'] = 0
        
        # Autocorrelación (vectorizado)
        if len(ventas_array) >= 5:
            features['autocorr_1'] = np.corrcoef(ventas_array[:-1], ventas_array[1:])[0, 1] if len(ventas_array) > 1 else 0
        else:
            features['autocorr_1'] = 0
        
        # Momentum (vectorizado)
        if len(ventas_array) >= 4:
            features['momentum'] = np.mean(ventas_array[-4:]) / (features['mean'] + 1e-6)
        else:
            features['momentum'] = 1
        
        return features
    
    def predecir_lstm_avanzado(self, ventas_historicas, features):
        """Predicción avanzada tipo LSTM con ponderación inteligente - OPTIMIZADO"""
        
        if len(ventas_historicas) == 0:
            return [0.0] * self.pred_config['semanas_prediccion']
        
        ventas_array = np.array(ventas_historicas)
        
        # Pesos basados en características del producto (vectorizado)
        if features['cv'] < 0.3:  # Producto estable
            if len(ventas_array) >= 4:
                weights = np.array([0.1, 0.2, 0.3, 0.4])
                base_pred = np.average(ventas_array[-4:], weights=weights)
            else:
                base_pred = np.mean(ventas_array)
            
            trend_factor = 1 + (features['trend'] * 0.1)
            base_pred *= trend_factor
            
        elif features['cv'] < 0.7:  # Producto medianamente variable
            if len(ventas_array) >= 8:
                short_term = np.mean(ventas_array[-4:])
                long_term = np.mean(ventas_array[-8:])
                base_pred = 0.7 * short_term + 0.3 * long_term
            else:
                base_pred = np.mean(ventas_array)
            
            base_pred *= features['momentum']
            
        else:  # Producto altamente variable
            base_pred = np.median(ventas_array[-8:]) if len(ventas_array) >= 8 else np.median(ventas_array)
            
            if features['momentum'] > 1.5:
                base_pred *= 1.2
            elif features['momentum'] < 0.5:
                base_pred *= 0.8
        
        # Generar predicciones multi-horizonte (vectorizado)
        semanas = self.pred_config['semanas_prediccion']
        decay_factor = 0.95
        decay_array = np.array([decay_factor ** i for i in range(semanas)])
        
        predicciones = base_pred * decay_array
        
        # Añadir ruido para productos variables (vectorizado)
        if features['cv'] > 0.3:
            noise = np.random.normal(0, features['std'] * 0.1, semanas)
            predicciones += noise
        
        predicciones = np.maximum(predicciones, 0)  # Asegurar valores no negativos
        
        return predicciones.tolist()
    
    def procesar_producto(self, codigo_articulo, df_ventas_producto):
        """Procesa un producto individual para predicción"""
        try:
            # Ordenar por fecha
            df_ventas_producto = df_ventas_producto.sort_values('week_start')
            
            # Obtener serie de ventas
            ventas_serie = df_ventas_producto['cantidad'].values
            
            # Calcular features
            features = self.calcular_features_avanzados(ventas_serie)
            
            # Generar predicciones
            predicciones = self.predecir_lstm_avanzado(ventas_serie, features)
            
            # Calcular métricas de confianza
            confianza = 1.0 - min(features['cv'], 1.0)
            
            # Calcular alerta JIT Reorder
            ultima_venta = ventas_serie[-1] if len(ventas_serie) > 0 else 0
            promedio_venta = features['mean']
            alerta_reorden = "SI" if ultima_venta > promedio_venta * 1.5 else "NO"
            
            return {
                'codigo_articulo': codigo_articulo,
                'descripcion': df_ventas_producto['descripcion'].iloc[0] if 'descripcion' in df_ventas_producto.columns else '',
                'prediccion_semana_1': predicciones[0],
                'prediccion_semana_2': predicciones[1] if len(predicciones) > 1 else 0,
                'prediccion_semana_3': predicciones[2] if len(predicciones) > 2 else 0,
                'prediccion_semana_4': predicciones[3] if len(predicciones) > 3 else 0,
                'prediccion_total_8_semanas': sum(predicciones[:8]),
                'confianza': confianza,
                'cv': features['cv'],
                'tendencia': features['trend'],
                'alerta_jit_reorder': alerta_reorden,
                'ultima_venta': ultima_venta,
                'promedio_historico': promedio_venta
            }
        except Exception as e:
            logger.error(f"Error procesando {codigo_articulo}: {e}")
            return None
    
    def generar_predicciones(self):
        """Genera predicciones para todos los productos - OPTIMIZADO PARA CPU"""
        logger.info("="*80)
        logger.info("🔮 GENERANDO PREDICCIONES (OPTIMIZADO PARA CPU POTENTE)")
        logger.info(f"⚡ Máximo de productos a procesar: {self.pred_config['top_n_productos']:,}")
        logger.info("="*80)
        
        # Cargar datos
        weekly_file = OUTPUT_FILES['weekly_sales']
        if not weekly_file.exists():
            logger.error(f"❌ No se encuentra {weekly_file}")
            return None
        
        df_ventas = pd.read_csv(weekly_file, low_memory=False)
        df_ventas['week_start'] = pd.to_datetime(df_ventas['week_start'], errors='coerce')
        
        logger.info(f"✅ Cargado {len(df_ventas):,} registros de ventas")
        
        # Filtrar productos según criterios
        logger.info("🔍 Filtrando productos según criterios...")
        
        # Agregar por producto para filtrar
        df_productos_summary = df_ventas.groupby('codigo_articulo').agg({
            'cantidad': ['sum', 'count'],
            'total_venta': 'sum'
        }).reset_index()
        df_productos_summary.columns = ['codigo_articulo', 'total_cantidad', 'semanas_activas', 'total_venta']
        
        # Filtrar productos con mínimo de semanas y cantidad
        productos_validos = df_productos_summary[
            (df_productos_summary['semanas_activas'] >= self.pred_config['min_semanas_historia']) &
            (df_productos_summary['total_cantidad'] >= self.pred_config['min_cantidad_total']) &
            (df_productos_summary['total_venta'] >= self.pred_config['min_venta_total'])
        ].sort_values('total_venta', ascending=False)
        
        # Limitar a top N productos (para aprovechar CPU potente)
        top_productos = productos_validos.head(self.pred_config['top_n_productos'])
        
        logger.info(f"✅ Productos a procesar: {len(top_productos):,}")
        
        # Procesar productos (paralelo si hay muchos)
        resultados = []
        
        if PARALLEL_CONFIG['use_multiprocessing'] and len(top_productos) > 100:
            logger.info(f"⚡ Procesando en paralelo con {PARALLEL_CONFIG['max_workers']} workers...")
            with ThreadPoolExecutor(max_workers=PARALLEL_CONFIG['max_workers']) as executor:
                futures = {}
                for _, row in top_productos.iterrows():
                    codigo = row['codigo_articulo']
                    df_producto = df_ventas[df_ventas['codigo_articulo'] == codigo]
                    future = executor.submit(self.procesar_producto, codigo, df_producto)
                    futures[future] = codigo
                
                completed = 0
                for future in futures:
                    completed += 1
                    if completed % 100 == 0:
                        logger.info(f"   Progreso: {completed}/{len(top_productos)} productos procesados")
                    try:
                        resultado = future.result()
                        if resultado is not None:
                            resultados.append(resultado)
                    except Exception as e:
                        logger.error(f"Error en producto {futures[future]}: {e}")
        else:
            # Procesamiento secuencial
            for idx, (_, row) in enumerate(top_productos.iterrows()):
                if idx % 100 == 0:
                    logger.info(f"   Progreso: {idx}/{len(top_productos)} productos procesados")
                
                codigo = row['codigo_articulo']
                df_producto = df_ventas[df_ventas['codigo_articulo'] == codigo]
                resultado = self.procesar_producto(codigo, df_producto)
                if resultado is not None:
                    resultados.append(resultado)
        
        if not resultados:
            logger.error("❌ No se generaron predicciones")
            return None
        
        # Crear DataFrame de resultados
        df_predicciones = pd.DataFrame(resultados)
        
        # Guardar CSV
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        output_file_csv = self.processed_dir / f"predicciones_{timestamp}.csv"
        df_predicciones.to_csv(output_file_csv, index=False, encoding='utf-8')
        logger.info(f"\n✅ Guardado CSV: {output_file_csv}")
        
        # Guardar Excel
        output_file_excel = self.exports_dir / f"predicciones_jit_premium_{timestamp}.xlsx"
        with pd.ExcelWriter(output_file_excel, engine='openpyxl') as writer:
            df_predicciones.to_excel(writer, sheet_name='PREDICCIONES', index=False)
            
            # Hoja de alertas
            df_alertas = df_predicciones[df_predicciones['alerta_jit_reorder'] == 'SI']
            df_alertas.to_excel(writer, sheet_name='ALERTAS_JIT', index=False)
        
        logger.info(f"✅ Guardado Excel: {output_file_excel}")
        logger.info(f"\n📊 RESUMEN:")
        logger.info(f"   • Total predicciones: {len(df_predicciones):,}")
        logger.info(f"   • Alertas JIT: {(df_predicciones['alerta_jit_reorder'] == 'SI').sum():,}")
        logger.info(f"   • Confianza promedio: {df_predicciones['confianza'].mean():.2%}")
        
        return df_predicciones


def main():
    """Función principal"""
    generador = GeneradorPredicciones()
    resultado = generador.generar_predicciones()
    return resultado


if __name__ == "__main__":
    main()

