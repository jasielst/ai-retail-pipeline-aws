# 🚀 GUÍA DE DESPLIEGUE CON GIT - AWS EC2

## 📋 PASOS COMPLETADOS

✅ Repositorio Git inicializado  
✅ Archivos del pipeline agregados  
✅ Commit inicial realizado  
✅ .gitignore configurado para excluir archivos grandes

## 🔄 PRÓXIMOS PASOS CON GIT

### PASO 1: Crear Repositorio Remoto (GitHub/GitLab)

#### Opción A: GitHub
1. Ve a [GitHub](https://github.com) y crea un nuevo repositorio
2. Nombre sugerido: `ai-retail-pipeline-aws`
3. **NO** inicialices con README, .gitignore o licencia (ya los tenemos)
4. Copia la URL del repositorio (ej: `https://github.com/tu-usuario/ai-retail-pipeline-aws.git`)

#### Opción B: GitLab
1. Ve a [GitLab](https://gitlab.com) y crea un nuevo proyecto
2. Nombre sugerido: `ai-retail-pipeline-aws`
3. Selecciona "Blank project"
4. Copia la URL del repositorio

### PASO 2: Conectar Repositorio Local con Remoto

```bash
# Desde PowerShell en Windows
cd C:\Users\ST\Documents\Training

# Agregar repositorio remoto (reemplaza con tu URL)
git remote add origin https://github.com/tu-usuario/ai-retail-pipeline-aws.git

# Verificar que se agregó correctamente
git remote -v
```

### PASO 3: Subir Código al Repositorio Remoto

```bash
# Subir la rama principal
git push -u origin main

# Si tu rama se llama "master" en lugar de "main":
git branch -M main
git push -u origin main
```

### PASO 4: En EC2 - Clonar el Repositorio

```bash
# Conectar a tu instancia EC2
ssh -i tu-key.pem ec2-user@tu-instancia-ip

# Instalar Git si no está instalado
sudo yum install git -y

# Clonar el repositorio
cd /home/ec2-user
git clone https://github.com/tu-usuario/ai-retail-pipeline-aws.git
# O si usas GitLab:
# git clone https://gitlab.com/tu-usuario/ai-retail-pipeline-aws.git

# Navegar al directorio del pipeline
cd ai-retail-pipeline-aws/ai_retail_forecasting_2.0/data/processing/pipeline_aws/
```

### PASO 5: Ejecutar Script de Despliegue en EC2

```bash
# Dar permisos de ejecución al script
chmod +x desplegar_en_ec2.sh

# Ejecutar script de despliegue
bash desplegar_en_ec2.sh
```

Este script automáticamente:
- ✅ Creará entorno virtual
- ✅ Instalará dependencias
- ✅ Creará directorios necesarios
- ✅ Verificará instalación

### PASO 6: Configurar Rutas en EC2

```bash
# Activar entorno virtual
source venv/bin/activate

# Editar config.py para ajustar rutas de EC2
nano config.py

# Cambiar BASE_DIR a la ruta en EC2:
# BASE_DIR = Path("/home/ec2-user/ai-retail-pipeline-aws")
```

### PASO 7: Subir Datos a EC2

#### Opción A: Desde Local con SCP
```powershell
# Desde PowerShell en Windows
scp -i tu-key.pem -r C:\Users\ST\Documents\AIRetail2\ai_retail_forecasting_2.0\data\raw\* ec2-user@tu-instancia-ip:/home/ec2-user/ai-retail-pipeline-aws/ai_retail_forecasting_2.0/data/raw/
```

#### Opción B: Usar S3 (Recomendado para archivos grandes)
```bash
# Subir a S3 desde local
aws s3 sync C:\Users\ST\Documents\AIRetail2\ai_retail_forecasting_2.0\data\raw\ s3://tu-bucket/data/raw/

# Descargar en EC2
aws s3 sync s3://tu-bucket/data/raw/ /home/ec2-user/ai-retail-pipeline-aws/ai_retail_forecasting_2.0/data/raw/
```

### PASO 8: Ejecutar Pipeline en EC2

```bash
# Activar entorno virtual
source venv/bin/activate

# Ejecutar pipeline completo
python pipeline_completo.py

# O ejecutar scripts individuales si prefieres
python 01_extraccion_xlsx.py
python 02_procesar_inventario.py
# ... etc
```

## 🔄 ACTUALIZACIONES FUTURAS

Cuando hagas cambios en el código local:

```bash
# Desde Windows
cd C:\Users\ST\Documents\Training

# Ver cambios
git status

# Agregar cambios
git add .

# Hacer commit
git commit -m "Descripción de los cambios"

# Subir cambios
git push origin main
```

Luego en EC2:

```bash
# En EC2, actualizar código
cd /home/ec2-user/ai-retail-pipeline-aws
git pull origin main
```

## 📝 COMANDOS ÚTILES DE GIT

### Verificar Estado
```bash
git status
```

### Ver Historial de Commits
```bash
git log --oneline
```

### Ver Cambios Específicos
```bash
git diff
```

### Crear Nueva Rama para Experimentos
```bash
git checkout -b feature/nueva-funcionalidad
git push -u origin feature/nueva-funcionalidad
```

## 🔐 CONFIGURACIÓN DE CREDENCIALES EN EC2

### Para GitHub (Recomendado: SSH)

```bash
# Generar clave SSH en EC2
ssh-keygen -t rsa -b 4096 -C "tu-email@example.com"

# Mostrar clave pública
cat ~/.ssh/id_rsa.pub

# Copiar esta clave y agregarla en GitHub:
# Settings > SSH and GPG keys > New SSH key
```

Luego clonar usando SSH:
```bash
git clone git@github.com:tu-usuario/ai-retail-pipeline-aws.git
```

### Para GitLab (Recomendado: SSH)

```bash
# Mismo proceso que GitHub
ssh-keygen -t rsa -b 4096 -C "tu-email@example.com"
cat ~/.ssh/id_rsa.pub

# Agregar clave en GitLab:
# Preferences > SSH Keys
```

## ⚠️ NOTAS IMPORTANTES

1. **No subir datos sensibles**: El `.gitignore` está configurado para excluir:
   - Archivos `.env` con credenciales
   - Archivos `.pem` con claves SSH
   - Archivos grandes de datos (CSV, XLSX)

2. **Datos grandes**: Los archivos de datos deben subirse por separado usando SCP o S3

3. **Configuración local**: El archivo `.env.example` está en el repo, pero debes crear `.env` localmente (no está en Git)

## ✅ CHECKLIST DE DESPLIEGUE CON GIT

### Preparación Local:
- [x] ✅ Repositorio Git inicializado
- [x] ✅ Archivos agregados al staging
- [x] ✅ Commit inicial realizado
- [ ] ⏳ Repositorio remoto creado (GitHub/GitLab)
- [ ] ⏳ Repositorio local conectado con remoto
- [ ] ⏳ Código subido al repositorio remoto

### En EC2:
- [ ] ⏳ Git instalado en EC2
- [ ] ⏳ Repositorio clonado en EC2
- [ ] ⏳ Script de despliegue ejecutado
- [ ] ⏳ Rutas configuradas en config.py
- [ ] ⏳ Datos subidos a EC2/S3
- [ ] ⏳ Pipeline ejecutado exitosamente

---

**Última actualización**: 2025-11-05

