# Sistema de Controle de Estoque - Chapas MDF

## Descrição
Sistema desenvolvido em Python para gerenciar o estoque de chapas MDF do software Corte Certo.

## Funcionalidades
- ✅ Leitura automática dos arquivos de materiais (.INI) e chapas (.TAB)
- ✅ Interface gráfica intuitiva com sistema de filtros
- ✅ **🔍 Campo de busca** para encontrar materiais por nome ou código (M001, M002, etc.)
- ✅ **📏 Filtro por espessura** com checkboxes para cada espessura disponível
- ✅ **🖱️ Edição por duplo clique** - clique duas vezes em qualquer material para editar
- ✅ **✏️ Edição completa** - nome do material, entrada, saída e definição de estoque (mantém todos os tamanhos)
- ✅ **📊 Códigos de material** - exibição clara dos códigos (M001, M002, etc.) na tabela
- ✅ **🔄 Sincronização automática** - corrige quantidades desbalanceadas do Corte Certo
- ✅ Alertas visuais para estoque mínimo e zerado
- ✅ Relatório de estoque exportável (respeitando filtros ativos)
- ✅ Validação de dados de entrada

## Estrutura de Arquivos Esperada
```
C:\CC_DATA_BASE\
├── MAT\
│   ├── M1.INI      (Material 1)
│   ├── M12.INI     (Material 12)
│   └── ...
└── CHP\
    ├── CHP00001.TAB (Chapas do Material 1)
    ├── CHP00012.TAB (Chapas do Material 12)
    └── ...
```

## Formato dos Arquivos

### Arquivos MAT (Materiais) - Formato .INI
```ini
[DEFAULT]
CAMPO01=TITANIO TRAMA 18mm MDF
GIRO=1
ESPESSURA=18

[ESTOQUE]
QTD_MIN_CHP=10
```

**Campos:**
- `CAMPO01`: Nome do material (CORRIGIDO: era CAMPO1, agora é CAMPO01)
- `GIRO`: 1=pode rotacionar, 0=não pode rotacionar
- `ESPESSURA`: Espessura em mm
- `QTD_MIN_CHP`: Quantidade mínima para alerta

### Arquivos CHP (Chapas) - Formato .TAB
```
1       1   9999 2740.0 1840.0 _ ABCDEFG12345
1       2   9999 2740.0 1845.0 _ ABCDEFG12345
1       3   9999 2740.0 1847.0 _ ABCDEFG12345
1       4   9999 2745.0 1840.0 _ ABCDEFG12345
1       5   9999 2747.0 1840.0 _ ABCDEFG12345
1       6   9999 2747.0 1847.0 _ ABCDEFG12345
1       7   9999 2745.0 1845.0 _ ABCDEFG12345
```

**Colunas:**
1. ATIVO (1=ativo, 0=inativo)
2. CODIGO (código da variação)
3. QUANTIDADE (quantidade em estoque)
4. ALTURA (altura da chapa em mm)
5. LARGURA (largura da chapa em mm)
6. _ (separador)
7. DESCRIÇÃO (descrição da chapa)

## Como Usar

### 1. Pré-requisitos
- Python 3.6 ou superior instalado
- Arquivos do Corte Certo organizados conforme estrutura esperada

### 2. Executar o Programa
```bash
python estoque_chapas.py
```

### 3. Interface Principal
- **Lista de Materiais**: Mostra todos os materiais com status de estoque
- **🔍 Busca**: Campo para filtrar materiais por nome (busca em tempo real)
- **📏 Filtros de Espessura**: Checkboxes para mostrar apenas espessuras desejadas
- **Controles**: Seleção de material, quantidade e botões de entrada/saída
- **Cores de Alerta**:
  - 🟢 Verde: Estoque OK
  - 🟡 Amarelo: Estoque no mínimo
  - 🔴 Vermelho: Estoque zerado

### 4. Sistema de Filtros

#### Busca por Nome
- Digite qualquer parte do nome do material
- Filtragem em tempo real conforme você digita
- Não diferencia maiúsculas e minúsculas
- Botão "Limpar" para resetar a busca

