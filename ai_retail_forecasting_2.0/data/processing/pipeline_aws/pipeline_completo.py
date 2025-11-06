#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PIPELINE COMPLETO - ORQUESTADOR PRINCIPAL (OPTIMIZADO PARA CPU)
================================================================
Ejecuta todos los scripts del pipeline en orden
Optimizado para aprovechar instancias AWS con mayor poder de CPU
"""

import sys
import logging
from pathlib import Path
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')

# Agregar path para importar módulos
sys.path.append(str(Path(__file__).parent))
from config import *

# Configurar logging
timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
log_file = LOGS_DIR / f"pipeline_{timestamp}.log"
logging.basicConfig(
    level=getattr(logging, LOG_CONFIG['level']),
    format=LOG_CONFIG['format'],
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def ejecutar_pipeline_completo():
    """Ejecuta el pipeline completo de procesamiento - OPTIMIZADO"""
    logger.info("="*80)
    logger.info("🚀 INICIANDO PIPELINE COMPLETO DE PROCESAMIENTO (OPTIMIZADO PARA CPU)")
    logger.info(f"⚡ Workers paralelos: {PARALLEL_CONFIG['max_workers']}")
    logger.info(f"📝 Log guardado en: {log_file}")
    logger.info("="*80)
    
    resultados = {}
    errores = []
    
    try:
        # PASO 1: Extracción de datos XLSX
        logger.info("\n" + "="*80)
        logger.info("PASO 1/7: EXTRACCIÓN DE DATOS XLSX")
        logger.info("="*80)
        try:
            from importlib import import_module
            module = import_module('01_extraccion_xlsx')
            resultado = module.main()
            resultados['extraccion'] = resultado
            logger.info("✅ PASO 1 COMPLETADO")
        except Exception as e:
            logger.error(f"❌ Error en PASO 1: {e}")
            errores.append(('PASO 1: Extracción XLSX', str(e)))
            import traceback
            traceback.print_exc()
        
        # PASO 2: Procesamiento de Inventario
        logger.info("\n" + "="*80)
        logger.info("PASO 2/7: PROCESAMIENTO DE INVENTARIO")
        logger.info("="*80)
        try:
            module = import_module('02_procesar_inventario')
            resultado = module.main()
            resultados['inventario'] = resultado
            logger.info("✅ PASO 2 COMPLETADO")
        except Exception as e:
            logger.error(f"❌ Error en PASO 2: {e}")
            errores.append(('PASO 2: Procesamiento Inventario', str(e)))
            import traceback
            traceback.print_exc()
        
        # PASO 3: Procesamiento de Compras
        logger.info("\n" + "="*80)
        logger.info("PASO 3/7: PROCESAMIENTO DE COMPRAS")
        logger.info("="*80)
        try:
            module = import_module('03_procesar_compras')
            resultado = module.main()
            resultados['compras'] = resultado
            logger.info("✅ PASO 3 COMPLETADO")
        except Exception as e:
            logger.error(f"❌ Error en PASO 3: {e}")
            errores.append(('PASO 3: Procesamiento Compras', str(e)))
            import traceback
            traceback.print_exc()
        
        # PASO 4: Generación de Weekly Sales
        logger.info("\n" + "="*80)
        logger.info("PASO 4/7: GENERACIÓN DE WEEKLY_SALES")
        logger.info("="*80)
        try:
            module = import_module('04_generar_weekly_sales')
            resultado = module.main()
            resultados['weekly_sales'] = resultado
            logger.info("✅ PASO 4 COMPLETADO")
        except Exception as e:
            logger.error(f"❌ Error en PASO 4: {e}")
            errores.append(('PASO 4: Generación Weekly Sales', str(e)))
            import traceback
            traceback.print_exc()
        
        # PASO 5: Generación de ABC_XYZ
        logger.info("\n" + "="*80)
        logger.info("PASO 5/7: GENERACIÓN DE ABC_XYZ")
        logger.info("="*80)
        try:
            module = import_module('05_generar_abc_xyz')
            resultado = module.main()
            resultados['abc_xyz'] = resultado
            logger.info("✅ PASO 5 COMPLETADO")
        except Exception as e:
            logger.error(f"❌ Error en PASO 5: {e}")
            errores.append(('PASO 5: Generación ABC_XYZ', str(e)))
            import traceback
            traceback.print_exc()
        
        # PASO 6: Generación de Predicciones
        logger.info("\n" + "="*80)
        logger.info("PASO 6/7: GENERACIÓN DE PREDICCIONES")
        logger.info("="*80)
        try:
            module = import_module('06_generar_predicciones')
            resultado = module.main()
            resultados['predicciones'] = resultado
            logger.info("✅ PASO 6 COMPLETADO")
        except Exception as e:
            logger.error(f"❌ Error en PASO 6: {e}")
            errores.append(('PASO 6: Generación Predicciones', str(e)))
            import traceback
            traceback.print_exc()
        
        # PASO 7: Generación de Excel Final
        logger.info("\n" + "="*80)
        logger.info("PASO 7/7: GENERACIÓN DE ARCHIVOS EXCEL FINALES")
        logger.info("="*80)
        try:
            module = import_module('07_generar_excel_final')
            resultado = module.main()
            resultados['excel'] = resultado
            logger.info("✅ PASO 7 COMPLETADO")
        except Exception as e:
            logger.error(f"❌ Error en PASO 7: {e}")
            errores.append(('PASO 7: Generación Excel Final', str(e)))
            import traceback
            traceback.print_exc()
        
        # RESUMEN FINAL
        logger.info("\n" + "="*80)
        logger.info("✅ PIPELINE COMPLETADO")
        logger.info("="*80)
        
        logger.info("\n📊 RESUMEN DE RESULTADOS:")
        for paso, resultado in resultados.items():
            if resultado is not None:
                logger.info(f"   ✅ {paso}: Completado")
            else:
                logger.warning(f"   ⚠️ {paso}: Sin resultado")
        
        if errores:
            logger.warning(f"\n⚠️ ERRORES ENCONTRADOS: {len(errores)}")
            for paso, error in errores:
                logger.warning(f"   • {paso}: {error}")
        else:
            logger.info("\n✅ Todos los pasos se completaron sin errores")
        
        logger.info(f"\n📁 ARCHIVOS GENERADOS EN:")
        logger.info(f"   • CSV procesados: {PROCESSED_DIR}")
        logger.info(f"   • Excel exportados: {EXPORTS_DIR}")
        logger.info(f"   • Logs: {LOGS_DIR}")
        
        return resultados
        
    except Exception as e:
        logger.error(f"\n❌ ERROR CRÍTICO EN PIPELINE: {e}")
        import traceback
        traceback.print_exc()
        return None


def main():
    """Función principal"""
    resultados = ejecutar_pipeline_completo()
    return resultados


if __name__ == "__main__":
    main()

