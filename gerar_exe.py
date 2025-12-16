#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para gerar o executável do Sistema de Controle de Chapas MDF
"""

import os
import subprocess
import sys

def instalar_pyinstaller():
    """Instala o PyInstaller se necessário"""
    try:
        import PyInstaller
        print("✅ PyInstaller já está instalado")
        return True
    except ImportError:
        print("📦 Instalando PyInstaller...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("✅ PyInstaller instalado com sucesso!")
            return True
        except Exception as e:
            print(f"❌ Erro ao instalar PyInstaller: {e}")
            return False

def gerar_executavel():
    """Gera o arquivo executável"""
    print("\n🔨 Gerando executável do Sistema de Controle de Chapas MDF...")
    print("=" * 70)
    
    # Comando do PyInstaller
    comando = [
        "pyinstaller",
        "--name=ControleChapas",
        "--onefile",
        "--windowed",
        "--icon=NONE",
        "--add-data=README.md;.",
        "--noconsole",
        "--clean",
        "estoque_chapas.py"
    ]
    
    try:
        print("\n⚙️ Executando PyInstaller...")
        subprocess.check_call(comando)
        
        print("\n" + "=" * 70)
        print("✅ EXECUTÁVEL GERADO COM SUCESSO!")
        print("=" * 70)
        print("\n📁 Localizações:")
        print(f"   • Executável: {os.path.abspath('dist/ControleChapas.exe')}")
        print("\n💡 Instruções:")
        print("   1. O arquivo .exe está na pasta 'dist'")
        print("   2. Copie o executável para onde desejar")
        print("   3. Execute diretamente sem precisar do Python")
        print("   4. O programa continuará usando C:\\CC_DATA_BASE")
        print("\n⚠️ Observações:")
        print("   • Mantenha a estrutura de pastas C:\\CC_DATA_BASE\\MAT e CHP")
        print("   • O executável pode ser usado em qualquer computador Windows")
        print("   • Primeira execução pode demorar alguns segundos")
        
    except Exception as e:
        print(f"\n❌ Erro ao gerar executável: {e}")
        return False
    
    return True

def main():
    """Função principal"""
    print("╔═══════════════════════════════════════════════════════════════════╗")
    print("║  GERADOR DE EXECUTÁVEL - CONTROLE DE CHAPAS MDF v2.2             ║")
    print("╚═══════════════════════════════════════════════════════════════════╝")
    
    # Verificar se estamos no diretório correto
    if not os.path.exists("estoque_chapas.py"):
        print("\n❌ ERRO: Arquivo 'estoque_chapas.py' não encontrado!")
        print("   Execute este script na mesma pasta do programa.")
        input("\nPressione ENTER para sair...")
        return
    
    # Instalar PyInstaller
    if not instalar_pyinstaller():
        input("\nPressione ENTER para sair...")
        return
    
    # Gerar executável
    if gerar_executavel():
        print("\n🎉 Processo concluído!")
    else:
        print("\n❌ Falha ao gerar executável")
    
    input("\nPressione ENTER para sair...")

if __name__ == "__main__":
    main()