#### Filtro por Espessura
- Checkboxes para cada espessura disponível no estoque
- Por padrão, todas as espessuras estão marcadas
- Desmarque espessuras que não quer ver
- Funciona em combinação com a busca por nome

### 5. Operações

#### Editar Material (Duplo Clique)
1. **Duplo clique** em qualquer linha da tabela
2. Janela de edição abrirá com:
   - **Nome do material**: Pode ser editado diretamente
   - **Quantidade atual**: Exibida para referência
   - **Operações disponíveis**:
     - ➕ **Entrada**: Adicionar chapas ao estoque
     - ➖ **Saída**: Remover chapas do estoque  
     - 🔄 **Definir Total**: Definir quantidade absoluta
3. Digite a quantidade desejada
4. Clique "💾 Salvar" ou pressione Enter

#### Sincronizar Quantidades
**Problema do Corte Certo**: Quando o software gera planos de corte, às vezes atualiza apenas uma das 7 linhas de um material, criando quantidades inconsistentes.

**Solução do Sistema**:
1. Clique no botão "🔄 Sincronizar Quantidades"
2. Sistema confirma operação (mostra aviso explicativo)
3. Para cada arquivo CHP:
   - Analisa as quantidades das 7 linhas
   - Identifica a **menor quantidade**
   - Aplica essa quantidade para **todas as 7 linhas**
4. Mostra relatório detalhado das sincronizações

**Exemplo prático**:
```
ANTES:  [50, 50, 50, 50, 50, 50, 49]  ← linha 7 diferente
DEPOIS: [49, 49, 49, 49, 49, 49, 49]  ← todas iguais (menor valor)
```

#### Validações Automáticas
- ✅ Nome não pode ficar vazio
- ✅ Quantidade não pode ser negativa
- ✅ Saída não pode exceder estoque disponível
- ✅ Atualização simultânea de arquivo INI e TAB

#### Gerar Relatório
1. Use filtros (busca/espessura) se desejar relatório específico
2. Clique em "📊 Relatório Estoque"
3. Escolha local para salvar o arquivo .txt
4. O relatório incluirá apenas itens visíveis na lista filtrada

### 6. Exemplos de Uso

#### Cenário: Editar nome de um material
1. Duplo clique no material desejado
2. Altere o nome no campo "Nome do Material"
3. Clique "Salvar" - arquivo INI será atualizado automaticamente

#### Cenário: Recebimento de 50 chapas
1. Duplo clique no material
2. Selecione "➕ Entrada"
3. Digite "50" na quantidade
4. Clique "Salvar" - todas as 7 linhas do arquivo CHP serão atualizadas

#### Cenário: Definir estoque exato
1. Duplo clique no material
2. Selecione "🔄 Definir Total"
3. Digite a quantidade total desejada (ex: "100")
4. Sistema calculará automaticamente a diferença e ajustará

#### Cenário: Sincronizar após usar Corte Certo
1. Após gerar plano de corte no Corte Certo
2. Abrir sistema de controle de estoque
3. Clicar "🔄 Sincronizar Quantidades"
4. Confirmar operação
5. Ver relatório detalhado com todas as correções feitas
6. Estoque automaticamente balanceado

#### Cenário: Buscar e filtrar antes de editar
1. Digite "titânio" na busca
2. Desmarque todas espessuras exceto "18mm"
3. Duplo clique no resultado filtrado
4. Faça as alterações necessárias

## Relação Entre Arquivos
O sistema vincula automaticamente os arquivos pelos números:
- `M1.INI` ↔ `CHP00001.TAB`
- `M12.INI` ↔ `CHP00012.TAB`
- `M99.INI` ↔ `CHP00099.TAB`

## Validações Implementadas
- ✅ Verificação de diretórios obrigatórios
- ✅ Validação de formato dos arquivos
- ✅ Controle de estoque negativo
- ✅ Verificação de estoque suficiente para saída
- ✅ Tratamento de erros de leitura/escrita

## Backup Recomendado
**IMPORTANTE**: Faça backup dos arquivos antes de usar o sistema!
```bash
# Sugestão de backup
xcopy "C:\CC_DATA_BASE" "C:\CC_DATA_BASE_BACKUP" /E /I /Y
```

