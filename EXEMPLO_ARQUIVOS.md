# Exemplo de Arquivos para Teste do Sistema

## Estrutura de Teste
Para testar o sistema, crie a seguinte estrutura:

```
C:\CC_DATA_BASE\
├── MAT\
│   ├── M1.INI
│   └── M12.INI
└── CHP\
    ├── CHP00001.TAB
    └── CHP00012.TAB
```

## Arquivo M1.INI (Exemplo)
```ini
[DEFAULT]
CAMPO01=TITANIO TRAMA 18mm MDF
GIRO=1
ESPESSURA=18

[ESTOQUE]
QTD_MIN_CHP=10
```

## Arquivo CHP00001.TAB (Exemplo)
```
1       1   50 2740.0 1840.0 _ TITANIO_TRAMA_18MM_001
1       2   50 2740.0 1845.0 _ TITANIO_TRAMA_18MM_002
1       3   50 2740.0 1847.0 _ TITANIO_TRAMA_18MM_003
1       4   50 2745.0 1840.0 _ TITANIO_TRAMA_18MM_004
1       5   50 2747.0 1840.0 _ TITANIO_TRAMA_18MM_005
1       6   50 2747.0 1847.0 _ TITANIO_TRAMA_18MM_006
1       7   50 2745.0 1845.0 _ TITANIO_TRAMA_18MM_007
```

## Arquivo M12.INI (Exemplo)
```ini
[DEFAULT]
CAMPO01=AREIA TRAMA 15mm MDF
GIRO=0
ESPESSURA=15

[ESTOQUE]
QTD_MIN_CHP=5
```

## Arquivo CHP00012.TAB (Exemplo)
```
1       1   25 2750.0 1850.0 _ AREIA_TRAMA_15MM_001
1       2   25 2750.0 1855.0 _ AREIA_TRAMA_15MM_002
1       3   25 2750.0 1857.0 _ AREIA_TRAMA_15MM_003
1       4   25 2755.0 1850.0 _ AREIA_TRAMA_15MM_004
1       5   25 2757.0 1850.0 _ AREIA_TRAMA_15MM_005
1       6   25 2757.0 1857.0 _ AREIA_TRAMA_15MM_006
1       7   25 2755.0 1855.0 _ AREIA_TRAMA_15MM_007
```

## Script para Criar Estrutura de Teste
Salve como `criar_teste.py` e execute:

```python
import os

# Criar diretórios
base_path = r"C:\CC_DATA_BASE"
os.makedirs(os.path.join(base_path, "MAT"), exist_ok=True)
os.makedirs(os.path.join(base_path, "CHP"), exist_ok=True)

# Criar M1.INI
with open(os.path.join(base_path, "MAT", "M1.INI"), 'w', encoding='utf-8') as f:
    f.write("""[DEFAULT]
CAMPO01=TITANIO TRAMA 18mm MDF
GIRO=1
ESPESSURA=18

[ESTOQUE]
QTD_MIN_CHP=10
""")

# Criar CHP00001.TAB
with open(os.path.join(base_path, "CHP", "CHP00001.TAB"), 'w', encoding='utf-8') as f:
    f.write("""1       1   50 2740.0 1840.0 _ TITANIO_TRAMA_18MM_001
1       2   50 2740.0 1845.0 _ TITANIO_TRAMA_18MM_002
1       3   50 2740.0 1847.0 _ TITANIO_TRAMA_18MM_003
1       4   50 2745.0 1840.0 _ TITANIO_TRAMA_18MM_004
1       5   50 2747.0 1840.0 _ TITANIO_TRAMA_18MM_005
1       6   50 2747.0 1847.0 _ TITANIO_TRAMA_18MM_006
1       7   50 2745.0 1845.0 _ TITANIO_TRAMA_18MM_007
""")

# Criar M12.INI
with open(os.path.join(base_path, "MAT", "M12.INI"), 'w', encoding='utf-8') as f:
    f.write("""[DEFAULT]
CAMPO01=AREIA TRAMA 15mm MDF
GIRO=0
ESPESSURA=15

[ESTOQUE]
QTD_MIN_CHP=5
""")

# Criar CHP00012.TAB
with open(os.path.join(base_path, "CHP", "CHP00012.TAB"), 'w', encoding='utf-8') as f:
    f.write("""1       1   25 2750.0 1850.0 _ AREIA_TRAMA_15MM_001
1       2   25 2750.0 1855.0 _ AREIA_TRAMA_15MM_002
1       3   25 2750.0 1857.0 _ AREIA_TRAMA_15MM_003
1       4   25 2755.0 1850.0 _ AREIA_TRAMA_15MM_004
1       5   25 2757.0 1850.0 _ AREIA_TRAMA_15MM_005
1       6   25 2757.0 1857.0 _ AREIA_TRAMA_15MM_006
1       7   25 2755.0 1855.0 _ AREIA_TRAMA_15MM_007
""")

print("Estrutura de teste criada com sucesso!")
print(f"Verifique em: {base_path}")
```