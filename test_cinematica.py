"""Testes automatizados do modelo físico e dos registros. Execute: python -m unittest -v"""
import csv
import tempfile
import unittest
from pathlib import Path
from cinematica_challenge import (Movimento, FASES, QUESTOES, TOTAL, novo_progresso,
    registrar, pontuacao, desbloqueada, salvar, carregar, exportar_csv, fmt)


class TestFisica(unittest.TestCase):
    def test_mru(self):
        m = Movimento(3, 2, 0, 5)
        self.assertEqual(m.x(5), 13)
        self.assertEqual(m.v(5), 2)
        self.assertEqual(m.distancia(5), 10)

    def test_mru_negativo(self):
        m = Movimento(24, -4, 0, 6)
        self.assertEqual(m.x(6), 0)
        self.assertEqual(m.distancia(6), 24)

    def test_mruv(self):
        m = Movimento(2, 4, 2, 3)
        self.assertEqual(m.x(3), 23)
        self.assertEqual(m.v(3), 10)

    def test_frenagem(self):
        m = Movimento(0, 20, -5, 4)
        self.assertEqual(m.x(4), 40)
        self.assertEqual(m.v(4), 0)

    def test_inversao(self):
        m = Movimento(0, 4, -2, 4)
        self.assertEqual(m.x(4), 0)
        self.assertEqual(m.distancia(4), 8)
        self.assertEqual(m.distancia(2), 4)
        self.assertEqual(m.distancia(0), 0)

    def test_inversao_velocidade_inicial_negativa(self):
        m = Movimento(10, -4, 2, 4)
        self.assertEqual(m.x(4), 10)
        self.assertEqual(m.distancia(4), 8)

    def test_queda_livre(self):
        self.assertEqual(Movimento(0, 0, 10, 2).x(2), 20)

    def test_formatacao(self):
        self.assertEqual(fmt(0), '0')
        self.assertEqual(fmt(10), '10')
        self.assertEqual(fmt(-2.25), '-2,25')


class TestJogo(unittest.TestCase):
    def test_banco(self):
        self.assertEqual(TOTAL, 20)
        self.assertEqual(len(FASES), 5)
        self.assertEqual(len(QUESTOES), len({q.id for f in FASES for q in f.questoes}))
        for f in FASES:
            self.assertEqual(len(f.questoes), 4)
            for q in f.questoes:
                self.assertEqual(len(set(q.opcoes)), 4)
                self.assertTrue(q.dica and q.explicacao)
                if q.grafico: self.assertIsNotNone(q.modelo)

    def test_pontuacao(self):
        d = novo_progresso(); q1,q2,q3 = FASES[0].questoes[:3]
        registrar(d, q1, q1.opcoes[0], False, 1.2)
        registrar(d, q2, q2.opcoes[0], True, 2.0)
        registrar(d, q3, q3.opcoes[1], False, 3.0)
        registrar(d, q3, q3.opcoes[0], False, 4.0)
        self.assertEqual(pontuacao(d), 170)
        self.assertEqual(len(d['respostas']), 3)
        self.assertEqual(len(d['historico']), 4)
        self.assertFalse(d['historico'][-1]['primeira_tentativa'])

    def test_desbloqueio(self):
        d = novo_progresso()
        self.assertTrue(desbloqueada(d, 0))
        self.assertFalse(desbloqueada(d, 1))
        d['concluidas'].append(0)
        self.assertTrue(desbloqueada(d, 1))
        self.assertFalse(desbloqueada(d, 2))

    def test_persistencia_e_csv(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / 'p.json'; out = Path(td) / 'tentativas.csv'
            d = novo_progresso(); q = FASES[0].questoes[0]
            registrar(d,q,q.opcoes[0],False,2.0)
            salvar(d,path)
            self.assertEqual(carregar(path), d)
            exportar_csv(d,out)
            with out.open(encoding='utf-8-sig',newline='') as f:
                rows = list(csv.DictReader(f, delimiter=';'))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]['questao'],q.id)
            self.assertEqual(rows[0]['correta'],'True')
            path.write_text('arquivo inválido',encoding='utf-8')
            self.assertEqual(carregar(path),novo_progresso())


if __name__ == '__main__':
    unittest.main()
