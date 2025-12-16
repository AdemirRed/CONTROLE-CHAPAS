#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Exportadores de Relatórios
Funções para exportar relatórios em diferentes formatos
"""

import os
from datetime import datetime


class ExportadorRelatorios:
    """Exporta relatórios em diversos formatos"""
    
    def __init__(self, pasta_relatorios):
        self.pasta_relatorios = pasta_relatorios
        os.makedirs(self.pasta_relatorios, exist_ok=True)
    
    def exportar_diario_a4(self, relatorio):
        """
        Exporta relatório diário em formato A4 (TXT)
        
        Args:
            relatorio: Dicionário com dados do relatório diário
            
        Returns:
            Caminho do arquivo gerado
        """
        data_formatada = datetime.strptime(relatorio['data'], '%Y-%m-%d').strftime('%d/%m/%Y')
        nome_arquivo = f"relatorio_diario_{relatorio['data']}.txt"
        caminho = os.path.join(self.pasta_relatorios, nome_arquivo)
        
        with open(caminho, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write(" " * 20 + "RELATÓRIO DIÁRIO DE MOVIMENTAÇÕES\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Data: {data_formatada}\n")
            f.write(f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n")
            
            # Entradas
            f.write("-" * 80 + "\n")
            f.write("ENTRADAS DO DIA:\n")
            f.write("-" * 80 + "\n")
            f.write(f"{'Hora':<10} {'Código':<10} {'Material':<40} {'Quantidade':>10}\n")
            f.write("-" * 80 + "\n")
            
            if relatorio['entradas']:
                for entrada in relatorio['entradas']:
                    hora = entrada['data_hora'].split()[1][:5]
                    codigo = f"{entrada['material_codigo']:03d}"
                    nome = entrada['material_nome'][:38]
                    qtd = entrada['delta']
                    f.write(f"{hora:<10} {codigo:<10} {nome:<40} {qtd:>10}\n")
                f.write("-" * 80 + "\n")
                f.write(f"{'TOTAL DE ENTRADAS:':<60} {relatorio['total_entradas']:>10}\n")
            else:
                f.write("Nenhuma entrada registrada.\n")
            
            f.write("\n\n")
            
            # Saídas
            f.write("-" * 80 + "\n")
            f.write("SAÍDAS DO DIA:\n")
            f.write("-" * 80 + "\n")
            f.write(f"{'Hora':<10} {'Código':<10} {'Material':<40} {'Quantidade':>10}\n")
            f.write("-" * 80 + "\n")
            
            if relatorio['saidas']:
                for saida in relatorio['saidas']:
                    hora = saida['data_hora'].split()[1][:5]
                    codigo = f"{saida['material_codigo']:03d}"
                    nome = saida['material_nome'][:38]
                    qtd = saida['delta']
                    f.write(f"{hora:<10} {codigo:<10} {nome:<40} {qtd:>10}\n")
                f.write("-" * 80 + "\n")
                f.write(f"{'TOTAL DE SAÍDAS:':<60} {relatorio['total_saidas']:>10}\n")
            else:
                f.write("Nenhuma saída registrada.\n")
            
            f.write("\n")
            f.write("=" * 80 + "\n")
            f.write(f"Total de movimentações: {relatorio['quantidade_movimentacoes']}\n")
            f.write("=" * 80 + "\n")
        
        return caminho
    
    def exportar_diario_zebra(self, relatorio):
        """
        Imprime relatório diário direto na impressora Zebra 60x100mm
        Formato simples: NOME +quantidade ou -quantidade
        
        Args:
            relatorio: Dicionário com dados do relatório diário
            
        Returns:
            Status da impressão
        """
        # Gerar código ZPL - Formato Horizontal com 2 colunas (60mm altura x 100mm largura)
        zpl = "^XA\n"  # Início
        zpl += "^PW787\n"  # Largura 100mm = 787 dots em 203dpi
        zpl += "^LL472\n"  # Altura 60mm = 472 dots
        
        y_pos = 15  # Posição vertical inicial
        x_pos = 10  # Coluna da esquerda
        coluna = 1
        contador_itens = 0
        max_itens_coluna = 10  # Máximo de itens por coluna
        
        # Entradas
        if relatorio['entradas']:
            for e in relatorio['entradas']:
                nome = e['material_nome'][:22]  # Aumentar limite para incluir espessura
                qtd = e['delta']
                zpl += f"^FO{x_pos},{y_pos}^A0N,20,20^FD{nome} +{qtd}^FS\n"
                y_pos += 45
                contador_itens += 1
                
                # Muda para segunda coluna após 10 itens
                if contador_itens >= max_itens_coluna and coluna == 1:
                    y_pos = 15
                    x_pos = 400  # Segunda coluna
                    coluna = 2
                    contador_itens = 0
        
        # Saídas
        if relatorio['saidas']:
            for s in relatorio['saidas']:
                nome = s['material_nome'][:22]  # Aumentar limite para incluir espessura
                qtd = s['delta']
                zpl += f"^FO{x_pos},{y_pos}^A0N,20,20^FD{nome} -{qtd}^FS\n"
                y_pos += 45
                contador_itens += 1
                
                # Muda para segunda coluna após 10 itens
                if contador_itens >= max_itens_coluna and coluna == 1:
                    y_pos = 15
                    x_pos = 400  # Segunda coluna
                    coluna = 2
                    contador_itens = 0
        
        zpl += "^XZ\n"  # Fim
        
        # Tentar enviar para impressora Zebra
        try:
            import win32print
            
            PRINTER_NAME = "ZDesigner ZD220-203dpi ZPL"
            
            # Abrir conexão com a impressora
            hPrinter = win32print.OpenPrinter(PRINTER_NAME)
            
            try:
                # Iniciar job de impressão
                hJob = win32print.StartDocPrinter(hPrinter, 1, ("Etiqueta Zebra", None, "RAW"))
                win32print.StartPagePrinter(hPrinter)
                
                # Enviar código ZPL
                win32print.WritePrinter(hPrinter, zpl.encode('utf-8'))
                
                # Finalizar
                win32print.EndPagePrinter(hPrinter)
                win32print.EndDocPrinter(hPrinter)
                
                return f"✓ Impresso com sucesso em {PRINTER_NAME}"
                
            finally:
                win32print.ClosePrinter(hPrinter)
                
        except ImportError:
            # Se win32print não estiver disponível, salvar arquivo
            nome_arquivo = f"zebra_print_{relatorio['data']}.zpl"
            caminho = os.path.join(self.pasta_relatorios, nome_arquivo)
            
            with open(caminho, 'w', encoding='utf-8') as f:
                f.write(zpl)
            
            return f"Módulo win32print não encontrado.\nArquivo salvo em: {caminho}\n\nInstale com: pip install pywin32"
            
        except Exception as e:
            # Se falhar, salvar arquivo para debug
            nome_arquivo = f"zebra_print_{relatorio['data']}.zpl"
            caminho = os.path.join(self.pasta_relatorios, nome_arquivo)
            
            with open(caminho, 'w', encoding='utf-8') as f:
                f.write(zpl)
            
            return f"Erro ao imprimir: {str(e)}\nArquivo salvo em: {caminho}"

    
    def exportar_mensal_bloco_k(self, mes, ano, materiais_dict, gerenciador):
        """
        Exporta relatório mensal em formato Bloco K (SPED Fiscal)
        
        Args:
            mes: Mês do relatório
            ano: Ano do relatório
            materiais_dict: Dicionário de materiais
            gerenciador: Instância do GerenciadorRelatorios
            
        Returns:
            Caminho do arquivo gerado
        """
        ano_mes = f"{ano}-{mes:02d}"
        relatorio = gerenciador.gerar_relatorio_mensal(ano_mes)
        
        if 'erro' in relatorio:
            return None
        
        periodo = ano_mes
        nome_arquivo = f"bloco_k_mensal_{periodo}.txt"
        caminho = os.path.join(self.pasta_relatorios, nome_arquivo)
        
        ano, mes = periodo.split('-')
        data_inicial = f"01{mes}{ano}"
        
        with open(caminho, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write(" " * 20 + "RELATÓRIO MENSAL BLOCO K SIMPLIFICADO\n")
            f.write("=" * 80 + "\n")
            f.write(f"Período: {mes}/{ano}\n")
            f.write(f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n")
            
            f.write("REGISTRO K200 - IDENTIFICAÇÃO DOS ITENS\n")
            f.write("-" * 80 + "\n")
            
            # K200 para cada material
            for codigo, dados in relatorio['materiais'].items():
                qtd_inicial = int(dados.get('quantidade_inicial', 0))
                f.write(f"|K200|{data_inicial}|{int(codigo):03d}|")
                f.write(f"{dados['nome']}|UN|")
                f.write(f"{qtd_inicial}|\n")
            
            f.write("\n")
            f.write("REGISTRO K280 - CORREÇÕES DE APONTAMENTO (MOVIMENTAÇÕES)\n")
            f.write("-" * 80 + "\n")
            
            # K280 para movimentações
            for codigo, dados in relatorio['materiais'].items():
                qtd_inicial = int(dados.get('quantidade_inicial', 0))
                entradas = int(dados.get('entradas', 0))
                saidas = int(dados.get('saidas', 0))
                
                if entradas > 0:
                    qtd_final = qtd_inicial + entradas
                    f.write(f"|K280|{data_inicial}|{int(codigo):03d}|")
                    f.write(f"{qtd_inicial}|{qtd_final}|E|ENTRADA|\n")
                
                if saidas > 0:
                    qtd_com_entradas = qtd_inicial + entradas
                    qtd_final = qtd_com_entradas - saidas
                    f.write(f"|K280|{data_inicial}|{int(codigo):03d}|")
                    f.write(f"{qtd_com_entradas}|{qtd_final}|S|SAIDA|\n")
            
            f.write("\n")
            f.write("=" * 80 + "\n")
            f.write("RESUMO DO PERÍODO\n")
            f.write("=" * 80 + "\n")
            f.write(f"Total de itens movimentados: {relatorio['materiais_movimentados']}\n")
            f.write(f"Total de movimentações: {relatorio['total_movimentacoes']}\n")
            f.write(f"Total de entradas: {relatorio['total_entradas_mes']} chapas\n")
            f.write(f"Total de saídas: {relatorio['total_saidas_mes']} chapas\n")
            f.write("\n")
            
            f.write("TOP 10 MATERIAIS MAIS USADOS:\n")
            f.write("-" * 80 + "\n")
            for i, (codigo, dados) in enumerate(relatorio['top_10_mais_usados'], 1):
                f.write(f"{i:2d}. {int(codigo):03d} - {dados['nome']:<40} ")
                f.write(f"Usado: {dados['saidas']} chapas\n")
            
            f.write("\n")
            f.write("TOP 10 MATERIAIS MAIS COMPRADOS:\n")
            f.write("-" * 80 + "\n")
            for i, (codigo, dados) in enumerate(relatorio['top_10_mais_comprados'], 1):
                f.write(f"{i:2d}. {int(codigo):03d} - {dados['nome']:<40} ")
                f.write(f"Comprado: {dados['entradas']} chapas\n")
            
            f.write("=" * 80 + "\n")
        
        return caminho
    
    def exportar_anual_bloco_k(self, ano, materiais_dict, gerenciador):
        """
        Exporta relatório anual em formato Bloco K (SPED Fiscal)
        
        Args:
            ano: Ano do relatório
            materiais_dict: Dicionário de materiais
            gerenciador: Instância do GerenciadorRelatorios
            
        Returns:
            Caminho do arquivo gerado
        """
        relatorio = gerenciador.gerar_relatorio_anual(str(ano))
        
        if 'erro' in relatorio:
            return None
        
        nome_arquivo = f"bloco_k_anual_{ano}.txt"
        caminho = os.path.join(self.pasta_relatorios, nome_arquivo)
        
        data_inicial = f"0101{ano}"
        
        with open(caminho, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write(" " * 20 + "RELATÓRIO ANUAL BLOCO K SIMPLIFICADO\n")
            f.write("=" * 80 + "\n")
            f.write(f"Ano: {ano}\n")
            f.write(f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n\n")
            
            f.write("REGISTRO K200 - IDENTIFICAÇÃO DOS ITENS\n")
            f.write("-" * 80 + "\n")
            
            # K200 para cada material
            for codigo, dados in relatorio['materiais'].items():
                f.write(f"|K200|{data_inicial}|{int(codigo):03d}|")
                f.write(f"{dados['nome']}|UN|")
                f.write(f"{dados['quantidade_inicial']}|\n")
            
            f.write("\n")
            f.write("REGISTRO K280 - MOVIMENTAÇÕES CONSOLIDADAS DO ANO\n")
            f.write("-" * 80 + "\n")
            
            # K280 consolidado
            for codigo, dados in relatorio['materiais'].items():
                entradas = int(dados.get('entradas', 0))
                saidas = int(dados.get('saidas', 0))
                
                if entradas > 0 or saidas > 0:
                    qtd_inicial = int(dados.get('quantidade_inicial', 0))
                    qtd_final = qtd_inicial + entradas - saidas
                    f.write(f"|K280|{data_inicial}|{int(codigo):03d}|")
                    f.write(f"{qtd_inicial}|{qtd_final}|C|CONSOLIDADO ANO|\n")
            
            f.write("\n")
            f.write("=" * 80 + "\n")
            f.write("RESUMO ANUAL\n")
            f.write("=" * 80 + "\n")
            f.write(f"Materiais utilizados no ano: {relatorio['materiais_utilizados']}\n")
            f.write(f"Total de movimentações: {relatorio['movimentacoes_totais']}\n")
            f.write(f"Total de entradas: {relatorio['total_entradas_ano']} chapas\n")
            f.write(f"Total de saídas: {relatorio['total_saidas_ano']} chapas\n")
            f.write("\n")
            
            f.write("TOP 10 CORES/MATERIAIS MAIS USADOS NO ANO:\n")
            f.write("-" * 80 + "\n")
            for i, (codigo, dados) in enumerate(relatorio['top_10_cores_mais_usadas'], 1):
                f.write(f"{i:2d}. {int(codigo):03d} - {dados['nome']:<40} ")
                f.write(f"Usado: {dados['total_usado']} chapas\n")
            
            f.write("\n")
            f.write("TOP 10 MATERIAIS MAIS COMPRADOS NO ANO:\n")
            f.write("-" * 80 + "\n")
            for i, (codigo, dados) in enumerate(relatorio['top_10_mais_comprados'], 1):
                f.write(f"{i:2d}. {int(codigo):03d} - {dados['nome']:<40} ")
                f.write(f"Comprado: {dados['entradas']} chapas\n")
            
            f.write("=" * 80 + "\n")
        
        return caminho
