@echo off
echo ====================================
echo    CONTROLE DE ESTOQUE - CHAPAS MDF
echo ====================================
echo.
echo Verificando Python...

python --version > nul 2>&1
if errorlevel 1 (
    echo ❌ Python não encontrado!
    echo    Instale o Python 3.6 ou superior
    echo    https://python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python encontrado!
echo.

echo Verificando estrutura de arquivos...
if not exist "C:\CC_DATA_BASE" (
    echo ⚠️  Estrutura não encontrada!
    echo.
    set /p choice="Deseja criar estrutura de teste? (s/n): "
    if /i "%choice%"=="s" (
        echo.
        echo Criando estrutura de teste...
        python criar_teste.py
        echo.
        echo Pressione qualquer tecla para continuar...
        pause > nul
    )
)

echo.
echo 🚀 Iniciando Sistema de Controle de Estoque...
python estoque_chapas.py

echo.
echo Sistema encerrado.
pause