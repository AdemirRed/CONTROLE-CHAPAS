@echo off
chcp 65001 >nul
color 0A
cls

echo.
echo ╔═══════════════════════════════════════════════════════════════════╗
echo ║  GERADOR DE EXECUTÁVEL - CONTROLE DE CHAPAS MDF v2.2             ║
echo ╚═══════════════════════════════════════════════════════════════════╝
echo.

echo [1/4] Verificando dependencias...
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller nao encontrado. Instalando...
    pip install pyinstaller
)

pip show pillow >nul 2>&1
if errorlevel 1 (
    echo Pillow nao encontrado. Instalando...
    pip install pillow
)

pip show pywin32 >nul 2>&1
if errorlevel 1 (
    echo PyWin32 nao encontrado. Instalando...
    pip install pywin32
)

echo [2/4] Criando icone...
python criar_icone.py

echo [3/4] Gerando executavel...
pyinstaller --clean estoque_chapas.spec

echo [4/4] Finalizando...
if exist "dist\ControleChapas.exe" (
    echo.
    echo ========================================
    echo  EXECUTAVEL CRIADO COM SUCESSO!
    echo ========================================
    echo.
    echo Localizacao: dist\ControleChapas.exe
    echo.
    echo Voce pode copiar o arquivo .exe para qualquer local
    echo e executar sem precisar do Python instalado.
    echo.
    pause
    explorer dist
) else (
    echo.
    echo ========================================
    echo  ERRO AO GERAR EXECUTAVEL
    echo ========================================
    echo.
    echo Verifique as mensagens de erro acima.
    echo.
    pause
)

