import subprocess
from llvmlite import ir
from src.tppcodegen.llvm.context import ContextoLLVM


def test_principal_vazia_valida_e_executa(tmp_path):
    ctx = ContextoLLVM()
    ctx.setup("teste_001.tpp")
    ctx.iniciar_funcao("principal", "inteiro", [])
    ctx.finalizar_funcao()

    ll_file = tmp_path / "teste_001.ll"
    exe_file = tmp_path / "teste_001.exe"
    ctx.salvar(str(ll_file), validar=True)

    ir_text = ll_file.read_text(encoding="utf-8")
    assert 'define i32 @"main"()' in ir_text
    assert "ret i32 0" in ir_text

    subprocess.run(["clang", str(ll_file), "-o", str(exe_file)], check=True)
    res = subprocess.run([str(exe_file)])
    assert res.returncode == 0


def test_funcao_com_parametros_e_escopo(tmp_path):
    ctx = ContextoLLVM()
    ctx.setup("soma.tpp")
    ctx.alocar_global("g", "inteiro")

    # inteiro soma(inteiro: a, inteiro: b) -> retorna(a + b)
    ctx.iniciar_funcao("soma", "inteiro", [("a", "inteiro"), ("b", "inteiro")])
    r_ptr = ctx.alocar_local("r", "inteiro")
    va = ctx.builder.load(ctx.buscar_variavel("a"))
    vb = ctx.builder.load(ctx.buscar_variavel("b"))
    ctx.builder.store(ctx.builder.add(va, vb), r_ptr)
    ctx.builder.ret(ctx.builder.load(r_ptr))
    ctx.finalizar_funcao()

    # principal chama soma(2, 3) e devolve o resultado como código de saída (5)
    ctx.iniciar_funcao("principal", "inteiro", [])
    res_call = ctx.builder.call(
        ctx.funcoes["soma"],
        [ir.Constant(ir.IntType(32), 2), ir.Constant(ir.IntType(32), 3)],
    )
    ctx.builder.ret(res_call)
    ctx.finalizar_funcao()

    ll_file = tmp_path / "soma.ll"
    ctx.salvar(str(ll_file), validar=True)

    # lli interpreta o .ll diretamente (sem nem precisar gerar executável)
    run = subprocess.run(["lli", str(ll_file)])
    assert run.returncode == 5