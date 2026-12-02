# src/tppcodegen/llvm/context.py
"""
Contexto de geração de código LLVM-IR (llvmlite).

Fornece primitivas básicas de emissão LLVM-IR desacopladas da estrutura da ASA
podada, para que funcionem independentemente da forma como a árvore foi
simplificada na Fase 3 (src/tppsema/sema/pruning.py):

  - setup(module_name, symbol_table) e salvar(output_path) / validar();
  - tipo_llvm(tipo_tpp) e valor_padrao(tipo_tpp) para tipos escalares;
  - iniciar_funcao(nome, tipo_retorno, parametros) e finalizar_funcao();
  - alocar_global(nome, tipo_tpp), alocar_local(nome, tipo_tpp) e buscar_variavel(nome).

TODO (alunos): estender este contexto conforme necessário para arranjos
(ir.ArrayType / ponteiros de parâmetro), retorno múltiplo (ir.LiteralStructType)
e funções externas de entrada/saída (leia/escreva).
"""

from llvmlite import binding, ir

TIPOS_LLVM = {
    "inteiro": ir.IntType(32),
    "flutuante": ir.FloatType(),
    "vazio": ir.VoidType(),
}


class ContextoLLVM:
    """
    Mantém o estado do módulo LLVM-IR durante a geração de código.
    """

    def __init__(self):
        self.module = None
        self.builder = None
        self.funcao_atual = None
        self.globais = {}
        self.locais = {}
        self.funcoes = {}
        self.symbol_table = None

    def setup(self, module_name: str, symbol_table=None):
        """
        Inicializa o módulo LLVM e configura o triple e o data_layout do alvo nativo.
        """
        binding.initialize_native_target()
        binding.initialize_native_asmprinter()

        self.module = ir.Module(name=module_name)
        triple = binding.get_default_triple()
        self.module.triple = triple
        try:
            target = binding.Target.from_triple(triple)
            target_machine = target.create_target_machine()
            self.module.data_layout = str(target_machine.target_data)
        except Exception:
            pass

        self.builder = None
        self.funcao_atual = None
        self.symbol_table = symbol_table
        self.globais = {}
        self.locais = {}
        self.funcoes = {}

    def tipo_llvm(self, tipo_tpp: str) -> ir.Type:
        """
        Converte um tipo escalar TPP ('inteiro', 'flutuante', 'vazio') em ir.Type.
        """
        chave = tipo_tpp.lower()
        if chave not in TIPOS_LLVM:
            raise ValueError(f"Tipo TPP desconhecido para LLVM-IR: '{tipo_tpp}'")
        return TIPOS_LLVM[chave]

    def valor_padrao(self, tipo_tpp: str) -> ir.Constant:
        """
        Retorna a constante zero padrão para um tipo escalar TPP.
        """
        tipo_ir = self.tipo_llvm(tipo_tpp)
        if isinstance(tipo_ir, ir.IntType):
            return ir.Constant(tipo_ir, 0)
        if isinstance(tipo_ir, ir.FloatType):
            return ir.Constant(tipo_ir, 0.0)
        raise ValueError(f"Tipo '{tipo_tpp}' não possui valor constante padrão.")

    def _alocar_na_entrada(self, tipo_ir: ir.Type, nome: str):
        """
        Insere a instrução alloca no início do bloco 'entry' da função atual,
        evitando alocações repetidas na pilha quando há declarações dentro de laços.
        """
        if self.funcao_atual is None or self.builder is None:
            raise RuntimeError("Não há função ativa para alocação local.")

        bloco_atual = self.builder.block
        entry_block = self.funcao_atual.entry_basic_block
        entry_builder = ir.IRBuilder(entry_block)
        if entry_block.instructions:
            entry_builder.position_before(entry_block.instructions[0])
        else:
            entry_builder.position_at_start(entry_block)
        ptr = entry_builder.alloca(tipo_ir, name=nome)
        if bloco_atual is entry_block:
            self.builder.position_at_end(bloco_atual)
        return ptr

    def alocar_global(self, nome: str, tipo_tpp: str, inicializador=None):
        """
        Declara uma variável global escalar no módulo LLVM e a registra em self.globais.
        """
        tipo_ir = self.tipo_llvm(tipo_tpp)
        var = ir.GlobalVariable(self.module, tipo_ir, name=nome)
        var.initializer = inicializador if inicializador is not None else self.valor_padrao(tipo_tpp)
        self.globais[nome] = var
        return var

    def alocar_local(self, nome: str, tipo_tpp: str):
        """
        Aloca uma variável local escalar na função atual e a registra em self.locais.
        """
        tipo_ir = self.tipo_llvm(tipo_tpp)
        ptr = self._alocar_na_entrada(tipo_ir, nome)
        self.locais[nome] = ptr
        return ptr

    def buscar_variavel(self, nome: str):
        """
        Procura o endereço (ponteiro LLVM) de uma variável: primeiro no escopo local,
        depois no escopo global. Retorna None se não encontrada.
        """
        if nome in self.locais:
            return self.locais[nome]
        return self.globais.get(nome)

    def iniciar_funcao(self, nome: str, tipo_retorno: str = "vazio", parametros=None):
        """
        Cria uma função LLVM-IR no módulo atual, abre o bloco básico 'entry',
        posiciona self.builder e aloca os parâmetros formais na pilha (alloca + store).

        nome:         nome da função em TPP ('principal' é mapeado para 'main').
        tipo_retorno: 'inteiro', 'flutuante' ou 'vazio'.
        parametros:   lista de tuplas (nome_param, tipo_param), ex.: [('a', 'inteiro')].
        """
        parametros = parametros or []
        nome_llvm = "main" if nome == "principal" else nome

        ret_ir = self.tipo_llvm(tipo_retorno)
        param_types_ir = [self.tipo_llvm(tipo) for _, tipo in parametros]

        func_type = ir.FunctionType(ret_ir, param_types_ir)
        func = ir.Function(self.module, func_type, name=nome_llvm)

        self.funcoes[nome] = func
        self.funcao_atual = func
        self.locais = {}

        entry_block = func.append_basic_block(name="entry")
        self.builder = ir.IRBuilder(entry_block)

        for arg, (param_nome, param_tipo) in zip(func.args, parametros):
            arg.name = param_nome
            ptr = self.builder.alloca(self.tipo_llvm(param_tipo), name=f"{param_nome}.addr")
            self.builder.store(arg, ptr)
            self.locais[param_nome] = ptr

        return func

    def finalizar_funcao(self):
        """
        Garante que o bloco básico atual termine com uma instrução 'ret'
        (ex.: 'ret void' ou 'ret i32 0' em 'principal' vazia) e limpa o escopo local.
        """
        if self.builder is not None and not self.builder.block.is_terminated:
            ret_type = self.funcao_atual.function_type.return_type
            if isinstance(ret_type, ir.VoidType):
                self.builder.ret_void()
            elif isinstance(ret_type, ir.IntType):
                self.builder.ret(ir.Constant(ret_type, 0))
            elif isinstance(ret_type, ir.FloatType):
                self.builder.ret(ir.Constant(ret_type, 0.0))

        self.builder = None
        self.funcao_atual = None
        self.locais = {}

    def validar(self):
        """
        Verifica se o módulo LLVM-IR gerado é sintática e estruturalmente válido.
        """
        if self.module is None:
            raise RuntimeError("Módulo LLVM ainda não inicializado.")
        mod_ref = binding.parse_assembly(str(self.module))
        mod_ref.verify()
        return mod_ref

    def salvar(self, output_path: str, validar: bool = True):
        """
        Valida (opcionalmente) e grava o código LLVM-IR em output_path ('<arquivo>.tpp.ll').
        """
        if self.module is None:
            return
        if validar:
            self.validar()
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(str(self.module))
