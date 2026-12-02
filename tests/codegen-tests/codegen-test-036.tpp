{* Retorno múltiplo de função e desempacotamento *}

(inteiro, inteiro) divmod_fn(inteiro: a, inteiro: b)
    inteiro: q, r
    q := a / b
    r := a - q * b
    retorna(q, r)
fim

inteiro principal()
    inteiro: q, r
    q, r := divmod_fn(17, 5)
    escreva(q)
    escreva(r)
    retorna(0)
fim
