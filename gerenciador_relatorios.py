#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gerenciador de Relatórios e Histórico de Movimentações
Sistema de controle de relatórios diários, mensais e anuais
"""

import json
import os
from datetime import datetime
from collections import defaultdict


class GerenciadorRelatorios:
    """Gerencia histórico de movimentações e geração de relatórios"""
    
    def __init__(self, base_path):
        self.base_path = base_path
        self.historico_file = os.path.join(base_path, "historico_movimentacoes.json")
        self.snapshots_file = os.path.join(base_path, "snapshots_estoque.json")
        self.carregar_historico()
        self.carregar_snapshots()
    
    def carregar_historico(self):
        """Carrega o histórico de movimentações do arquivo JSON"""
        if os.path.exists(self.historico_file):
            try:
                with open(self.historico_file, 'r', encoding='utf-8') as f:
                    self.historico = json.load(f)
            except:
                self.historico = []
        else:
            self.historico = []
    
    def carregar_snapshots(self):
        """Carrega os snapshots de estoque do arquivo JSON"""
        if os.path.exists(self.snapshots_file):
            try:
                with open(self.snapshots_file, 'r', encoding='utf-8') as f:
                    self.snapshots = json.load(f)
            except:
                self.snapshots = {'mensal': {}, 'anual': {}}
        else:
            self.snapshots = {'mensal': {}, 'anual': {}}
    
    def salvar_historico(self):
        """Salva o histórico de movimentações no arquivo JSON"""
        try:
            with open(self.historico_file, 'w', encoding='utf-8') as f:
                json.dump(self.historico, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Erro ao salvar histórico: {e}")
    
    def salvar_snapshots(self):
        """Salva os snapshots de estoque no arquivo JSON"""
        try:
            with open(self.snapshots_file, 'w', encoding='utf-8') as f:
                json.dump(self.snapshots, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Erro ao salvar snapshots: {e}")
    
    def registrar_movimentacao(self, material_num, material_nome, tipo, quantidade, 
                              quantidade_anterior, quantidade_nova, usuario="Sistema", espessura=18):
        """
        Registra uma movimentação no histórico
        
        Args:
            material_num: Código do material
            material_nome: Nome do material
            tipo: 'entrada', 'saida' ou 'definir'
            quantidade: Quantidade da operação
            quantidade_anterior: Quantidade antes da operação
            quantidade_nova: Quantidade após a operação
            usuario: Nome do usuário que fez a operação
            espessura: Espessura do material em mm
        """
        movimentacao = {
            'data_hora': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'material_codigo': material_num,
            'material_nome': material_nome,
            'espessura': espessura,
            'tipo': tipo,
            'quantidade': quantidade,
            'quantidade_anterior': quantidade_anterior,
            'quantidade_nova': quantidade_nova,
            'usuario': usuario
        }
        self.historico.append(movimentacao)
        self.salvar_historico()
    
    def criar_snapshot_mensal(self, materiais_dict):
        """
        Cria snapshot mensal do estoque (executar no dia 1)
        
        Args:
            materiais_dict: Dicionário com informações dos materiais
        """
        hoje = datetime.now()
        chave = hoje.strftime('%Y-%m')
        
        if chave not in self.snapshots['mensal']:
            self.snapshots['mensal'][chave] = {
                'data': hoje.strftime('%Y-%m-%d %H:%M:%S'),
                'materiais': {}
            }
            
            for num, mat in materiais_dict.items():
                self.snapshots['mensal'][chave]['materiais'][str(num)] = {
                    'nome': mat.get('nome', 'Material Sem Nome'),
                    'quantidade': mat.get('quantidade', mat.get('quantidade_atual', 0)),
                    'espessura': mat.get('espessura', 18)
                }
            
            self.salvar_snapshots()
            return True
        return False
    
    def criar_snapshot_anual(self, materiais_dict):
        """
        Cria snapshot anual do estoque (executar no dia 1 de janeiro)
        
        Args:
            materiais_dict: Dicionário com informações dos materiais
        """
        hoje = datetime.now()
        chave = hoje.strftime('%Y')
        
        if chave not in self.snapshots['anual']:
            self.snapshots['anual'][chave] = {
                'data': hoje.strftime('%Y-%m-%d %H:%M:%S'),
                'materiais': {}
            }
            
            for num, mat in materiais_dict.items():
                self.snapshots['anual'][chave]['materiais'][str(num)] = {
                    'nome': mat.get('nome', 'Material Sem Nome'),
                    'quantidade': mat.get('quantidade', mat.get('quantidade_atual', 0)),
                    'espessura': mat.get('espessura', 18)
                }
            
            self.salvar_snapshots()
            return True
        return False
    
    def verificar_criar_snapshots(self, materiais_dict):
        """Verifica e cria snapshots se necessário"""
        hoje = datetime.now()
        
        # Sempre tentar criar snapshot mensal se não existir
        self.criar_snapshot_mensal(materiais_dict)
        
        # Criar snapshot anual se for janeiro
        if hoje.month == 1:
            self.criar_snapshot_anual(materiais_dict)
    
    def verificar_alertas_fim_periodo(self):
        """
        Verifica se está próximo do fim do mês ou ano para alertar
        
        Returns:
            List com alertas se necessário
        """
        hoje = datetime.now()
        dia = hoje.day
        mes = hoje.month
        
        alertas = []
        
        # Alerta fim do mês (últimos 3 dias)
        import calendar
        ultimo_dia = calendar.monthrange(hoje.year, mes)[1]
        dias_restantes_mes = ultimo_dia - dia
        
        if dias_restantes_mes <= 3 and dias_restantes_mes >= 0:
            alertas.append({
                'tipo': 'mensal',
                'mensagem': f'ATENÇÃO: Faltam {dias_restantes_mes} dia(s) para o fim do mês!\nGere o relatório mensal antes do dia 1º.',
                'dias_restantes': dias_restantes_mes
            })
        
        # Alerta fim do ano (dezembro, últimos 5 dias)
        if mes == 12 and dia >= 27:
            dias_restantes_ano = 31 - dia
            alertas.append({
                'tipo': 'anual',
                'mensagem': f'ATENÇÃO: Faltam {dias_restantes_ano} dia(s) para o fim do ano!\nGere o relatório anual antes do dia 1º de janeiro.',
                'dias_restantes': dias_restantes_ano
            })
        
        return alertas
    
    def gerar_relatorio_diario(self, data=None):
        """
        Gera relatório de movimentações do dia
        
        Args:
            data: Data no formato 'YYYY-MM-DD', se None usa hoje
            
        Returns:
            Dicionário com entradas e saídas do dia
        """
        if data is None:
            data = datetime.now().strftime('%Y-%m-%d')
        
        entradas = []
        saidas = []
        
        for mov in self.historico:
            if mov['data_hora'].startswith(data):
                # Usar o tipo da movimentação
                tipo = mov.get('tipo', '')
                qtd = abs(mov.get('quantidade', 0))
                
                if tipo == 'entrada':
                    entradas.append({
                        **mov,
                        'delta': qtd
                    })
                elif tipo == 'saida':
                    saidas.append({
                        **mov,
                        'delta': qtd
                    })
                elif tipo == 'definir':
                    # Para definição, calcular o delta
                    delta = mov['quantidade_nova'] - mov['quantidade_anterior']
                    if delta > 0:
                        entradas.append({
                            **mov,
                            'delta': delta
                        })
                    elif delta < 0:
                        saidas.append({
                            **mov,
                            'delta': abs(delta)
                        })
        
        return {
            'data': data,
            'entradas': entradas,
            'saidas': saidas,
            'total_entradas': sum(e['delta'] for e in entradas),
            'total_saidas': sum(s['delta'] for s in saidas),
            'quantidade_movimentacoes': len(entradas) + len(saidas)
        }
    
    def gerar_relatorio_mensal(self, ano_mes=None):
        """
        Gera relatório mensal comparando início e fim do mês
        
        Args:
            ano_mes: Período no formato 'YYYY-MM', se None usa mês atual
            
        Returns:
            Dicionário com análise mensal completa
        """
        if ano_mes is None:
            ano_mes = datetime.now().strftime('%Y-%m')
        
        # Buscar snapshot do início do mês
        snapshot_inicial = self.snapshots.get('mensal', {}).get(ano_mes)
        
        if not snapshot_inicial:
            return {
                'erro': 'Snapshot inicial do mês não encontrado',
                'periodo': ano_mes
            }
        
        # Calcular movimentações do mês
        movimentacoes_mes = [m for m in self.historico if m['data_hora'].startswith(ano_mes)]
        
        # Agrupar por material
        materiais_mov = defaultdict(lambda: {
            'entradas': 0, 
            'saidas': 0, 
            'nome': '',
            'quantidade_inicial': 0,
            'quantidade_final': 0
        })
        
        for mov in movimentacoes_mes:
            codigo = str(mov['material_codigo'])
            materiais_mov[codigo]['nome'] = mov['material_nome']
            
            # Usar o tipo da movimentação e a quantidade real
            tipo = mov.get('tipo', '')
            qtd = abs(mov.get('quantidade', 0))
            
            if tipo == 'entrada':
                materiais_mov[codigo]['entradas'] += qtd
            elif tipo == 'saida':
                materiais_mov[codigo]['saidas'] += qtd
            elif tipo == 'definir':
                # Para definição, calcular o delta
                delta = mov['quantidade_nova'] - mov['quantidade_anterior']
                if delta > 0:
                    materiais_mov[codigo]['entradas'] += delta
                elif delta < 0:
                    materiais_mov[codigo]['saidas'] += abs(delta)
        
        # Adicionar quantidade inicial do snapshot
        for codigo, dados in snapshot_inicial['materiais'].items():
            if codigo in materiais_mov:
                # Garantir que quantidade_inicial seja um número
                qtd = dados.get('quantidade', 0)
                if isinstance(qtd, dict):
                    qtd = 0
                materiais_mov[codigo]['quantidade_inicial'] = int(qtd)
        
        # Ordenar por mais usado
        top_usados = sorted(
            materiais_mov.items(),
            key=lambda x: x[1]['saidas'],
            reverse=True
        )[:10]
        
        # Ordenar por mais comprados
        top_comprados = sorted(
            materiais_mov.items(),
            key=lambda x: x[1]['entradas'],
            reverse=True
        )[:10]
        
        return {
            'periodo': ano_mes,
            'snapshot_inicial': snapshot_inicial,
            'total_movimentacoes': len(movimentacoes_mes),
            'materiais_movimentados': len(materiais_mov),
            'top_10_mais_usados': top_usados,
            'top_10_mais_comprados': top_comprados,
            'total_entradas_mes': sum(m['entradas'] for m in materiais_mov.values()),
            'total_saidas_mes': sum(m['saidas'] for m in materiais_mov.values()),
            'materiais': dict(materiais_mov)
        }
    
    def gerar_relatorio_anual(self, ano=None):
        """
        Gera relatório anual das 10 cores mais usadas
        
        Args:
            ano: Ano no formato 'YYYY', se None usa ano atual
            
        Returns:
            Dicionário com análise anual completa
        """
        if ano is None:
            ano = datetime.now().strftime('%Y')
        
        # Buscar snapshot do início do ano
        snapshot_inicial = self.snapshots.get('anual', {}).get(ano)
        
        if not snapshot_inicial:
            return {
                'erro': 'Snapshot inicial do ano não encontrado',
                'ano': ano
            }
        
        # Calcular movimentações do ano
        movimentacoes_ano = [m for m in self.historico if m['data_hora'].startswith(ano)]
        
        # Agrupar por material
        materiais_mov = defaultdict(lambda: {
            'entradas': 0,
            'saidas': 0,
            'nome': '',
            'total_usado': 0,
            'quantidade_inicial': 0
        })
        
        for mov in movimentacoes_ano:
            codigo = str(mov['material_codigo'])
            materiais_mov[codigo]['nome'] = mov['material_nome']
            
            delta = mov['quantidade_nova'] - mov['quantidade_anterior']
            if delta > 0:
                materiais_mov[codigo]['entradas'] += delta
            else:
                saida = abs(delta)
                materiais_mov[codigo]['saidas'] += saida
                materiais_mov[codigo]['total_usado'] += saida
        
        # Adicionar quantidade inicial do snapshot
        for codigo, dados in snapshot_inicial['materiais'].items():
            if codigo in materiais_mov:
                materiais_mov[codigo]['quantidade_inicial'] = dados['quantidade']
        
        # Top 10 mais usados do ano
        top_usados = sorted(
            materiais_mov.items(),
            key=lambda x: x[1]['total_usado'],
            reverse=True
        )[:10]
        
        # Top 10 mais comprados
        top_comprados = sorted(
            materiais_mov.items(),
            key=lambda x: x[1]['entradas'],
            reverse=True
        )[:10]
        
        return {
            'ano': ano,
            'snapshot_inicial': snapshot_inicial,
            'movimentacoes_totais': len(movimentacoes_ano),
            'materiais_utilizados': len(materiais_mov),
            'top_10_cores_mais_usadas': top_usados,
            'top_10_mais_comprados': top_comprados,
            'total_entradas_ano': sum(m['entradas'] for m in materiais_mov.values()),
            'total_saidas_ano': sum(m['saidas'] for m in materiais_mov.values()),
            'materiais': dict(materiais_mov)
        }
