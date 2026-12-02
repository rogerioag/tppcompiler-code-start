{* Atribuição encadeada e declaração com inicialização encadeada *}

inteiro principal()
    inteiro: x, y, z
    x := y := z := 42
    inteiro: w := z := 7
    escreva(x)
    escreva(y)
    escreva(z)
    escreva(w)
    retorna(0)
fim
