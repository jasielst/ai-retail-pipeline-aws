# Script para subir código a GitHub
# Ejecutar desde PowerShell en C:\Users\ST\Documents\Training

Write-Host "Subiendo codigo a GitHub..." -ForegroundColor Green

# Verificar que estamos en el directorio correcto
if (-not (Test-Path ".git")) {
    Write-Host "Error: No se encuentra repositorio Git. Cambia al directorio correcto." -ForegroundColor Red
    exit 1
}

# Verificar estado
Write-Host "`nVerificando estado del repositorio..." -ForegroundColor Yellow
git status

# Verificar rama
$branch = git branch --show-current
if ($branch -eq "master") {
    Write-Host "`nRenombrando rama master a main..." -ForegroundColor Yellow
    git branch -M main
}

# Verificar remoto
Write-Host "`nVerificando repositorio remoto..." -ForegroundColor Yellow
git remote -v

Write-Host "`nIntentando subir codigo..." -ForegroundColor Yellow
Write-Host "Si te pide credenciales, ingresa tu usuario y token de GitHub" -ForegroundColor Cyan

# Intentar push
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host "`nCodigo subido exitosamente!" -ForegroundColor Green
    Write-Host "Repositorio: https://github.com/jasielst/ai-retail-pipeline-aws" -ForegroundColor Cyan
} else {
    Write-Host "`nError al subir codigo. Verifica tus credenciales." -ForegroundColor Red
    Write-Host "Puedes crear un token en: https://github.com/settings/tokens" -ForegroundColor Yellow
}

