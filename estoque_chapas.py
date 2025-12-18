#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Controle de Estoque de Chapas MDF - Corte Certo
Autor: Sistema Automatizado
Data: 16/12/2025

Funcionalidades:
- Leitura de arquivos MAT (materiais) e CHP (chapas)
- Interface gráfica para entrada e saída de chapas
- Atualização automática dos arquivos de estoque
- Alertas para estoque mínimo
"""

import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import configparser
import re
import json
from datetime import datetime, timedelta
from io import StringIO
from collections import defaultdict

# Importar módulos do sistema
from gerenciador_relatorios import GerenciadorRelatorios
from exportadores import ExportadorRelatorios


class EstoqueChapas:
    def __init__(self):
        self.base_path = r"C:\CC_DATA_BASE"
        self.chp_path = os.path.join(self.base_path, "CHP")
        self.mat_path = os.path.join(self.base_path, "MAT")
        
        # Diretório de relatórios - Área de Trabalho por padrão
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        self.pasta_relatorios = os.path.join(desktop, "RELATORIOS_ESTOQUE")
        os.makedirs(self.pasta_relatorios, exist_ok=True)
        
        self.materiais = {}
        self.chapas = {}
        self.filtro_busca = ""
        self.espessuras_filtro = set()
        
        # Inicializar sistema de relatórios
        self.gerenciador_relatorios = GerenciadorRelatorios(self.base_path)
        self.exportador = ExportadorRelatorios(self.pasta_relatorios)
        
        # Criar janela principal
        self.root = tk.Tk()
        self.root.title("CONTROLE DE CHAPAS MDF - Sistema Profissional v2.3")
        self.root.geometry("1400x800")
        
        # Configurar tema escuro
        self.cores = {
            'bg_escuro': '#1a1d2e',
            'bg_medio': '#262a3f',
            'bg_claro': '#2d3250',
            'destaque': '#00d4ff',
            'sucesso': '#00ff88',
            'alerta': '#ffaa00',
            'aviso': '#ffaa00',
            'info': '#00d4ff',
            'perigo': '#ff4444',
            'texto': '#ffffff',
            'texto_secundario': '#a0a0a0',
            'botao_primario': '#00d4ff',
            'botao_secundario': '#4a5568',
            'botao_sucesso': '#00ff88',
            'botao_perigo': '#ff4444'
        }
        
        self.root.configure(bg=self.cores['bg_escuro'])
        
        # Verificar se os diretórios existem
        self.verificar_diretorios()
        
        # Carregar dados
        try:
            self.carregar_materiais()
            self.carregar_chapas()
        except Exception as e:
            messagebox.showerror("Erro ao carregar dados", f"Erro: {str(e)}\n\nDetalhes: {type(e).__name__}")
            print(f"Erro detalhado: {e}")
            import traceback
            traceback.print_exc()
        
        # Criar interface
        try:
            self.criar_interface()
        except Exception as e:
            messagebox.showerror("Erro ao criar interface", f"Erro: {str(e)}\n\nDetalhes: {type(e).__name__}")
            print(f"Erro detalhado: {e}")
            import traceback
            traceback.print_exc()
        
    def verificar_diretorios(self):
        """Verifica se os diretórios necessários existem"""
        if not os.path.exists(self.base_path):
            messagebox.showerror("Erro", f"Diretório base não encontrado: {self.base_path}")
            return False
            
        if not os.path.exists(self.chp_path):
            messagebox.showwarning("Aviso", f"Diretório CHP não encontrado: {self.chp_path}")
            os.makedirs(self.chp_path, exist_ok=True)
            
        if not os.path.exists(self.mat_path):
            messagebox.showwarning("Aviso", f"Diretório MAT não encontrado: {self.mat_path}")
            os.makedirs(self.mat_path, exist_ok=True)
            
        return True
        
    def carregar_materiais(self):
        """Carrega informações dos materiais dos arquivos .INI"""
        self.materiais = {}
        
        if not os.path.exists(self.mat_path):
            return
            
        for arquivo in os.listdir(self.mat_path):
            if arquivo.endswith('.INI') and arquivo.startswith('M'):
                # Extrair número do material (ex: M1.INI -> 1)
                match = re.search(r'M(\d+)\.INI', arquivo)
                if match:
                    numero = int(match.group(1))
                    caminho_arquivo = os.path.join(self.mat_path, arquivo)
                    
                    try:
                        config = configparser.ConfigParser()
                        
                        # Ler o arquivo
                        with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                            conteudo_original = f.read()
                        
                        # Verificar se arquivo tem seção [DEFAULT], se não, adicionar
                        if not conteudo_original.strip().startswith('['):
                            conteudo_com_secao = '[DEFAULT]\n' + conteudo_original
                        else:
                            conteudo_com_secao = conteudo_original
                        
                        # Usar StringIO para ler o conteúdo modificado
                        config.read_string(conteudo_com_secao)
                        
                        # Tentar diferentes formatos de arquivo
                        nome_material = 'Material Sem Nome'
                        giro = 1
                        espessura = 18
                        qtd_min = 10
                        
                        # Formato 1: Seção [DESC] com CAMPO1= (Corte Certo padrão)
                        if config.has_section('DESC'):
                            nome_material = config.get('DESC', 'CAMPO1', fallback='Material Sem Nome')
                        # Formato 2: Seção [DEFAULT] com CAMPO01= (nosso formato de teste)
                        elif config.has_section('DEFAULT'):
                            nome_material = config.get('DEFAULT', 'CAMPO01', fallback=
                                          config.get('DEFAULT', 'CAMPO1', fallback='Material Sem Nome'))
                        
                        # GIRO e ESPESSURA podem estar em [PROP_FISIC] ou [DEFAULT]
                        if config.has_section('PROP_FISIC'):
                            giro = self.extrair_numero(config.get('PROP_FISIC', 'GIRO', fallback='1'))
                            espessura = self.extrair_numero(config.get('PROP_FISIC', 'ESPESSURA', fallback='18'))
                        elif config.has_section('DEFAULT'):
                            giro = self.extrair_numero(config.get('DEFAULT', 'GIRO', fallback='1'))
                            espessura = self.extrair_numero(config.get('DEFAULT', 'ESPESSURA', fallback='18'))
                        
                        # Garantir que espessura sempre seja um número válido
                        if not isinstance(espessura, (int, float)) or espessura <= 0:
                            espessura = 18
                        
                        # QTD_MIN_CHP sempre na seção [ESTOQUE]
                        if config.has_section('ESTOQUE'):
                            qtd_min = self.extrair_numero(config.get('ESTOQUE', 'QTD_MIN_CHP', fallback='10'))
                        
                        # Limpar espaços extras do nome
                        nome_material = nome_material.strip()
                        
                        material = {
                            'numero': numero,
                            'arquivo': arquivo,
                            'nome': nome_material,
                            'giro': giro,
                            'espessura': espessura,
                            'qtd_min': qtd_min
                        }
                        
                        self.materiais[numero] = material
                        
                    except Exception as e:
                        print(f"Erro ao ler material {arquivo}: {e}")
                        print(f"  - Tipo de erro: {type(e).__name__}")
                        import traceback
                        traceback.print_exc()
                        # Criar material padrão para não quebrar o programa
                        material_padrao = {
                            'numero': numero,
                            'arquivo': arquivo,
                            'nome': 'Material com Erro',
                            'giro': 1,
                            'espessura': 18,
                            'qtd_min': 10
                        }
                        self.materiais[numero] = material_padrao
                        
    def carregar_chapas(self):
        """Carrega informações das chapas dos arquivos .TAB"""
        self.chapas = {}
        
        if not os.path.exists(self.chp_path):
            return
            
        for arquivo in os.listdir(self.chp_path):
            if arquivo.endswith('.TAB') and arquivo.startswith('CHP'):
                # Extrair número da chapa (ex: CHP00001.TAB -> 1)
                match = re.search(r'CHP(\d+)\.TAB', arquivo)
                if match:
                    numero = int(match.group(1))
                    caminho_arquivo = os.path.join(self.chp_path, arquivo)
                    
                    try:
                        with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                            linhas = f.readlines()
                            
                        # Processar as 7 linhas de cada chapa
                        chapas_info = []
                        for i, linha in enumerate(linhas[:7]):  # Apenas as primeiras 7 linhas
                            partes = linha.strip().split()
                            if len(partes) >= 6:
                                chapa_info = {
                                    'ativo': int(partes[0]),
                                    'codigo': int(partes[1]),
                                    'quantidade': int(partes[2]),
                                    'altura': float(partes[3]),
                                    'largura': float(partes[4]),
                                    'descricao': ' '.join(partes[6:]) if len(partes) > 6 else ''
                                }
                                chapas_info.append(chapa_info)
                                
                        self.chapas[numero] = {
                            'arquivo': arquivo,
                            'chapas': chapas_info
                        }
                        
                    except Exception as e:
                        print(f"Erro ao ler chapas {arquivo}: {e}")
                        
    def criar_interface(self):
        """Cria a interface gráfica principal com tema escuro profissional"""
        # Configurar estilo ttk para tema escuro
        style = ttk.Style()
        style.theme_use('default')
        
        # Configurar cores do tema
        style.configure('Dark.TFrame', background=self.cores['bg_escuro'])
        style.configure('DarkMedio.TFrame', background=self.cores['bg_medio'])
        
        style.configure('Dark.TLabel', 
                       background=self.cores['bg_escuro'], 
                       foreground=self.cores['texto'],
                       font=('Segoe UI', 10))
        
        style.configure('Titulo.TLabel',
                       background=self.cores['bg_escuro'],
                       foreground=self.cores['destaque'],
                       font=('Segoe UI', 18, 'bold'))
        
        style.configure('Subtitulo.TLabel',
                       background=self.cores['bg_medio'],
                       foreground=self.cores['texto'],
                       font=('Segoe UI', 11, 'bold'))
        
        # Estilo dos botões
        style.configure('Primario.TButton',
                       background=self.cores['botao_primario'],
                       foreground='#000000',
                       font=('Segoe UI', 10, 'bold'),
                       borderwidth=0,
                       focuscolor='none',
                       padding=10)
        
        style.map('Primario.TButton',
                 background=[('active', '#00b8e6')])
        
        style.configure('Sucesso.TButton',
                       background=self.cores['botao_sucesso'],
                       foreground='#000000',
                       font=('Segoe UI', 10, 'bold'),
                       padding=10)
        
        style.configure('Perigo.TButton',
                       background=self.cores['botao_perigo'],
                       foreground='#ffffff',
                       font=('Segoe UI', 10, 'bold'),
                       padding=10)
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg=self.cores['bg_escuro'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        # Header com título
        header_frame = tk.Frame(main_frame, bg=self.cores['bg_medio'], height=80)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        titulo_label = tk.Label(header_frame, 
                               text="🔧 CONTROLE DE CHAPAS MDF", 
                               font=('Segoe UI', 22, 'bold'),
                               bg=self.cores['bg_medio'],
                               fg=self.cores['destaque'])
        titulo_label.pack(side=tk.LEFT, padx=30, pady=20)
        
        subtitulo_label = tk.Label(header_frame,
                                   text="Sistema Profissional de Gestão de Estoque",
                                   font=('Segoe UI', 11),
                                   bg=self.cores['bg_medio'],
                                   fg=self.cores['texto_secundario'])
        subtitulo_label.pack(side=tk.LEFT, padx=(0, 20), pady=20)
        
        # Frame de conteúdo
        content_frame = tk.Frame(main_frame, bg=self.cores['bg_escuro'])
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Frame para botões de ação (estilo horizontal moderno)
        botoes_frame = tk.Frame(content_frame, bg=self.cores['bg_escuro'])
        botoes_frame.pack(fill=tk.X, pady=(0, 15))
        
        btn_atualizar = tk.Button(botoes_frame, text="🔄 ATUALIZAR", 
                                 command=self.atualizar_dados,
                                 bg=self.cores['botao_primario'],
                                 fg='#000000',
                                 font=('Segoe UI', 11, 'bold'),
                                 relief=tk.FLAT,
                                 padx=25, pady=12,
                                 cursor='hand2',
                                 activebackground='#00b8e6')
        btn_atualizar.pack(side=tk.LEFT, padx=(0, 10))
        
        btn_relatorio = tk.Button(botoes_frame, text="📊 RELATÓRIOS",
                                 command=self.abrir_janela_relatorios,
                                 bg=self.cores['botao_secundario'],
                                 fg=self.cores['texto'],
                                 font=('Segoe UI', 11, 'bold'),
                                 relief=tk.FLAT,
                                 padx=25, pady=12,
                                 cursor='hand2',
                                 activebackground='#5a6678')
        btn_relatorio.pack(side=tk.LEFT, padx=(0, 10))
        
        btn_sincronizar = tk.Button(botoes_frame, text="🔄 SINCRONIZAR",
                                   command=self.sincronizar_quantidades,
                                   bg=self.cores['botao_sucesso'],
                                   fg='#000000',
                                   font=('Segoe UI', 11, 'bold'),
                                   relief=tk.FLAT,
                                   padx=25, pady=12,
                                   cursor='hand2',
                                   activebackground='#00e699')
        btn_sincronizar.pack(side=tk.LEFT, padx=(0, 10))
        
        # Frame para filtros e busca
        filtros_container = tk.Frame(content_frame, bg=self.cores['bg_medio'], relief=tk.FLAT, bd=0)
        filtros_container.pack(fill=tk.X, pady=(0, 15))
        
        # Padding interno
        filtros_frame = tk.Frame(filtros_container, bg=self.cores['bg_medio'])
        filtros_frame.pack(fill=tk.X, padx=20, pady=15)
        
        # Linha de busca
        busca_frame = tk.Frame(filtros_frame, bg=self.cores['bg_medio'])
        busca_frame.pack(fill=tk.X, pady=(0, 15))
        
        busca_label = tk.Label(busca_frame, text="🔍 BUSCAR:", 
                              font=('Segoe UI', 10, 'bold'),
                              bg=self.cores['bg_medio'],
                              fg=self.cores['texto'])
        busca_label.pack(side=tk.LEFT, padx=(0, 10))
        
        self.entry_busca = tk.Entry(busca_frame, 
                                    font=('Segoe UI', 11),
                                    bg=self.cores['bg_claro'],
                                    fg=self.cores['texto'],
                                    insertbackground=self.cores['destaque'],
                                    relief=tk.FLAT,
                                    bd=0,
                                    width=35)
        self.entry_busca.pack(side=tk.LEFT, padx=(0, 10), ipady=8)
        self.entry_busca.bind('<KeyRelease>', self.filtrar_dados)
        
        btn_limpar = tk.Button(busca_frame, text="✖ Limpar",
                              command=self.limpar_busca,
                              bg=self.cores['bg_claro'],
                              fg=self.cores['texto'],
                              font=('Segoe UI', 9),
                              relief=tk.FLAT,
                              padx=15, pady=8,
                              cursor='hand2')
        btn_limpar.pack(side=tk.LEFT)
        
        # Linha de filtros por espessura
        espessura_frame = tk.Frame(filtros_frame, bg=self.cores['bg_medio'])
        espessura_frame.pack(fill=tk.X)
        
        esp_label = tk.Label(espessura_frame, text="📏 ESPESSURAS:", 
                            font=('Segoe UI', 10, 'bold'),
                            bg=self.cores['bg_medio'],
                            fg=self.cores['texto'])
        esp_label.pack(side=tk.LEFT, padx=(0, 10))
        
        # Container para checkboxes de espessura
        self.checkboxes_frame = tk.Frame(espessura_frame, bg=self.cores['bg_medio'])
        self.checkboxes_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.checkbox_vars = {}
        self.criar_checkboxes_espessura()
        
        # Frame para o treeview
        tree_frame = tk.Frame(content_frame, bg=self.cores['bg_escuro'])
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Label informativo
        info_label = tk.Label(tree_frame, 
                             text="💡 Dê um duplo clique em qualquer material para editar",
                             font=('Segoe UI', 9, 'italic'),
                             bg=self.cores['bg_escuro'],
                             fg=self.cores['texto_secundario'])
        info_label.pack(pady=(0, 10))
        
        # Configurar estilo do Treeview para tema escuro
        style.configure("Dark.Treeview",
                       background=self.cores['bg_claro'],
                       foreground=self.cores['texto'],
                       fieldbackground=self.cores['bg_claro'],
                       borderwidth=0,
                       font=('Segoe UI', 10))
        
        style.configure("Dark.Treeview.Heading",
                       background=self.cores['bg_medio'],
                       foreground=self.cores['destaque'],
                       borderwidth=0,
                       font=('Segoe UI', 11, 'bold'))
        
        style.map('Dark.Treeview',
                 background=[('selected', self.cores['destaque'])],
                 foreground=[('selected', '#000000')])
        
        # Frame interno para treeview e scrollbar
        tree_inner_frame = tk.Frame(tree_frame, bg=self.cores['bg_escuro'])
        tree_inner_frame.pack(fill=tk.BOTH, expand=True)
        
        # Configurar o Treeview
        columns = ('Codigo', 'Material', 'Espessura', 'Qtd Atual', 'Qtd Mínima', 'Status')
        self.tree = ttk.Treeview(tree_inner_frame, columns=columns, show='headings', height=18,
                                style="Dark.Treeview")
        
        # Configurar cabeçalhos
        self.tree.heading('Codigo', text='CÓDIGO')
        self.tree.heading('Material', text='MATERIAL')
        self.tree.heading('Espessura', text='ESPESSURA')
        self.tree.heading('Qtd Atual', text='ESTOQUE')
        self.tree.heading('Qtd Mínima', text='MÍNIMO')
        self.tree.heading('Status', text='STATUS')
        
        # Configurar larguras das colunas
        self.tree.column('Codigo', width=100, anchor='center')
        self.tree.column('Material', width=400)
        self.tree.column('Espessura', width=120, anchor='center')
        self.tree.column('Qtd Atual', width=120, anchor='center')
        self.tree.column('Qtd Mínima', width=120, anchor='center')
        self.tree.column('Status', width=150, anchor='center')
        self.tree.column('Qtd Atual', width=100)
        self.tree.column('Qtd Mínima', width=100)
        self.tree.column('Status', width=100)
        
        # Scrollbar para o treeview
        scrollbar = ttk.Scrollbar(tree_inner_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack do treeview e scrollbar
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind duplo clique para edição
        self.tree.bind('<Double-1>', self.abrir_edicao)
        
        # Bind clique nos cabeçalhos para ordenação
        for col in columns:
            self.tree.heading(col, command=lambda c=col: self.ordenar_coluna(c, False))
        
        # Preencher dados iniciais
        self.preencher_dados()
        
        # Ordenar por código após preencher
        self.ordenar_coluna('Codigo', False)
        
    def criar_checkboxes_espessura(self):
        """Cria checkboxes para filtrar por espessura com tema escuro"""
        # Limpar checkboxes existentes
        for widget in self.checkboxes_frame.winfo_children():
            widget.destroy()
        
        # Obter espessuras únicas
        espessuras = set()
        for material in self.materiais.values():
            esp = material.get('espessura', 18)  # Fallback para 18mm
            if isinstance(esp, (int, float)) and esp > 0:
                espessuras.add(esp)
        
        # Criar checkboxes com estilo personalizado
        self.checkbox_vars = {}
        for esp in sorted(espessuras):
            var = tk.BooleanVar(value=False)  # Por padrão, todos desmarcados
            
            # Criar frame para cada checkbox
            cb_frame = tk.Frame(self.checkboxes_frame, bg=self.cores['bg_medio'])
            cb_frame.pack(side=tk.LEFT, padx=(0, 5))
            
            checkbox = tk.Checkbutton(cb_frame,
                                     text=f"{esp}mm",
                                     variable=var,
                                     command=self.filtrar_dados,
                                     bg=self.cores['bg_medio'],
                                     fg=self.cores['texto'],
                                     selectcolor=self.cores['bg_claro'],
                                     activebackground=self.cores['bg_medio'],
                                     activeforeground=self.cores['destaque'],
                                     font=('Segoe UI', 10),
                                     cursor='hand2',
                                     relief=tk.FLAT,
                                     bd=0)
            checkbox.pack(padx=8, pady=5)
            self.checkbox_vars[esp] = var
    
    def ordenar_coluna(self, col, reverso):
        """Ordena a tabela pela coluna clicada"""
        # Obter todos os itens
        items = [(self.tree.set(item, col), item) for item in self.tree.get_children('')]
        
        # Ordenar considerando se é número ou texto
        try:
            # Tentar ordenar como número
            items.sort(key=lambda x: int(x[0].replace('✅ ', '').replace('⚠️ ', '').replace('❌ ', '').replace('mm', '').strip()), reverse=reverso)
        except ValueError:
            # Se falhar, ordenar como texto
            items.sort(reverse=reverso)
        
        # Reorganizar itens na árvore
        for index, (val, item) in enumerate(items):
            self.tree.move(item, '', index)
        
        # Inverter a ordenação no próximo clique
        self.tree.heading(col, command=lambda: self.ordenar_coluna(col, not reverso))
            
    def limpar_busca(self):
        """Limpa o campo de busca e atualiza a lista"""
        self.entry_busca.delete(0, tk.END)
        self.filtrar_dados()
        
    def filtrar_dados(self, event=None):
        """Filtra os dados baseado na busca e espessuras selecionadas"""
        # Obter texto de busca
        self.filtro_busca = self.entry_busca.get().lower()
        
        # Obter espessuras selecionadas
        self.espessuras_filtro = set()
        for esp, var in self.checkbox_vars.items():
            if var.get():
                self.espessuras_filtro.add(esp)
        
        # Atualizar exibição
        self.preencher_dados_filtrados()
        
    def preencher_dados_filtrados(self):
        """Preenche o treeview com dados filtrados"""
        # Limpar treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Limpar combo apenas se necessário
        materiais_combo = []
        
        # Processar cada material
        for numero, material in self.materiais.items():
            nome_material = material.get('nome', 'Material Sem Nome')
            espessura = material.get('espessura', 18)
            qtd_min = material.get('qtd_min', 10)
            
            # Aplicar filtros
            # Filtro de busca (nome ou código)
            if self.filtro_busca:
                termo_busca = self.filtro_busca.lower()
                codigo_material = f"{numero:03d}"
                if (termo_busca not in nome_material.lower() and 
                    termo_busca not in codigo_material):
                    continue
                
            # Filtro de espessura (se alguma checkbox estiver marcada)
            if self.espessuras_filtro and espessura not in self.espessuras_filtro:
                continue
            
            # Calcular quantidade atual (menor valor das linhas ativas)
            qtd_atual = 0
            if numero in self.chapas:
                quantidades = [chapa['quantidade'] for chapa in self.chapas[numero]['chapas'] if chapa['ativo'] == 1]
                qtd_atual = min(quantidades) if quantidades else 0
            
            # Determinar status
            if qtd_atual == 0:
                status = "❌ ZERADO"
                tag = 'zerado'
            elif qtd_atual <= qtd_min:
                status = "⚠️ MÍNIMO"
                tag = 'minimo'
            else:
                status = "✅ OK"
                tag = 'ok'
            
            # Inserir no treeview
            item = self.tree.insert('', tk.END, values=(
                f"{numero:03d}", nome_material, espessura, qtd_atual, qtd_min, status
            ), tags=(tag,))
            
            # Adicionar ao combo (sempre todos os materiais, independente do filtro)
            materiais_combo.append(f"{numero:03d} - {nome_material}")
        
        # Configurar tags com cores de alto contraste
        self.tree.tag_configure('zerado', background='#ff6b6b', foreground='#000000', font=('Segoe UI', 10, 'bold'))
        self.tree.tag_configure('minimo', background='#ffd93d', foreground='#000000', font=('Segoe UI', 10, 'bold'))
        self.tree.tag_configure('ok', background='#6bcf7f', foreground='#000000', font=('Segoe UI', 10))
        
        # Atualizar combo apenas se não há filtro de busca ativo
        if not self.filtro_busca:
            # Reconstruir lista completa para combo
            all_materiais_combo = []
            for numero, material in self.materiais.items():
                all_materiais_combo.append(f"{numero:03d} - {material['nome']}")
            
    def abrir_edicao(self, event):
        """Abre janela de edição ao dar duplo clique em um item"""
        item = self.tree.selection()[0] if self.tree.selection() else None
        if not item:
            return
            
        # Obter dados do item selecionado
        valores = self.tree.item(item, 'values')
        if not valores:
            return
            
        codigo_material = valores[0]  # 001, 002, etc.
        nome_material = valores[1]
        espessura = int(valores[2].replace('mm', ''))
        qtd_atual = int(valores[3])
        
        # Extrair número do material do código
        material_num = int(codigo_material)  # Converte para int diretamente
                
        # Verificar se material existe
        if material_num not in self.materiais:
            messagebox.showerror("Erro", "Material não encontrado!")
            return
            
        # Abrir janela de edição
        self.janela_edicao(material_num, nome_material, qtd_atual)
        
    def janela_edicao(self, material_num, nome_atual, qtd_atual):
        """Cria janela de edição para o material"""
        # Obter estoque mínimo atual
        qtd_min_atual = self.materiais.get(material_num, {}).get('qtd_min', 10)
        
        # Criar janela modal
        janela = tk.Toplevel(self.root)
        janela.title(f"Editar Material {material_num:03d}")
        janela.geometry("600x550")
        janela.resizable(False, False)
        janela.transient(self.root)
        janela.grab_set()
        
        # Centralizar janela
        janela.update_idletasks()
        x = (janela.winfo_screenwidth() // 2) - (600 // 2)
        y = (janela.winfo_screenheight() // 2) - (550 // 2)
        janela.geometry(f"600x550+{x}+{y}")
        
        # Frame principal
        main_frame = ttk.Frame(janela, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        titulo = ttk.Label(main_frame, text=f"Edição do Material {material_num:03d}", 
                          font=('Arial', 14, 'bold'))
        titulo.pack(pady=(0, 20))
        
        # Informação sobre tamanhos
        if material_num in self.chapas:
            total_tamanhos = len([chapa for chapa in self.chapas[material_num]['chapas'] if chapa['ativo'] == 1])
            if total_tamanhos < 7:
                info_text = f"⚠️ Material com {total_tamanhos} tamanho(s) - Os 7 tamanhos padrão serão completados automaticamente"
                cor = 'orange'
            else:
                info_text = f"💡 Material com {total_tamanhos} tamanhos diferentes - edição aplicará a todos"
                cor = 'blue'
            info_label = ttk.Label(main_frame, 
                                  text=info_text,
                                  font=('Arial', 9, 'italic'), foreground=cor)
            info_label.pack(pady=(0, 15))
        
        # Campo Nome
        nome_frame = ttk.LabelFrame(main_frame, text="Nome do Material", padding=10)
        nome_frame.pack(fill=tk.X, pady=(0, 15))
        
        entry_nome = ttk.Entry(nome_frame, font=('Arial', 10), width=50)
        entry_nome.pack(fill=tk.X)
        entry_nome.insert(0, nome_atual)
        
        # Frame para quantidade atual e nova
        qtd_frame = ttk.LabelFrame(main_frame, text="Controle de Estoque", padding=10)
        qtd_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Quantidade atual (somente leitura)
        atual_frame = ttk.Frame(qtd_frame)
        atual_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(atual_frame, text="Quantidade Atual:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT)
        ttk.Label(atual_frame, text=f"{qtd_atual} chapas", 
                 font=('Arial', 10), foreground='blue').pack(side=tk.LEFT, padx=(10, 0))
        
        # Operação
        operacao_frame = ttk.Frame(qtd_frame)
        operacao_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(operacao_frame, text="Operação:").pack(side=tk.LEFT)
        operacao_var = tk.StringVar(value="entrada")
        ttk.Radiobutton(operacao_frame, text="➕ Entrada", variable=operacao_var, 
                       value="entrada").pack(side=tk.LEFT, padx=(10, 0))
        ttk.Radiobutton(operacao_frame, text="➖ Saída", variable=operacao_var, 
                       value="saida").pack(side=tk.LEFT, padx=(10, 0))
        ttk.Radiobutton(operacao_frame, text="🔄 Definir Total", variable=operacao_var, 
                       value="definir").pack(side=tk.LEFT, padx=(10, 0))
        
        # Quantidade para operação
        valor_frame = ttk.Frame(qtd_frame)
        valor_frame.pack(fill=tk.X)
        ttk.Label(valor_frame, text="Quantidade:").pack(side=tk.LEFT)
        entry_quantidade = ttk.Entry(valor_frame, width=15, font=('Arial', 10))
        entry_quantidade.pack(side=tk.LEFT, padx=(10, 0))
        entry_quantidade.insert(0, "0")  # Iniciar com 0
        entry_quantidade.focus()
        
        # Frame para estoque mínimo
        minimo_frame = ttk.LabelFrame(main_frame, text="Estoque Mínimo", padding=10)
        minimo_frame.pack(fill=tk.X, pady=(0, 15))
        
        min_info_frame = ttk.Frame(minimo_frame)
        min_info_frame.pack(fill=tk.X)
        
        ttk.Label(min_info_frame, text="Quantidade Mínima Atual:", 
                 font=('Arial', 10, 'bold')).pack(side=tk.LEFT)
        ttk.Label(min_info_frame, text=f"{qtd_min_atual} chapas", 
                 font=('Arial', 10), foreground='blue').pack(side=tk.LEFT, padx=(10, 0))
        
        min_edit_frame = ttk.Frame(minimo_frame)
        min_edit_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Label(min_edit_frame, text="Nova Quantidade Mínima:").pack(side=tk.LEFT)
        entry_minimo = ttk.Entry(min_edit_frame, width=15, font=('Arial', 10))
        entry_minimo.pack(side=tk.LEFT, padx=(10, 0))
        entry_minimo.insert(0, str(qtd_min_atual))
        
        # Frame para botões
        botoes_frame = ttk.Frame(main_frame)
        botoes_frame.pack(fill=tk.X, pady=(20, 0))
        
        def salvar_alteracoes():
            try:
                novo_nome = entry_nome.get().strip()
                if not novo_nome:
                    messagebox.showerror("Erro", "Nome do material não pode estar vazio!")
                    return
                    
                quantidade_str = entry_quantidade.get().strip()
                if not quantidade_str:
                    quantidade_str = "0"  # Se vazio, usar 0
                    
                quantidade = int(quantidade_str)
                if quantidade < 0:
                    messagebox.showerror("Erro", "Quantidade não pode ser negativa!")
                    return
                
                # Validar estoque mínimo
                minimo_str = entry_minimo.get().strip()
                if not minimo_str:
                    messagebox.showerror("Erro", "Digite um estoque mínimo!")
                    return
                    
                novo_minimo = int(minimo_str)
                if novo_minimo < 0:
                    messagebox.showerror("Erro", "Estoque mínimo não pode ser negativo!")
                    return
                    
                operacao = operacao_var.get()
                
                # Calcular delta baseado na operação
                if operacao == "entrada":
                    delta = quantidade  # Adicionar quantidade
                    tipo_op = 'entrada'
                elif operacao == "saida":
                    if quantidade > qtd_atual:
                        messagebox.showerror("Erro", f"Estoque insuficiente! Disponível: {qtd_atual}")
                        return
                    delta = -quantidade  # Subtrair quantidade
                    tipo_op = 'saida'
                elif operacao == "definir":
                    delta = quantidade  # Para definir, passar o valor direto
                    tipo_op = 'definir'
                
                print(f"\n📝 Operação: {operacao}")
                print(f"   Quantidade digitada: {quantidade}")
                print(f"   Quantidade atual: {qtd_atual}")
                print(f"   Delta calculado: {delta}")
                print(f"   Tipo operação: {tipo_op}")
                
                # Variáveis de controle
                alteracoes_realizadas = []
                
                # 1. Atualizar nome do material se mudou
                if novo_nome != nome_atual:
                    if self.atualizar_nome_material(material_num, novo_nome):
                        alteracoes_realizadas.append("Nome")
                
                # 2. Atualizar estoque mínimo se mudou (ANTES da quantidade)
                if novo_minimo != qtd_min_atual:
                    if self.atualizar_estoque_minimo(material_num, novo_minimo):
                        alteracoes_realizadas.append("Estoque Mínimo")
                
                # 3. Atualizar quantidade se necessário
                if delta != 0 or operacao == "definir":
                    if not self.atualizar_quantidade_chapas(material_num, delta, tipo_op):
                        return
                    alteracoes_realizadas.append("Quantidade")
                
                # Fechar janela
                janela.destroy()
                
                # Completar tamanhos padrão se necessário
                self.completar_tamanhos_padrao(material_num)
                
                # Atualizar dados MANTENDO OS FILTROS
                self.atualizar_dados_sem_limpar_filtros()
                
                # Mostrar mensagem de sucesso
                if alteracoes_realizadas:
                    msg = f"Material atualizado com sucesso!\n\nAlterações: {', '.join(alteracoes_realizadas)}"
                    messagebox.showinfo("Sucesso", msg)
                else:
                    messagebox.showinfo("Informação", "Nenhuma alteração foi realizada.")
                
            except ValueError:
                messagebox.showerror("Erro", "Digite valores válidos!")
                
        def cancelar():
            janela.destroy()
            
        # Botões
        ttk.Button(botoes_frame, text="💾 Salvar", command=salvar_alteracoes).pack(side=tk.RIGHT, padx=(10, 0))
        ttk.Button(botoes_frame, text="❌ Cancelar", command=cancelar).pack(side=tk.RIGHT)
        
        # Bind Enter para salvar
        janela.bind('<Return>', lambda e: salvar_alteracoes())
        
    def atualizar_nome_material(self, material_num, novo_nome):
        """Atualiza o nome do material no arquivo INI"""
        if material_num not in self.materiais:
            return False
            
        arquivo_material = self.materiais[material_num]['arquivo']
        caminho_arquivo = os.path.join(self.mat_path, arquivo_material)
        
        try:
            # Ler arquivo atual
            with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                linhas = f.readlines()
            
            # Procurar e substituir CAMPO1=
            for i, linha in enumerate(linhas):
                if linha.strip().startswith('CAMPO1='):
                    linhas[i] = f'CAMPO1={novo_nome}\n'
                    break
            
            # Escrever arquivo atualizado
            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.writelines(linhas)
                
            # Atualizar dados em memória
            self.materiais[material_num]['nome'] = novo_nome
            
            return True
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao atualizar nome do material: {e}")
            return False
    
    def atualizar_estoque_minimo(self, material_num, novo_minimo):
        """Atualiza o estoque mínimo do material no arquivo INI"""
        if material_num not in self.materiais:
            print(f"Material {material_num} não encontrado")
            return False
            
        arquivo_material = self.materiais[material_num]['arquivo']
        caminho_arquivo = os.path.join(self.mat_path, arquivo_material)
        
        try:
            # Ler arquivo atual
            with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                linhas = f.readlines()
            
            # Procurar e substituir QTD_MIN_CHP=
            encontrado = False
            for i, linha in enumerate(linhas):
                if linha.strip().startswith('QTD_MIN_CHP='):
                    linhas[i] = f'QTD_MIN_CHP={novo_minimo}\n'
                    encontrado = True
                    print(f"QTD_MIN_CHP atualizado para {novo_minimo} no material {material_num}")
                    break
            
            # Se não encontrou, adicionar ao final da seção [ESTOQUE]
            if not encontrado:
                print(f"QTD_MIN_CHP não encontrado, tentando adicionar na seção [ESTOQUE]...")
                for i, linha in enumerate(linhas):
                    if linha.strip().startswith('[ESTOQUE]'):
                        linhas.insert(i + 1, f'QTD_MIN_CHP={novo_minimo}\n')
                        encontrado = True
                        print(f"QTD_MIN_CHP adicionado após [ESTOQUE]: {novo_minimo}")
                        break
                
                # Se ainda não encontrou seção ESTOQUE, adicionar no final
                if not encontrado:
                    linhas.append('\n[ESTOQUE]\n')
                    linhas.append(f'QTD_MIN_CHP={novo_minimo}\n')
                    encontrado = True
                    print(f"Seção [ESTOQUE] criada com QTD_MIN_CHP={novo_minimo}")
            
            # Escrever arquivo atualizado
            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.writelines(linhas)
            
            print(f"Arquivo {arquivo_material} salvo com sucesso")
                
            # Atualizar dados em memória
            self.materiais[material_num]['qtd_min'] = novo_minimo
            
            return True
            
        except Exception as e:
            erro_msg = f"Erro ao atualizar estoque mínimo: {e}"
            print(erro_msg)
            messagebox.showerror("Erro", erro_msg)
            return False
    
    def completar_tamanhos_padrao(self, material_num, quantidade_base=None):
        """Completa os 7 tamanhos padrão de chapa se o arquivo tiver menos de 7 linhas"""
        if material_num not in self.chapas:
            print(f"Material {material_num} não tem arquivo CHP")
            return False
            
        arquivo_chapa = self.chapas[material_num]['arquivo']
        caminho_arquivo = os.path.join(self.chp_path, arquivo_chapa)
        
        # Tamanhos padrão das 7 linhas (altura, largura)
        tamanhos_padrao = [
            (2740.0, 1840.0),
            (2740.0, 1845.0),
            (2740.0, 1847.0),
            (2747.0, 1840.0),
            (2745.0, 1840.0),
            (2745.0, 1845.0),
            (2747.0, 1845.0)
        ]
        
        try:
            # Ler arquivo atual
            with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                linhas = f.readlines()
            
            # Contar quantas linhas válidas existem
            linhas_validas = [l for l in linhas if l.strip()]
            num_linhas = len(linhas_validas)
            
            if num_linhas >= 7:
                print(f"Arquivo {arquivo_chapa} já possui {num_linhas} linhas")
                return True  # Já tem todas as linhas
            
            # Se quantidade_base não foi passada, usar a quantidade da primeira linha
            if quantidade_base is None and num_linhas > 0:
                # Extrair quantidade da primeira linha (PRESERVAR QUANTIDADE EXISTENTE)
                primeira_linha = linhas_validas[0].strip()
                # Tentar formato com espaços primeiro
                partes = primeira_linha.split()
                if len(partes) >= 3:
                    try:
                        quantidade_base = int(partes[2])
                    except ValueError:
                        # Tentar formato com ponto-e-vírgula
                        partes = primeira_linha.split(';')
                        if len(partes) >= 3:
                            try:
                                quantidade_base = int(partes[2])
                            except ValueError:
                                quantidade_base = 0
                        else:
                            quantidade_base = 0
                else:
                    quantidade_base = 0
            elif quantidade_base is None:
                quantidade_base = 0
            
            # Obter descrição do material para usar nos arquivos
            material_nome = self.materiais.get(material_num, {}).get('nome', 'Material')
            # Limitar descrição a 12 caracteres alfanuméricos
            descricao = ''.join(c for c in material_nome if c.isalnum())[:12].upper().ljust(12, 'X')
            
            print(f"Completando {arquivo_chapa} de {num_linhas} para 7 linhas com quantidade {quantidade_base}")
            
            # Criar novas linhas baseadas nos tamanhos padrão
            # Formato: ATIVO CODIGO QUANT ALTURA LARGURA _ DESCRIÇÃO
            novas_linhas = []
            for i, (altura, largura) in enumerate(tamanhos_padrao, start=1):
                # Formatar linha com espaçamento adequado - ATIVO=1 para ATIVAR todas
                nova_linha = f"{1:<8}{i:<7}{quantidade_base:<7}{altura:<7.1f}{largura:<7.1f}_ {descricao}\n"
                novas_linhas.append(nova_linha)
            
            # Escrever arquivo com as 7 linhas
            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.writelines(novas_linhas)
            
            print(f"✅ Arquivo {arquivo_chapa} completado e ATIVADO com 7 linhas de tamanhos padrão")
            return True
            
        except Exception as e:
            erro_msg = f"Erro ao completar tamanhos: {e}"
            print(erro_msg)
            import traceback
            traceback.print_exc()
            return False
    
    def corrigir_arquivo_corrompido(self, material_num):
        """Corrige arquivos CHP que estão no formato errado (com ponto-e-vírgula)"""
        if material_num not in self.chapas:
            return False
            
        arquivo_chapa = self.chapas[material_num]['arquivo']
        caminho_arquivo = os.path.join(self.chp_path, arquivo_chapa)
        
        try:
            # Ler arquivo atual
            with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                linhas = f.readlines()
            
            # Verificar se está no formato errado (com ponto-e-vírgula)
            primeira_linha = linhas[0].strip() if linhas else ""
            if ';' not in primeira_linha:
                # Arquivo já está no formato correto
                return False
            
            print(f"🔧 Corrigindo arquivo corrompido: {arquivo_chapa}")
            
            # Tamanhos padrão (altura, largura)
            tamanhos_padrao = [
                (2740.0, 1840.0),
                (2740.0, 1845.0),
                (2740.0, 1847.0),
                (2747.0, 1840.0),
                (2745.0, 1840.0),
                (2745.0, 1845.0),
                (2747.0, 1845.0)
            ]
            
            # Obter descrição do material
            material_nome = self.materiais.get(material_num, {}).get('nome', 'Material')
            descricao = ''.join(c for c in material_nome if c.isalnum())[:12].upper().ljust(12, 'X')
            
            # Extrair quantidades das linhas corrompidas
            quantidades = []
            for linha in linhas[:7]:
                partes = linha.strip().split(';')
                if len(partes) >= 3:
                    try:
                        qtd = int(partes[2])
                        quantidades.append(qtd)
                    except ValueError:
                        quantidades.append(0)
            
            # Usar a menor quantidade ou 0 se não houver
            quantidade = min(quantidades) if quantidades else 0
            
            print(f"   Quantidade detectada: {quantidade}")
            
            # Criar novas linhas no formato correto
            novas_linhas = []
            for i, (altura, largura) in enumerate(tamanhos_padrao, start=1):
                # ATIVO=1 para ATIVAR todas as chapas
                nova_linha = f"{1:<8}{i:<7}{quantidade:<7}{altura:<7.1f}{largura:<7.1f}_ {descricao}\n"
                novas_linhas.append(nova_linha)
            
            # Escrever arquivo corrigido
            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.writelines(novas_linhas)
            
            print(f"   ✅ Arquivo {arquivo_chapa} corrigido e ATIVADO com sucesso!")
            return True
            
        except Exception as e:
            print(f"   ❌ Erro ao corrigir {arquivo_chapa}: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def corrigir_todos_arquivos_corrompidos(self):
        """Detecta e corrige todos os arquivos CHP corrompidos"""
        if not messagebox.askyesno("Corrigir Arquivos Corrompidos",
                                  "Esta operação irá detectar e corrigir AUTOMATICAMENTE\n"
                                  "todos os arquivos CHP que estão no formato errado\n"
                                  "(com ponto-e-vírgula ao invés de espaços).\n\n"
                                  "Os arquivos serão convertidos para o formato correto:\n"
                                  "ATIVO CODIGO QUANT ALTURA LARGURA _ DESCRIÇÃO\n\n"
                                  "A quantidade atual será preservada.\n\n"
                                  "Deseja continuar?"):
            return
        
        print("\n🔧 Iniciando correção de arquivos corrompidos...")
        arquivos_processados = 0
        arquivos_corrigidos = 0
        
        for numero in self.chapas.keys():
            if self.corrigir_arquivo_corrompido(numero):
                arquivos_corrigidos += 1
            arquivos_processados += 1
        
        # Recarregar dados
        self.carregar_chapas()
        self.preencher_dados_filtrados()
        
        # Mostrar resultado
        msg = f"✅ Processo concluído!\n\n"
        msg += f"Arquivos verificados: {arquivos_processados}\n"
        msg += f"Arquivos corrigidos: {arquivos_corrigidos}\n"
        msg += f"Arquivos já corretos: {arquivos_processados - arquivos_corrigidos}"
        
        messagebox.showinfo("Correção Concluída", msg)
        print(f"\n✅ Total: {arquivos_corrigidos} arquivos corrigidos de {arquivos_processados}")
    
    def completar_todos_tamanhos(self):
        """Completa os 7 tamanhos padrão em todos os materiais que precisam"""
        if not messagebox.askyesno("Completar Tamanhos Padrão",
                                  "Esta operação verificará todos os arquivos CHP e completará\n"
                                  "automaticamente os 7 tamanhos padrão nos materiais que tiverem\n"
                                  "menos de 7 linhas.\n\n"
                                  "Tamanhos padrão (ordem do sistema):\n"
                                  "1. 2740x1840\n"
                                  "2. 2740x1845\n"
                                  "3. 2740x1847\n"
                                  "4. 2747x1840\n"
                                  "5. 2745x1840\n"
                                  "6. 2745x1845\n"
                                  "7. 2747x1845\n\n"
                                  "Deseja continuar?"):
            return
        
        print("\n🔧 Iniciando processo de completar tamanhos padrão...")
        arquivos_processados = 0
        arquivos_completados = 0
        
        for numero in self.chapas.keys():
            if self.completar_tamanhos_padrao(numero):
                arquivos_completados += 1
            arquivos_processados += 1
        
        # Recarregar dados
        self.carregar_chapas()
        self.preencher_dados_filtrados()
        
        # Mostrar resultado
        msg = f"✅ Processo concluído!\n\n"
        msg += f"Arquivos processados: {arquivos_processados}\n"
        msg += f"Arquivos completados: {arquivos_completados}\n"
        msg += f"Arquivos que já tinham 7 linhas: {arquivos_processados - arquivos_completados}"
        
        messagebox.showinfo("Completar Tamanhos", msg)
            
    def sincronizar_quantidades(self):
        """Sincroniza quantidades - aplica a menor quantidade das 7 linhas para todas"""
        if not messagebox.askyesno("Confirmar Sincronização Completa", 
                                  "Esta operação irá:\n\n"
                                  "1️⃣ COMPLETAR arquivos com menos de 7 linhas\n"
                                  "2️⃣ CORRIGIR arquivos com formato incorreto\n"
                                  "3️⃣ SINCRONIZAR quantidades entre as 7 linhas\n"
                                  "4️⃣ ATIVAR todas as chapas desativadas\n\n"
                                  "⚠️ As quantidades EXISTENTES serão PRESERVADAS!\n"
                                  "Apenas a sincronização aplicará a menor quantidade.\n\n"
                                  "✅ Todas as chapas serão ATIVADAS automaticamente.\n\n"
                                  "Deseja continuar?"):
            return
        
        print("\n" + "="*80)
        print("🔄 INICIANDO SINCRONIZAÇÃO COMPLETA")
        print("="*80)
        
        # ETAPA 1: COMPLETAR TAMANHOS (preservando quantidades)
        print("\n📐 ETAPA 1/3: Completando arquivos com menos de 7 linhas...")
        print("-" * 80)
        arquivos_completados = 0
        for numero in list(self.chapas.keys()):
            if self.completar_tamanhos_padrao(numero):
                arquivos_completados += 1
        print(f"✅ {arquivos_completados} arquivo(s) completado(s)\n")
        
        # Recarregar chapas após completar
        self.carregar_chapas()
        
        # ETAPA 2: CORRIGIR ARQUIVOS CORROMPIDOS (preservando quantidades)
        print("🔧 ETAPA 2/3: Corrigindo arquivos com formato incorreto...")
        print("-" * 80)
        arquivos_corrigidos = 0
        for numero in list(self.chapas.keys()):
            if self.corrigir_arquivo_corrompido(numero):
                arquivos_corrigidos += 1
        print(f"✅ {arquivos_corrigidos} arquivo(s) corrigido(s)\n")
        
        # Recarregar chapas após corrigir
        self.carregar_chapas()
        
        # ETAPA 3: SINCRONIZAR QUANTIDADES
        print("🔄 ETAPA 3/3: Sincronizando quantidades entre as 7 linhas...")
        print("-" * 80)
            
        relatorio_sync = []
        arquivos_processados = 0
        arquivos_alterados = 0
        
        # Processar cada arquivo CHP
        for numero, dados_chapas in self.chapas.items():
            arquivo = dados_chapas['arquivo']
            caminho_arquivo = os.path.join(self.chp_path, arquivo)
            
            try:
                # Ler arquivo atual
                with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                    linhas = f.readlines()
                
                if len(linhas) < 7:
                    continue
                
                # Extrair quantidades das 7 primeiras linhas
                quantidades = []
                linhas_dados = []
                
                for i in range(7):
                    linha = linhas[i].strip()
                    partes = linha.split()
                    
                    if len(partes) >= 6:
                        try:
                            quantidade = int(partes[2])
                            quantidades.append(quantidade)
                            linhas_dados.append(partes)
                        except ValueError:
                            continue
                
                if len(quantidades) != 7:
                    continue
                    
                # Encontrar menor quantidade
                menor_quantidade = min(quantidades)
                
                # Obter quantidade ANTERIOR (antes da sincronização)
                quantidade_anterior = quantidades[0]  # Usar primeira linha como referência
                
                # Verificar se precisa sincronizar
                if all(q == menor_quantidade for q in quantidades):
                    # Todas já estão iguais
                    continue
                
                # Nome do material para relatório
                nome_material = "Desconhecido"
                material_espessura = 18
                if numero in self.materiais:
                    nome_material = self.materiais[numero]['nome']
                    material_espessura = self.materiais[numero].get('espessura', 18)
                
                # Aplicar menor quantidade a todas as linhas e ATIVAR todas
                novas_linhas = []
                for i in range(7):
                    partes = linhas_dados[i]
                    partes[0] = '1'  # ATIVAR chapa (campo ATIVO)
                    partes[2] = str(menor_quantidade)  # Atualizar quantidade
                    nova_linha = ' '.join(partes) + '\n'
                    novas_linhas.append(nova_linha)
                
                # Adicionar linhas restantes (se houver)
                if len(linhas) > 7:
                    novas_linhas.extend(linhas[7:])
                
                # Escrever arquivo atualizado
                with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                    f.writelines(novas_linhas)
                
                # REGISTRAR MOVIMENTAÇÃO NO HISTÓRICO
                if menor_quantidade != quantidade_anterior:
                    if menor_quantidade < quantidade_anterior:
                        # DIMINUIU = SAÍDA
                        tipo_mov = 'saida'
                        delta = quantidade_anterior - menor_quantidade
                        print(f"   📉 {nome_material[:40]}: {quantidade_anterior} → {menor_quantidade} (SAÍDA de {delta})")
                    else:
                        # AUMENTOU = ENTRADA
                        tipo_mov = 'entrada'
                        delta = menor_quantidade - quantidade_anterior
                        print(f"   📈 {nome_material[:40]}: {quantidade_anterior} → {menor_quantidade} (ENTRADA de {delta})")
                    
                    # Registrar no histórico
                    self.gerenciador_relatorios.registrar_movimentacao(
                        material_num=numero,
                        material_nome=nome_material,
                        tipo=tipo_mov,
                        quantidade=delta,
                        quantidade_anterior=quantidade_anterior,
                        quantidade_nova=menor_quantidade,
                        espessura=material_espessura
                    )
                
                # Adicionar ao relatório
                relatorio_sync.append({
                    'numero': numero,
                    'nome': nome_material,
                    'arquivo': arquivo,
                    'quantidades_antes': quantidades.copy(),
                    'quantidade_final': menor_quantidade
                })
                
                arquivos_alterados += 1
                
            except Exception as e:
                print(f"Erro ao processar {arquivo}: {e}")
                
            arquivos_processados += 1
        
        print(f"✅ {arquivos_alterados} arquivo(s) sincronizado(s)\n")
        
        print("="*80)
        print("✅ SINCRONIZAÇÃO COMPLETA FINALIZADA")
        print("="*80)
        print(f"📐 Arquivos completados: {arquivos_completados}")
        print(f"🔧 Arquivos corrigidos: {arquivos_corrigidos}")
        print(f"🔄 Arquivos sincronizados: {arquivos_alterados}")
        print(f"✅ Todas as chapas foram ATIVADAS automaticamente")
        print(f"📊 Total processados: {arquivos_processados}")
        print("="*80 + "\n")
        
        # Mostrar relatório
        self.mostrar_relatorio_sincronizacao(relatorio_sync, arquivos_processados, arquivos_alterados)
        
        # Atualizar dados
        self.carregar_chapas()
        self.preencher_dados()
        
    def mostrar_relatorio_sincronizacao(self, relatorio, total_processados, total_alterados):
        """Mostra relatório detalhado da sincronização"""
        # Criar janela de relatório
        janela = tk.Toplevel(self.root)
        janela.title("Relatório de Sincronização")
        janela.geometry("800x600")
        janela.resizable(True, True)
        janela.transient(self.root)
        janela.grab_set()
        
        # Centralizar janela
        janela.update_idletasks()
        x = (janela.winfo_screenwidth() // 2) - (800 // 2)
        y = (janela.winfo_screenheight() // 2) - (600 // 2)
        janela.geometry(f"800x600+{x}+{y}")
        
        # Frame principal
        main_frame = ttk.Frame(janela, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título e resumo
        titulo = ttk.Label(main_frame, text="Relatório de Sincronização de Quantidades", 
                          font=('Arial', 14, 'bold'))
        titulo.pack(pady=(0, 10))
        
        resumo = ttk.Label(main_frame, 
                          text=f"📊 {total_processados} arquivos processados | ✅ {total_alterados} arquivos alterados",
                          font=('Arial', 10))
        resumo.pack(pady=(0, 20))
        
        if not relatorio:
            # Nenhuma alteração necessária
            msg_frame = ttk.Frame(main_frame)
            msg_frame.pack(expand=True, fill=tk.BOTH)
            
            ttk.Label(msg_frame, text="🎉", font=('Arial', 48)).pack(pady=20)
            ttk.Label(msg_frame, text="Todos os arquivos já estão sincronizados!", 
                     font=('Arial', 12, 'bold')).pack()
            ttk.Label(msg_frame, text="Não foram necessárias alterações.", 
                     font=('Arial', 10)).pack(pady=5)
        else:
            # Mostrar alterações
            # Frame para texto com scroll
            text_frame = ttk.Frame(main_frame)
            text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
            
            # Texto com scrollbar
            text_scroll = tk.Scrollbar(text_frame)
            text_scroll.pack(side=tk.RIGHT, fill=tk.Y)
            
            text_widget = tk.Text(text_frame, yscrollcommand=text_scroll.set, 
                                 font=('Consolas', 9), wrap=tk.WORD)
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            text_scroll.config(command=text_widget.yview)
            
            # Gerar conteúdo do relatório
            conteudo = []
            conteudo.append("DETALHES DAS SINCRONIZAÇÕES REALIZADAS")
            conteudo.append("=" * 80)
            conteudo.append("")
            
            for item in relatorio:
                numero = item['numero']
                nome = item['nome'][:50]
                arquivo = item['arquivo']
                qtd_antes = item['quantidades_antes']
                qtd_final = item['quantidade_final']
                
                conteudo.append(f"📁 Material #{numero:03d} - {nome}")
                conteudo.append(f"   Arquivo: {arquivo}")
                conteudo.append(f"   Quantidades antes: {qtd_antes}")
                conteudo.append(f"   Quantidade final:  [{qtd_final}] (aplicada a todas as 7 linhas)")
                conteudo.append("-" * 60)
                conteudo.append("")
            
            # Inserir texto
            text_widget.insert('1.0', '\n'.join(conteudo))
            text_widget.config(state='disabled')
        
        # Botão fechar
        ttk.Button(main_frame, text="✅ Fechar", 
                  command=janela.destroy).pack(pady=(10, 0))
        
    def preencher_dados(self):
        """Preenche o treeview com os dados dos materiais e chapas"""
        # Criar checkboxes de espessura primeiro
        self.criar_checkboxes_espessura()
        
        # Limpar filtros
        self.filtro_busca = ""
        self.entry_busca.delete(0, tk.END)
        
        # Preencher com todos os dados
        self.preencher_dados_filtrados()
        
        # Verificar snapshots em background (não bloquear inicialização)
        self.root.after(1000, self._verificar_snapshots_background)
    
    def _verificar_snapshots_background(self):
        """Verifica e cria snapshots em background sem bloquear UI"""
        try:
            materiais_dict = {}
            for codigo, material in self.materiais.items():
                qtd = self.chapas.get(codigo, 0)
                materiais_dict[codigo] = {
                    'nome': material.get('nome', 'Material Sem Nome'),
                    'quantidade': qtd,
                    'espessura': material.get('espessura', 18)
                }
            self.gerenciador_relatorios.verificar_criar_snapshots(materiais_dict)
            
            # Verificar alertas de fim de período
            alertas = self.gerenciador_relatorios.verificar_alertas_fim_periodo()
            if alertas:
                mensagens = []
                for alerta in alertas:
                    mensagens.append(alerta['mensagem'])
                messagebox.showwarning("⚠️ ALERTA DE RELATÓRIOS", "\n\n".join(mensagens))
        except Exception as e:
            print(f"Erro ao verificar snapshots: {e}")

        
    def atualizar_dados(self):
        """Atualiza os dados recarregando os arquivos"""
        self.carregar_materiais()
        self.carregar_chapas()
        self.preencher_dados()
        messagebox.showinfo("Sucesso", "Dados atualizados com sucesso!")
    
    def atualizar_dados_sem_limpar_filtros(self):
        """Atualiza os dados mantendo os filtros ativos"""
        # Recarregar arquivos
        self.carregar_materiais()
        self.carregar_chapas()
        
        # Atualizar exibição mantendo filtros
        self.preencher_dados_filtrados()
        
    def obter_estoque_atual(self, material_num):
        """Obtém a quantidade atual de chapas de um material (menor valor entre as linhas)"""
        if material_num in self.chapas:
            quantidades = [chapa['quantidade'] for chapa in self.chapas[material_num]['chapas'] if chapa['ativo'] == 1]
            return min(quantidades) if quantidades else 0
        return 0
        
    def atualizar_quantidade_chapas(self, material_num, delta_quantidade, tipo_operacao='definir'):
        """Atualiza a quantidade de chapas no arquivo .TAB e registra no histórico"""
        if material_num not in self.chapas:
            messagebox.showerror("Erro", f"Arquivo de chapas não encontrado para material {material_num}")
            return False
            
        arquivo_chapa = self.chapas[material_num]['arquivo']
        caminho_arquivo = os.path.join(self.chp_path, arquivo_chapa)
        
        # Obter quantidade anterior
        qtd_anterior = self.obter_estoque_atual(material_num)
        
        print(f"\n🔧 Atualizando quantidade do material {material_num}:")
        print(f"   Arquivo: {arquivo_chapa}")
        print(f"   Quantidade anterior: {qtd_anterior}")
        print(f"   Delta: {delta_quantidade}")
        print(f"   Operação: {tipo_operacao}")
        
        try:
            # Ler arquivo atual
            with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                linhas = f.readlines()
            
            # Atualizar as 7 primeiras linhas
            novas_linhas = []
            for i in range(min(7, len(linhas))):
                linha = linhas[i].strip()
                if not linha:  # Pular linhas vazias
                    continue
                    
                # Formato: ATIVO CODIGO QUANT ALTURA LARGURA _ DESCRICAO
                partes = linha.split()
                
                if len(partes) >= 6:
                    ativo = '1'  # Forçar ATIVO ao atualizar
                    codigo = partes[1]
                    qtd_atual_linha = int(partes[2])
                    altura = partes[3]
                    largura = partes[4]
                    underscore = partes[5] if len(partes) > 5 else '_'
                    descricao = ' '.join(partes[6:]) if len(partes) > 6 else ''
                    
                    # Calcular nova quantidade
                    if tipo_operacao == 'definir':
                        # Definir total: usar o delta diretamente como valor final
                        nova_quantidade = delta_quantidade
                    else:
                        # Entrada/Saída: somar o delta
                        nova_quantidade = qtd_atual_linha + delta_quantidade
                    
                    # Garantir que não fique negativo
                    nova_quantidade = max(0, nova_quantidade)
                    
                    print(f"   Linha {i+1}: {qtd_atual_linha} → {nova_quantidade}")
                    
                    # Reconstruir linha mantendo o formato original
                    nova_linha = f"{ativo:<8}{codigo:<7}{nova_quantidade:<7}{altura:<7}{largura:<7}{underscore} {descricao}\n"
                    novas_linhas.append(nova_linha)
                else:
                    # Linha com formato incorreto, manter como está
                    print(f"   AVISO: Linha {i+1} com formato inesperado: {linha}")
                    novas_linhas.append(linha + '\n')
            
            # Adicionar linhas restantes (se houver)
            if len(linhas) > 7:
                novas_linhas.extend(linhas[7:])
            
            # Escrever arquivo atualizado
            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.writelines(novas_linhas)
            
            print(f"   ✅ Arquivo salvo com sucesso")
            
            # Recarregar chapas para pegar a nova quantidade
            self.carregar_chapas()
            
            # Obter nova quantidade e registrar no histórico
            qtd_nova = self.obter_estoque_atual(material_num)
            material_nome = self.materiais[material_num]['nome']
            material_espessura = self.materiais[material_num].get('espessura', 18)
            
            print(f"   Quantidade final: {qtd_nova}")
            
            self.gerenciador_relatorios.registrar_movimentacao(
                material_num=material_num,
                material_nome=material_nome,
                tipo=tipo_operacao,
                quantidade=abs(delta_quantidade),
                quantidade_anterior=qtd_anterior,
                quantidade_nova=qtd_nova,
                espessura=material_espessura
            )
                
            return True
            
        except Exception as e:
            erro_msg = f"Erro ao atualizar arquivo de chapas: {e}"
            print(erro_msg)
            import traceback
            traceback.print_exc()
            messagebox.showerror("Erro", erro_msg)
            return False
            
    def extrair_numero(self, valor_str):
        """Extrai o número de uma string que pode conter texto como '18mm' ou '18 mm'"""
        import re
        try:
            # Remover tudo exceto dígitos
            numeros = re.findall(r'\d+', str(valor_str))
            if numeros:
                return int(numeros[0])
            else:
                return 0
        except:
            return 0
            
    def abrir_janela_relatorios(self):
        """Abre janela com sistema de relatórios"""
        janela = tk.Toplevel(self.root)
        janela.title("Sistema de Relatórios")
        janela.geometry("1000x700")
        janela.configure(bg=self.cores['bg_escuro'])
        
        # Manter janela sempre visível
        janela.transient(self.root)
        janela.lift()
        janela.focus_force()
        
        # Criar notebook (abas)
        notebook = ttk.Notebook(janela)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Estilo para as abas
        style = ttk.Style()
        style.configure('TNotebook', background=self.cores['bg_escuro'])
        style.configure('TNotebook.Tab', background=self.cores['bg_medio'], foreground='white', padding=[20, 10])
        style.map('TNotebook.Tab', background=[('selected', self.cores['destaque'])])
        
        # ABA 1: RELATÓRIO DIÁRIO
        aba_diario = tk.Frame(notebook, bg=self.cores['bg_escuro'])
        notebook.add(aba_diario, text='📅 DIÁRIO')
        
        # Título
        tk.Label(aba_diario, text="RELATÓRIO DIÁRIO", 
                font=('Segoe UI', 16, 'bold'), bg=self.cores['bg_escuro'], 
                fg=self.cores['destaque']).pack(pady=10)
        
        # Seletor de data
        frame_data = tk.Frame(aba_diario, bg=self.cores['bg_escuro'])
        frame_data.pack(pady=10)
        
        tk.Label(frame_data, text="Selecionar Data:", font=('Segoe UI', 10), 
                bg=self.cores['bg_escuro'], fg='white').pack(side='left', padx=5)
        
        data_var = tk.StringVar(value=datetime.now().strftime('%d/%m/%Y'))
        entry_data = tk.Entry(frame_data, textvariable=data_var, font=('Segoe UI', 10), 
                             width=15, bg=self.cores['bg_medio'], fg='white', 
                             insertbackground='white')
        entry_data.pack(side='left', padx=5)
        
        def gerar_diario():
            try:
                data_str = data_var.get()
                # Converter DD/MM/YYYY para YYYY-MM-DD
                if '/' in data_str:
                    dia, mes, ano = data_str.split('/')
                    data_iso = f"{ano}-{mes}-{dia}"
                else:
                    data_iso = data_str
                
                relatorio = self.gerenciador_relatorios.gerar_relatorio_diario(data_iso)
                
                # Formatar para exibição
                texto = self._formatar_relatorio_diario(relatorio)
                
                # Mostrar preview
                text_preview.delete('1.0', tk.END)
                text_preview.insert('1.0', texto)
                
                # Salvar automaticamente
                self._salvar_relatorio_diario_auto(relatorio, data_iso)
                
                # Manter foco na janela
                text_preview.master.master.master.lift()
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao gerar relatório: {str(e)}")
        
        tk.Button(frame_data, text="🔍 Gerar Relatório", command=gerar_diario,
                 bg=self.cores['destaque'], fg='black', font=('Segoe UI', 10, 'bold'),
                 relief='flat', padx=20, pady=8).pack(side='left', padx=5)
        
        # Preview do relatório
        frame_preview = tk.Frame(aba_diario, bg=self.cores['bg_escuro'])
        frame_preview.pack(fill='both', expand=True, padx=20, pady=10)
        
        tk.Label(frame_preview, text="Preview:", font=('Segoe UI', 10, 'bold'),
                bg=self.cores['bg_escuro'], fg='white').pack(anchor='w')
        
        text_preview = tk.Text(frame_preview, bg=self.cores['bg_medio'], fg='white',
                              font=('Consolas', 9), insertbackground='white')
        scroll_preview = tk.Scrollbar(frame_preview, command=text_preview.yview)
        text_preview.config(yscrollcommand=scroll_preview.set)
        scroll_preview.pack(side='right', fill='y')
        text_preview.pack(fill='both', expand=True)
        
        # Botões de exportação
        frame_export = tk.Frame(aba_diario, bg=self.cores['bg_escuro'])
        frame_export.pack(pady=10)
        
        def exportar_a4():
            try:
                data_str = data_var.get()
                # Converter DD/MM/YYYY para YYYY-MM-DD
                if '/' in data_str:
                    dia, mes, ano = data_str.split('/')
                    data_iso = f"{ano}-{mes}-{dia}"
                else:
                    data_iso = data_str
                
                relatorio = self.gerenciador_relatorios.gerar_relatorio_diario(data_iso)
                arquivo = self.exportador.exportar_diario_a4(relatorio)
                messagebox.showinfo("Sucesso", f"Relatório exportado para:\n{arquivo}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao exportar: {str(e)}")
        
        def exportar_zebra():
            try:
                data_str = data_var.get()
                # Converter DD/MM/YYYY para YYYY-MM-DD
                if '/' in data_str:
                    dia, mes, ano = data_str.split('/')
                    data_iso = f"{ano}-{mes}-{dia}"
                else:
                    data_iso = data_str
                
                relatorio = self.gerenciador_relatorios.gerar_relatorio_diario(data_iso)
                arquivo = self.exportador.exportar_diario_zebra(relatorio)
                messagebox.showinfo("Sucesso", f"Etiquetas ZPL exportadas para:\n{arquivo}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao exportar: {str(e)}")
        
        tk.Button(frame_export, text="📄 Exportar A4 (TXT)", command=exportar_a4,
                 bg=self.cores['sucesso'], fg='black', font=('Segoe UI', 10, 'bold'),
                 relief='flat', padx=20, pady=10).pack(side='left', padx=5)
        
        tk.Button(frame_export, text="🏷️ Exportar Zebra (ZPL)", command=exportar_zebra,
                 bg=self.cores['info'], fg='black', font=('Segoe UI', 10, 'bold'),
                 relief='flat', padx=20, pady=10).pack(side='left', padx=5)
        
        # ABA 2: RELATÓRIO MENSAL
        aba_mensal = tk.Frame(notebook, bg=self.cores['bg_escuro'])
        notebook.add(aba_mensal, text='📊 MENSAL')
        
        tk.Label(aba_mensal, text="RELATÓRIO MENSAL", 
                font=('Segoe UI', 16, 'bold'), bg=self.cores['bg_escuro'], 
                fg=self.cores['destaque']).pack(pady=10)
        
        # Seletores de mês/ano
        frame_periodo_m = tk.Frame(aba_mensal, bg=self.cores['bg_escuro'])
        frame_periodo_m.pack(pady=10)
        
        tk.Label(frame_periodo_m, text="Mês:", font=('Segoe UI', 10), 
                bg=self.cores['bg_escuro'], fg='white').pack(side='left', padx=5)
        
        mes_var = tk.StringVar(value=str(datetime.now().month).zfill(2))
        entry_mes = tk.Entry(frame_periodo_m, textvariable=mes_var, font=('Segoe UI', 10), 
                            width=5, bg=self.cores['bg_medio'], fg='white', 
                            insertbackground='white')
        entry_mes.pack(side='left', padx=5)
        
        tk.Label(frame_periodo_m, text="Ano:", font=('Segoe UI', 10), 
                bg=self.cores['bg_escuro'], fg='white').pack(side='left', padx=5)
        
        ano_var = tk.StringVar(value=str(datetime.now().year))
        entry_ano = tk.Entry(frame_periodo_m, textvariable=ano_var, font=('Segoe UI', 10), 
                            width=8, bg=self.cores['bg_medio'], fg='white', 
                            insertbackground='white')
        entry_ano.pack(side='left', padx=5)
        
        def gerar_mensal():
            try:
                mes = int(mes_var.get())
                ano = int(ano_var.get())
                
                materiais_dict = {}
                for codigo, material in self.materiais.items():
                    qtd = self.chapas.get(codigo, 0)
                    materiais_dict[codigo] = {
                        'nome': material.get('nome', 'Material Sem Nome'),
                        'quantidade': qtd,
                        'espessura': material.get('espessura', 18)
                    }
                
                # Formato YYYY-MM
                ano_mes = f"{ano}-{mes:02d}"
                relatorio = self.gerenciador_relatorios.gerar_relatorio_mensal(ano_mes)
                
                # Formatar para exibição
                texto = self._formatar_relatorio_mensal(relatorio, mes, ano)
                
                text_preview_m.delete('1.0', tk.END)
                text_preview_m.insert('1.0', texto)
                
                # Salvar automaticamente
                self._salvar_relatorio_mensal_auto(texto, mes, ano)
                
                # Manter foco na janela
                text_preview_m.master.master.master.lift()
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao gerar relatório: {str(e)}")
        
        tk.Button(frame_periodo_m, text="🔍 Gerar Relatório", command=gerar_mensal,
                 bg=self.cores['destaque'], fg='black', font=('Segoe UI', 10, 'bold'),
                 relief='flat', padx=20, pady=8).pack(side='left', padx=5)
        
        # Preview
        frame_preview_m = tk.Frame(aba_mensal, bg=self.cores['bg_escuro'])
        frame_preview_m.pack(fill='both', expand=True, padx=20, pady=10)
        
        text_preview_m = tk.Text(frame_preview_m, bg=self.cores['bg_medio'], fg='white',
                                font=('Consolas', 9), insertbackground='white')
        scroll_preview_m = tk.Scrollbar(frame_preview_m, command=text_preview_m.yview)
        text_preview_m.config(yscrollcommand=scroll_preview_m.set)
        scroll_preview_m.pack(side='right', fill='y')
        text_preview_m.pack(fill='both', expand=True)
        
        # Botões de exportação
        frame_export_m = tk.Frame(aba_mensal, bg=self.cores['bg_escuro'])
        frame_export_m.pack(pady=10)
        
        def exportar_mensal_txt():
            try:
                mes = int(mes_var.get())
                ano = int(ano_var.get())
                
                materiais_dict = {}
                for codigo, material in self.materiais.items():
                    qtd = self.chapas.get(codigo, 0)
                    materiais_dict[codigo] = {
                        'nome': material.get('nome', 'Material Sem Nome'),
                        'quantidade': qtd,
                        'espessura': material.get('espessura', 18)
                    }
                
                relatorio = self.gerenciador_relatorios.gerar_relatorio_mensal(mes, ano, materiais_dict)
                
                # Salvar como TXT
                pasta_rel = os.path.join(self.base_path, 'RELATORIOS')
                os.makedirs(pasta_rel, exist_ok=True)
                arquivo = os.path.join(pasta_rel, f"relatorio_mensal_{mes:02d}_{ano}.txt")
                
                with open(arquivo, 'w', encoding='utf-8') as f:
                    f.write(relatorio)
                
                messagebox.showinfo("Sucesso", f"Relatório exportado para:\n{arquivo}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao exportar: {str(e)}")
        
        def exportar_mensal_blocok():
            try:
                mes = int(mes_var.get())
                ano = int(ano_var.get())
                
                materiais_dict = {}
                for codigo, material in self.materiais.items():
                    qtd = self.chapas.get(codigo, 0)
                    materiais_dict[codigo] = {
                        'nome': material.get('nome', 'Material Sem Nome'),
                        'quantidade': qtd,
                        'espessura': material.get('espessura', 18)
                    }
                
                arquivo = self.exportador.exportar_mensal_bloco_k(mes, ano, materiais_dict, 
                                                                   self.gerenciador_relatorios)
                messagebox.showinfo("Sucesso", f"Bloco K exportado para:\n{arquivo}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao exportar: {str(e)}")
        
        tk.Button(frame_export_m, text="📄 Exportar TXT", command=exportar_mensal_txt,
                 bg=self.cores['sucesso'], fg='black', font=('Segoe UI', 10, 'bold'),
                 relief='flat', padx=20, pady=10).pack(side='left', padx=5)
        
        tk.Button(frame_export_m, text="📋 Exportar Bloco K", command=exportar_mensal_blocok,
                 bg=self.cores['aviso'], fg='black', font=('Segoe UI', 10, 'bold'),
                 relief='flat', padx=20, pady=10).pack(side='left', padx=5)
        
        # ABA 3: RELATÓRIO ANUAL
        aba_anual = tk.Frame(notebook, bg=self.cores['bg_escuro'])
        notebook.add(aba_anual, text='📈 ANUAL')
        
        tk.Label(aba_anual, text="RELATÓRIO ANUAL", 
                font=('Segoe UI', 16, 'bold'), bg=self.cores['bg_escuro'], 
                fg=self.cores['destaque']).pack(pady=10)
        
        # Seletor de ano
        frame_periodo_a = tk.Frame(aba_anual, bg=self.cores['bg_escuro'])
        frame_periodo_a.pack(pady=10)
        
        tk.Label(frame_periodo_a, text="Ano:", font=('Segoe UI', 10), 
                bg=self.cores['bg_escuro'], fg='white').pack(side='left', padx=5)
        
        ano_a_var = tk.StringVar(value=str(datetime.now().year))
        entry_ano_a = tk.Entry(frame_periodo_a, textvariable=ano_a_var, font=('Segoe UI', 10), 
                              width=8, bg=self.cores['bg_medio'], fg='white', 
                              insertbackground='white')
        entry_ano_a.pack(side='left', padx=5)
        
        def gerar_anual():
            try:
                ano = int(ano_a_var.get())
                
                materiais_dict = {}
                for codigo, material in self.materiais.items():
                    qtd = self.chapas.get(codigo, 0)
                    materiais_dict[codigo] = {
                        'nome': material.get('nome', 'Material Sem Nome'),
                        'quantidade': qtd,
                        'espessura': material.get('espessura', 18)
                    }
                
                relatorio = self.gerenciador_relatorios.gerar_relatorio_anual(str(ano))
                
                # Formatar para exibição
                texto = self._formatar_relatorio_anual(relatorio, ano)
                
                text_preview_a.delete('1.0', tk.END)
                text_preview_a.insert('1.0', texto)
                
                # Salvar automaticamente
                self._salvar_relatorio_anual_auto(texto, ano)
                
                # Manter foco na janela
                text_preview_a.master.master.master.lift()
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao gerar relatório: {str(e)}")
        
        tk.Button(frame_periodo_a, text="🔍 Gerar Relatório", command=gerar_anual,
                 bg=self.cores['destaque'], fg='black', font=('Segoe UI', 10, 'bold'),
                 relief='flat', padx=20, pady=8).pack(side='left', padx=5)
        
        # Preview
        frame_preview_a = tk.Frame(aba_anual, bg=self.cores['bg_escuro'])
        frame_preview_a.pack(fill='both', expand=True, padx=20, pady=10)
        
        text_preview_a = tk.Text(frame_preview_a, bg=self.cores['bg_medio'], fg='white',
                                font=('Consolas', 9), insertbackground='white')
        scroll_preview_a = tk.Scrollbar(frame_preview_a, command=text_preview_a.yview)
        text_preview_a.config(yscrollcommand=scroll_preview_a.set)
        scroll_preview_a.pack(side='right', fill='y')
        text_preview_a.pack(fill='both', expand=True)
        
        # Botões de exportação
        frame_export_a = tk.Frame(aba_anual, bg=self.cores['bg_escuro'])
        frame_export_a.pack(pady=10)
        
        def exportar_anual_txt():
            try:
                ano = int(ano_a_var.get())
                
                materiais_dict = {}
                for codigo, material in self.materiais.items():
                    qtd = self.chapas.get(codigo, 0)
                    materiais_dict[codigo] = {
                        'nome': material.get('nome', 'Material Sem Nome'),
                        'quantidade': qtd,
                        'espessura': material.get('espessura', 18)
                    }
                
                relatorio = self.gerenciador_relatorios.gerar_relatorio_anual(ano, materiais_dict)
                
                # Salvar como TXT
                pasta_rel = os.path.join(self.base_path, 'RELATORIOS')
                os.makedirs(pasta_rel, exist_ok=True)
                arquivo = os.path.join(pasta_rel, f"relatorio_anual_{ano}.txt")
                
                with open(arquivo, 'w', encoding='utf-8') as f:
                    f.write(relatorio)
                
                messagebox.showinfo("Sucesso", f"Relatório exportado para:\n{arquivo}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao exportar: {str(e)}")
        
        def exportar_anual_blocok():
            try:
                ano = int(ano_a_var.get())
                
                materiais_dict = {}
                for codigo, material in self.materiais.items():
                    qtd = self.chapas.get(codigo, 0)
                    materiais_dict[codigo] = {
                        'nome': material.get('nome', 'Material Sem Nome'),
                        'quantidade': qtd,
                        'espessura': material.get('espessura', 18)
                    }
                
                arquivo = self.exportador.exportar_anual_bloco_k(ano, materiais_dict, 
                                                                  self.gerenciador_relatorios)
                messagebox.showinfo("Sucesso", f"Bloco K exportado para:\n{arquivo}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao exportar: {str(e)}")
        
        tk.Button(frame_export_a, text="📄 Exportar TXT", command=exportar_anual_txt,
                 bg=self.cores['sucesso'], fg='black', font=('Segoe UI', 10, 'bold'),
                 relief='flat', padx=20, pady=10).pack(side='left', padx=5)
        
        tk.Button(frame_export_a, text="📋 Exportar Bloco K", command=exportar_anual_blocok,
                 bg=self.cores['aviso'], fg='black', font=('Segoe UI', 10, 'bold'),
                 relief='flat', padx=20, pady=10).pack(side='left', padx=5)
    
    def _formatar_relatorio_mensal(self, relatorio, mes, ano):
        """Formata relatório mensal para exibição"""
        if 'erro' in relatorio:
            return f"ERRO: {relatorio['erro']}\nCrie um snapshot primeiro alterando algum material no dia 1º do mês."
        
        linhas = []
        linhas.append("=" * 80)
        linhas.append(" " * 25 + f"RELATÓRIO MENSAL - {mes:02d}/{ano}")
        linhas.append("=" * 80)
        linhas.append(f"\nTotal de Movimentações: {relatorio['total_movimentacoes']}")
        linhas.append(f"Materiais Movimentados: {relatorio['materiais_movimentados']}")
        linhas.append(f"Total Entradas: {relatorio['total_entradas_mes']}")
        linhas.append(f"Total Saídas: {relatorio['total_saidas_mes']}")
        
        linhas.append("\n" + "-" * 80)
        linhas.append("TOP 10 MAIS USADOS (SAÍDAS):")
        linhas.append("-" * 80)
        for i, (codigo, dados) in enumerate(relatorio['top_10_mais_usados'], 1):
            linhas.append(f"{i:2d}. {codigo:>3} - {dados['nome'][:45]:45} | Saídas: {dados['saidas']:5d}")
        
        linhas.append("\n" + "-" * 80)
        linhas.append("TOP 10 MAIS COMPRADOS (ENTRADAS):")
        linhas.append("-" * 80)
        for i, (codigo, dados) in enumerate(relatorio['top_10_mais_comprados'], 1):
            linhas.append(f"{i:2d}. {codigo:>3} - {dados['nome'][:45]:45} | Entradas: {dados['entradas']:5d}")
        
        linhas.append("\n" + "=" * 80)
        return "\n".join(linhas)
    
    def _salvar_relatorio_mensal_auto(self, texto, mes, ano):
        """Salva relatório mensal automaticamente"""
        try:
            meses = {
                1: 'Janeiro', 2: 'Fevereiro', 3: 'Março', 4: 'Abril',
                5: 'Maio', 6: 'Junho', 7: 'Julho', 8: 'Agosto',
                9: 'Setembro', 10: 'Outubro', 11: 'Novembro', 12: 'Dezembro'
            }
            
            pasta_ano = os.path.join(self.pasta_relatorios, str(ano))
            pasta_mes = os.path.join(pasta_ano, f"{mes:02d} - {meses[mes]}")
            os.makedirs(pasta_mes, exist_ok=True)
            
            arquivo = os.path.join(pasta_mes, f"mensal_{mes:02d}-{ano}.txt")
            
            with open(arquivo, 'w', encoding='utf-8') as f:
                f.write(texto)
                f.write(f"\n\n[Salvo automaticamente em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}]")
        except Exception as e:
            print(f"Erro ao salvar relatório mensal: {e}")
    
    def _formatar_relatorio_anual(self, relatorio, ano):
        """Formata relatório anual para exibição"""
        if 'erro' in relatorio:
            return f"ERRO: {relatorio['erro']}\nCrie um snapshot primeiro alterando algum material no dia 1º de janeiro."
        
        linhas = []
        linhas.append("=" * 80)
        linhas.append(" " * 30 + f"RELATÓRIO ANUAL - {ano}")
        linhas.append("=" * 80)
        linhas.append(f"\nTotal de Movimentações: {relatorio['total_movimentacoes']}")
        linhas.append(f"Materiais Movimentados: {relatorio['materiais_movimentados']}")
        linhas.append(f"Total Entradas: {relatorio['total_entradas_ano']}")
        linhas.append(f"Total Saídas: {relatorio['total_saidas_ano']}")
        
        linhas.append("\n" + "-" * 80)
        linhas.append("TOP 10 CORES MAIS UTILIZADAS:")
        linhas.append("-" * 80)
        for i, (codigo, dados) in enumerate(relatorio['top_10_cores'], 1):
            linhas.append(f"{i:2d}. {codigo:>3} - {dados['nome'][:45]:45} | Saídas: {dados['saidas']:5d}")
        
        linhas.append("\n" + "=" * 80)
        return "\n".join(linhas)
    
    def _salvar_relatorio_anual_auto(self, texto, ano):
        """Salva relatório anual automaticamente"""
        try:
            pasta_ano = os.path.join(self.pasta_relatorios, str(ano))
            os.makedirs(pasta_ano, exist_ok=True)
            
            arquivo = os.path.join(pasta_ano, f"anual_{ano}.txt")
            
            with open(arquivo, 'w', encoding='utf-8') as f:
                f.write(texto)
                f.write(f"\n\n[Salvo automaticamente em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}]")
        except Exception as e:
            print(f"Erro ao salvar relatório anual: {e}")
    
    def _formatar_relatorio_diario(self, relatorio):
        """Formata relatório diário para exibição"""
        linhas = []
        linhas.append("=" * 80)
        linhas.append(" " * 25 + "RELATÓRIO DIÁRIO")
        linhas.append("=" * 80)
        linhas.append(f"\nData: {relatorio['data']}")
        linhas.append(f"Total de Movimentações: {relatorio['quantidade_movimentacoes']}")
        linhas.append("\n" + "-" * 80)
        linhas.append("ENTRADAS:")
        linhas.append("-" * 80)
        
        if relatorio['entradas']:
            for e in relatorio['entradas']:
                hora = e['data_hora'].split()[1][:5]
                linhas.append(f"  {hora} - {e['material_codigo']:03d} {e['material_nome'][:40]} +{e['delta']}")
            linhas.append(f"\nTotal Entradas: {relatorio['total_entradas']}")
        else:
            linhas.append("  Nenhuma entrada")
        
        linhas.append("\n" + "-" * 80)
        linhas.append("SAÍDAS:")
        linhas.append("-" * 80)
        
        if relatorio['saidas']:
            for s in relatorio['saidas']:
                hora = s['data_hora'].split()[1][:5]
                linhas.append(f"  {hora} - {s['material_codigo']:03d} {s['material_nome'][:40]} -{s['delta']}")
            linhas.append(f"\nTotal Saídas: {relatorio['total_saidas']}")
        else:
            linhas.append("  Nenhuma saída")
        
        linhas.append("\n" + "=" * 80)
        return "\n".join(linhas)
    
    def _salvar_relatorio_diario_auto(self, relatorio, data_iso):
        """Salva relatório diário automaticamente em arquivo"""
        try:
            # Criar estrutura de pastas: RELATORIOS_ESTOQUE/2025/12 - Dezembro/
            ano, mes, dia = data_iso.split('-')
            meses = {
                '01': 'Janeiro', '02': 'Fevereiro', '03': 'Março',
                '04': 'Abril', '05': 'Maio', '06': 'Junho',
                '07': 'Julho', '08': 'Agosto', '09': 'Setembro',
                '10': 'Outubro', '11': 'Novembro', '12': 'Dezembro'
            }
            
            pasta_ano = os.path.join(self.pasta_relatorios, ano)
            pasta_mes = os.path.join(pasta_ano, f"{mes} - {meses[mes]}")
            os.makedirs(pasta_mes, exist_ok=True)
            
            # Salvar arquivo
            arquivo = os.path.join(pasta_mes, f"diario_{dia}-{mes}-{ano}.txt")
            texto = self._formatar_relatorio_diario(relatorio)
            
            with open(arquivo, 'w', encoding='utf-8') as f:
                f.write(texto)
                f.write(f"\n\n[Salvo automaticamente em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}]")
        except Exception as e:
            print(f"Erro ao salvar relatório automático: {e}")
    
    def gerar_relatorio(self):
        """Gera relatório do estoque"""
        relatorio = []
        relatorio.append("RELATÓRIO DE ESTOQUE DE CHAPAS MDF")
        relatorio.append("=" * 50)
        relatorio.append(f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        relatorio.append("")
        
        for numero, material in self.materiais.items():
            nome = material.get('nome', 'Material Sem Nome')
            espessura = material.get('espessura', 18)
            qtd_min = material.get('qtd_min', 10)
            qtd_atual = self.obter_estoque_atual(numero)
            
            status = "OK"
            if qtd_atual == 0:
                status = "ZERADO"
            elif qtd_atual <= qtd_min:
                status = "ABAIXO DO MÍNIMO"
            
            relatorio.append(f"Material: {nome}")
            relatorio.append(f"  Espessura: {espessura}mm")
            relatorio.append(f"  Quantidade Atual: {qtd_atual}")
            relatorio.append(f"  Quantidade Mínima: {qtd_min}")
            relatorio.append(f"  Status: {status}")
            relatorio.append("-" * 30)
        
        # Salvar relatório
        arquivo_relatorio = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Arquivo de Texto", "*.txt"), ("Todos os Arquivos", "*.*")],
            title="Salvar Relatório"
        )
        
        if arquivo_relatorio:
            with open(arquivo_relatorio, 'w', encoding='utf-8') as f:
                f.write('\n'.join(relatorio))
            messagebox.showinfo("Sucesso", f"Relatório salvo em: {arquivo_relatorio}")
        
    def executar(self):
        """Executa o programa principal"""
        self.root.mainloop()


if __name__ == "__main__":
    try:
        app = EstoqueChapas()
        app.executar()
    except Exception as e:
        messagebox.showerror("Erro Fatal", f"Erro ao iniciar programa: {e}")