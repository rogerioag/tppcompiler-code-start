{* Atribuição com tuplas e dependência cruzada *}

inteiro principal()
    inteiro: a, b, i
    (a, b) := (0, 1)
    i := 0
    repita
        (a, b) := (b, a + b)
        i := i + 1
    até i = 6
    escreva(a)
    escreva(b)
    retorna(0)
fim
