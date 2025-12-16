========================================
  COMO GERAR O EXECUTÁVEL (.EXE)
========================================

MÉTODO SIMPLES:
--------------
1. Execute o arquivo: gerar_exe.bat
2. Aguarde o processo finalizar
3. O executável estará em: dist\ControleChapas.exe


MÉTODO MANUAL:
--------------
1. Instalar dependências:
   pip install pyinstaller pillow pywin32

2. Criar o ícone:
   python criar_icone.py

3. Gerar o executável:
   pyinstaller --clean estoque_chapas.spec

4. O executável estará em: dist\ControleChapas.exe


DETALHES TÉCNICOS:
-----------------
- Nome do executável: ControleChapas.exe
- Sem console (modo janela)
- Ícone personalizado incluído
- Todos os módulos empacotados (arquivo único)
- Compressão UPX ativada para reduzir tamanho


ARQUIVOS GERADOS:
----------------
- build/        -> Arquivos temporários (pode deletar)
- dist/         -> Pasta com o executável final
- icone.ico     -> Ícone do aplicativo
- icone.png     -> Versão PNG do ícone


OBSERVAÇÕES:
-----------
- O executável final não precisa do Python instalado
- Pode ser copiado para qualquer computador Windows
- Tamanho aproximado: 20-40 MB
- Primeira execução pode ser mais lenta (antivírus)


PROBLEMAS COMUNS:
----------------
1. "PyInstaller não encontrado"
   → Execute: pip install pyinstaller

2. "Erro ao criar ícone"
   → Execute: pip install pillow

3. "win32print não encontrado"
   → Execute: pip install pywin32

4. Antivírus bloqueia o .exe
   → Adicione exceção no antivírus


========================================
