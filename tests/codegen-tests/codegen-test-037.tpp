{* Retorno múltiplo com tipos distintos (inteiro, flutuante) *}

(inteiro, flutuante) soma_e_media(inteiro: x, inteiro: y)
    inteiro: s
    flutuante: m
    s := x + y
    m := s / 2.0
    retorna(s, m)
fim

inteiro principal()
    inteiro: s
    flutuante: m
    (s, m) := soma_e_media(10, 20)
    escreva(s)
    se m = 15.0 então
        escreva(1)
    senão
        escreva(0)
    fim
    retorna(0)
fim
