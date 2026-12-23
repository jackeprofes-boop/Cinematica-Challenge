"""Verificação adicional do modelo físico: execute python validacao_modelo.py."""
from fractions import Fraction as F
from itertools import product
from cinematica_challenge import Movimento

X = [F(-10), F(0), F(10)]
V = [F(-7, 3), F(-1), F(0), F(1), F(7, 3)]
A = [F(-5, 3), F(-1), F(0), F(1), F(5, 3)]
T = [F(0), F(1, 10), F(1, 2), F(1), F(2), F(4), F(6)]
TOL = 1e-10


def verificar():
    erros = [0.0, 0.0, 0.0]
    n = inversoes = 0
    for x, v, a, t in product(X, V, A, T):
        m = Movimento(float(x), float(v), float(a), float(t))
        vf = v + a*t
        # Referência racional: área algébrica do trapézio v × t.
        dx = (v + vf)*t/2
        # Dividir a integral do módulo da velocidade no ponto de inversão.
        if a and 0 < -v/a < t:
            ti = -v/a
            dist = abs(v*ti/2) + abs(vf*(t-ti)/2)
            inversoes += 1
        else:
            dist = abs(dx)
        valores = [m.x(float(t)), m.v(float(t)), m.distancia(float(t))]
        for i, (obtido, esperado) in enumerate(zip(valores, [x+dx, vf, dist])):
            erro = abs(obtido - float(esperado))
            erros[i] = max(erros[i], erro)
            assert erro <= TOL, (x, v, a, t, obtido, esperado)
        n += 1
    print(f"Combinações aprovadas: {n}; inversões: {inversoes}")
    print("Erros absolutos máximos (x, v, d):", erros)


if __name__ == "__main__":
    verificar()
