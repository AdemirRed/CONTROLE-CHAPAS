#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de teste para verificar se os materiais estão sendo lidos corretamente
"""

import os
import sys
sys.path.append(os.path.dirname(__file__))

from estoque_chapas import EstoqueChapas

def testar_leitura():
    """Testa a leitura dos materiais sem interface gráfica"""
    print("🧪 TESTE DE LEITURA DOS MATERIAIS")
    print("="*50)
    
    # Criar instância sem interface gráfica
    app = EstoqueChapas()
    app.root.withdraw()  # Esconder janela
    
    print(f"\n📂 Materiais encontrados: {len(app.materiais)}")
    print(f"📦 Arquivos de chapas: {len(app.chapas)}")
    
    if app.materiais:
        print("\n📋 LISTA DE MATERIAIS CARREGADOS:")
        print("-" * 80)
        print(f"{'Nº':<4} {'Nome':<40} {'Esp':<6} {'Giro':<5} {'Min':<5} {'Estoque':<8}")
        print("-" * 80)
        
        for numero, material in sorted(app.materiais.items()):
            nome = material['nome'][:38] + "..." if len(material['nome']) > 38 else material['nome']
            espessura = material['espessura']
            giro = material['giro']
            qtd_min = material['qtd_min']
            
            # Calcular estoque atual
            estoque_atual = 0
            if numero in app.chapas:
                for chapa in app.chapas[numero]['chapas']:
                    if chapa['ativo'] == 1:
                        estoque_atual += chapa['quantidade']
            
            print(f"{numero:<4} {nome:<40} {espessura}mm{'':<2} {giro:<5} {qtd_min:<5} {estoque_atual:<8}")
    
    # Verificar problemas comuns
    print(f"\n🔍 VERIFICAÇÕES:")
    
    materiais_sem_chapas = []
    chapas_sem_materiais = []
    
    for numero in app.materiais.keys():
        if numero not in app.chapas:
            materiais_sem_chapas.append(numero)
    
    for numero in app.chapas.keys():
        if numero not in app.materiais:
            chapas_sem_materiais.append(numero)
    
    if materiais_sem_chapas:
        print(f"⚠️  Materiais sem arquivo CHP: {materiais_sem_chapas}")
    else:
        print("✅ Todos os materiais têm arquivos CHP correspondentes")
        
    if chapas_sem_materiais:
        print(f"⚠️  Arquivos CHP sem material: {chapas_sem_materiais}")
    else:
        print("✅ Todos os arquivos CHP têm materiais correspondentes")
    
    # Verificar espessuras únicas
    espessuras = set()
    for material in app.materiais.values():
        espessuras.add(material['espessura'])
    
    print(f"📏 Espessuras encontradas: {sorted(espessuras)}mm")
    
    print(f"\n✅ Teste concluído com sucesso!")
    
    # Fechar aplicação
    app.root.quit()

if __name__ == "__main__":
    try:
        testar_leitura()
    except Exception as e:
        print(f"❌ Erro durante o teste: {e}")
        input("Pressione Enter para sair...")