# src/tppcodegen/llvm/emitters/declarations.py
"""
Emissão LLVM-IR para declarações de variáveis (globais e locais) e arranjos:

  - Variáveis globais escalares e arranjos (ir.GlobalVariable, com inicializador).
  - Variáveis locais escalares e arranjos (alloca no bloco de entrada).
  - Inicialização na declaração (ex.: inteiro: v[5] := {1, 2, 3, 4, 5}).
"""


def emitir_declaracao_variaveis(no, contexto, codegen, global_scope: bool = False):
    """
    Traduz um nó 'declaracao_variaveis' para alocação global ou local em LLVM-IR.

    no:           nó da ASA representando a declaração.
    contexto:     ContextoLLVM com módulo, builder e tabelas de endereços.
    codegen:      instância de LLVMCodeGen (use codegen.emitir(...) para erros/avisos).
    global_scope: True para variáveis globais; False para variáveis locais.

    Dica para variáveis escalares:
      - global_scope=True  -> contexto.alocar_global(nome, tipo)
      - global_scope=False -> contexto.alocar_local(nome, tipo)
    Para arranjos e inicializadores, estenda com ir.ArrayType e store/inicializador.
    """
    # TODO (alunos): implementar a emissão de declarações globais e locais.
    pass
