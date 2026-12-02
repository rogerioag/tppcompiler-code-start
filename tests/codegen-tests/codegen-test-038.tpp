{* Inicialização de arranjos: parcial e matriz bidimensional *}

inteiro principal()
    inteiro: v[5] := {1, 2}
    inteiro: m[2][2] := {{10, 20}, {30, 40}}
    inteiro: soma
    soma := v[0] + v[1] + v[2] + v[3] + v[4]
    escreva(soma)
    escreva(m[0][1] + m[1][0])
    retorna(0)
fim
