# 🚀 INSTrucciones para subir código a GitHub

## 🔐 AUTENTICACIÓN REQUERIDA

GitHub requiere autenticación para subir código. Tienes dos opciones:

### OPCIÓN 1: Usar Token de Acceso Personal (Recomendado)

1. **Crear Token en GitHub**:
   - Ve a: https://github.com/settings/tokens
   - Click en "Generate new token" > "Generate new token (classic)"
   - Nombre: `ai-retail-pipeline-aws`
   - Permisos: Marca `repo` (acceso completo a repositorios)
   - Click en "Generate token"
   - **COPIA EL TOKEN** (solo se muestra una vez)

2. **Usar el token al hacer push**:
   ```powershell
   cd C:\Users\ST\Documents\Training
   git push -u origin main
   ```
   - Usuario: `jasielst`
   - Contraseña: `[pega el token aquí]`

### OPCIÓN 2: Usar GitHub CLI (gh)

```powershell
# Instalar GitHub CLI (si no lo tienes)
winget install GitHub.cli

# Autenticarse
gh auth login

# Luego hacer push normalmente
cd C:\Users\ST\Documents\Training
git push -u origin main
```

### OPCIÓN 3: Usar SSH (Más Seguro)

```powershell
# Cambiar URL remota a SSH
git remote set-url origin git@github.com:jasielst/ai-retail-pipeline-aws.git

# Verificar si tienes clave SSH
Test-Path ~/.ssh/id_rsa.pub

# Si no tienes clave SSH, generar una:
ssh-keygen -t rsa -b 4096 -C "tu-email@example.com"

# Mostrar clave pública
cat ~/.ssh/id_rsa.pub

# Copiar esta clave y agregarla en GitHub:
# Settings > SSH and GPG keys > New SSH key

# Luego hacer push
git push -u origin main
```

## 📋 COMANDOS PARA EJECUTAR

```powershell
cd C:\Users\ST\Documents\Training

# Verificar estado
git status

# Verificar remoto
git remote -v

# Asegurar que estás en main
git branch -M main

# Subir código (te pedirá credenciales)
git push -u origin main
```

## ✅ DESPUÉS DE SUBIR

Una vez que el código esté en GitHub, puedes clonar en EC2:

```bash
# En EC2
cd /home/ec2-user
git clone https://github.com/jasielst/ai-retail-pipeline-aws.git
cd ai-retail-pipeline-aws/ai_retail_forecasting_2.0/data/processing/pipeline_aws/
bash desplegar_en_ec2.sh
```