## Suporte e Problemas
- Verifique se os caminhos estão corretos
- Certifique-se de que o Python está instalado
- Confirme que os arquivos seguem o formato esperado
- Em caso de erro, verifique as permissões de escrita

## Exemplo de Uso Prático

### Cenário: Recebimento de 50 chapas de Titânio
1. Abrir o programa
2. Selecionar "001 - TITANIO TRAMA 18mm MDF"
3. Digitar "50" na quantidade
4. Clicar "⬆️ ENTRADA"
5. Sistema atualiza todas as 7 linhas do arquivo CHP00001.TAB

### Cenário: Saída de 15 chapas para corte
1. Selecionar o material desejado
2. Digitar "15" na quantidade
3. Clicar "⬇️ SAÍDA"
4. Sistema valida estoque e atualiza arquivos

## Log de Alterações
- v1.0 - Sistema base com todas funcionalidades principais
- v1.1 - **NOVOS RECURSOS ADICIONADOS:**
  - ✅ **Campo de busca em tempo real** por nome do material
  - ✅ **Filtros por espessura** com checkboxes selecionáveis  
  - ✅ **Correção crítica**: Leitura correta do campo `CAMPO01=` (era `CAMPO1=`)
  - ✅ **Interface expandida** para acomodar novos filtros
  - ✅ **Relatórios filtrados** - exporta apenas itens visíveis na tela
  - ✅ **Materiais de teste adicionais** com diferentes espessuras (6mm, 12mm, 15mm, 18mm, 25mm)
  - ✅ **Validações aprimoradas** e melhor UX
- v1.2 - **CORREÇÃO DE COMPATIBILIDADE:**
  - 🔧 **Formato INI corrigido**: Arquivos agora incluem seção `[DEFAULT]` obrigatória
  - 🔧 **Parser robusto**: Sistema lida com arquivos INI com ou sem seção automaticamente
  - 🔧 **Tratamento de erros melhorado**: Maior compatibilidade com diferentes formatos de arquivo
  - ✅ **Sistema 100% funcional** - todos os erros de leitura corrigidos
- v1.3 - **COMPATIBILIDADE TOTAL COM CORTE CERTO:**
  - 🎯 **Leitura perfeita dos arquivos reais**: Suporte completo ao formato original do Corte Certo
  - 🔧 **Seção [DESC] com CAMPO1=**: Lê corretamente o nome dos materiais
  - 🔧 **Seção [PROP_FISIC]**: Lê ESPESSURA e GIRO da seção correta
  - 🔧 **Parser inteligente**: Extrai números de campos como "18mm", "18 mm", etc.
  - ✅ **286 materiais testados**: Funcionamento validado com dados reais
  - ✅ **7 espessuras detectadas**: 3mm, 5mm, 6mm, 9mm, 15mm, 18mm, 25mm
- v2.0 - **INTERFACE REVOLUCIONÁRIA:**
  - 🖱️ **Edição por duplo clique**: Interface mais intuitiva e rápida
  - ✏️ **Edição completa de materiais**: Nome, entrada, saída e definição de estoque
  - 🗑️ **Controles obsoletos removidos**: Interface mais limpa e focada
  - 💡 **Dicas visuais**: Orientações na tela para facilitar uso
  - ⌨️ **Atalhos de teclado**: Enter para salvar, interface mais ágil
  - ✅ **Validações aprimoradas**: Prevenção de erros e dados inválidos
- v2.1 - **SINCRONIZAÇÃO AUTOMÁTICA:**
  - 🔄 **Botão de sincronização**: Corrige quantidades desbalanceadas automaticamente
  - 🎯 **Correção inteligente**: Aplica menor quantidade das 7 linhas para todas
  - 📊 **Relatório detalhado**: Mostra exatamente o que foi sincronizado
  - 🔒 **Confirmação de segurança**: Aviso antes de executar sincronização
  - 🏁 **Solução para Corte Certo**: Resolve problema de linhas desatualizadas
  - ✅ **Processamento em lote**: Sincroniza todos os arquivos de uma vez