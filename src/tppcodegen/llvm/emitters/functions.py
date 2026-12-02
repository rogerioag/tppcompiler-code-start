# src/tppcodegen/llvm/emitters/functions.py
"""
Emissão LLVM-IR para funções:

  - Definição de função (ir.FunctionType, ir.Function) e mapeamento de 'principal' -> 'main'.
  - Alocação de parâmetros formais (incluindo passagem de arranjos por ponteiro).
  - Chamada de função (builder.call) com coerção implícita de argumentos quando necessária.
  - Comando 'retorna' (builder.ret / builder.ret_void) e suporte a retorno múltiplo.
"""


def emitir_declaracao_funcao(no, contexto, codegen):
    """
    Traduz um nó 'declaracao_funcao' da ASA podada para uma função LLVM-IR.

    Fluxo sugerido usando as primitivas de ContextoLLVM (context.py):
      1. Extrair da sua ASA podada (ou de contexto.symbol_table):
           - nome: str (ex.: 'principal', 'soma')
           - tipo_retorno: str (ex.: 'inteiro', 'flutuante' ou 'vazio')
           - parametros: list[tuple[str, str]] (ex.: [('a', 'inteiro'), ('b', 'inteiro')])
           - no_corpo: nó com as declarações/comandos do corpo da função
      2. Chamar contexto.iniciar_funcao(nome, tipo_retorno, parametros).
      3. Percorrer os nós do corpo emitindo declarações locais e comandos
         (declarations.emitir_declaracao_variaveis / commands.emitir_comando).
      4. Chamar contexto.finalizar_funcao().
    """
    # TODO (alunos): implementar a extração a partir da sua ASA podada e percorrer o corpo.
    # Exemplo ilustrativo:
    #
    #   from src.tppcodegen.llvm.emitters import commands
    #
    #   nome = ...
    #   tipo_retorno = ...
    #   parametros = ...
    #   no_corpo = ...
    #
    #   contexto.iniciar_funcao(nome, tipo_retorno, parametros)
    #   for filho in no_corpo.children:
    #       commands.emitir_comando(filho, contexto, codegen)
    #   contexto.finalizar_funcao()
    pass


def emitir_chamada_funcao(no, contexto, codegen):
    """
    Traduz um nó 'chamada_funcao' para uma instrução call em LLVM-IR.

    Dica: obtenha a função já declarada via contexto.funcoes[nome], avalie os
    argumentos com expressions.emitir_expressao(...) e aplique coerções implícitas
    (sitofp / fptosi) antes de chamar contexto.builder.call(func, args).
    """
    # TODO (alunos): implementar a avaliação de argumentos e chamada da função.
    return None


def emitir_retorna(no, contexto, codegen):
    """
    Traduz um nó 'retorna' para uma instrução ret em LLVM-IR.

    Dica: avalie a expressão de retorno com expressions.emitir_expressao(...),
    converta para o tipo de retorno de contexto.funcao_atual se necessário e
    emita contexto.builder.ret(valor) (ou ret_void()).
    """
    # TODO (alunos): implementar o retorno da função (incluindo coerção e retorno múltiplo).
    pass
