"""Cinemática Challenge | jogo educacional de Física.
Python 3.10+ | Tkinter | sem bibliotecas externas | execução local.
Autoria acadêmica: Jackeline Ribeiro Figueredo (IFSC).
"""
from __future__ import annotations

import csv
import json
import math
import random
import time
import tkinter as tk
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from tkinter import ttk, messagebox, filedialog

# ---------- Modelo físico e banco de desafios ----------
@dataclass(frozen=True)
class Movimento:
    x0: float = 0.0
    v0: float = 0.0
    a: float = 0.0
    duracao: float = 5.0

    def x(self, t: float) -> float:
        return self.x0 + self.v0 * t + 0.5 * self.a * t * t

    def v(self, t: float) -> float:
        return self.v0 + self.a * t

    def distancia(self, t: float) -> float:
        # A distância é o comprimento da trajetória, inclusive se houver inversão.
        if self.a != 0:
            inversao = -self.v0 / self.a
            if 0 < inversao < t:
                return abs(self.x(inversao) - self.x0) + abs(self.x(t) - self.x(inversao))
        return abs(self.x(t) - self.x0)


def fmt(n: float, casas: int = 2) -> str:
    if abs(n) < 0.5 * 10 ** (-casas):
        n = 0.0
    return f'{n:.{casas}f}'.rstrip('0').rstrip('.').replace('.', ',') if casas else f'{n:.0f}'


@dataclass(frozen=True)
class Questao:
    id: str
    titulo: str
    enunciado: str
    opcoes: tuple[str, str, str, str]  # primeira alternativa correta; ordem embaralhada na interface
    dica: str
    explicacao: str
    modelo: Movimento | None = None
    grafico: str | None = None  # exibe gráfico antes da resposta quando necessário


@dataclass(frozen=True)
class Fase:
    nome: str
    descricao: str
    formula: str
    questoes: tuple[Questao, ...]


FASES = (
    Fase('Referencial e movimento', 'Posição, deslocamento, distância e velocidade média.', 'Δx = x − x₀   |   vₘ = Δx / Δt', (
        Questao('F1Q1', 'O ponto de partida', 'Em uma avenida retilínea, uma ciclista parte da posição 20 m e chega à posição 80 m. Qual é o deslocamento algébrico?', ('60 m', '100 m', '80 m', '−60 m'), 'Subtraia a posição inicial da posição final.', 'Δx = 80 − 20 = 60 m. A posição final não é o deslocamento.', Movimento(20, 12, 0, 5)),
        Questao('F1Q2', 'Ida e volta', 'Um robô sai da posição 0 m, alcança 12 m e retorna à posição 0 m. Qual é a distância percorrida e o deslocamento, respectivamente?', ('24 m e 0 m', '0 m e 24 m', '12 m e 0 m', '24 m e 24 m'), 'A distância soma os trechos percorridos; o deslocamento compara as posições inicial e final.', 'Distância = 12 + 12 = 24 m. Δx = 0 − 0 = 0 m. A trajetória pode ter comprimento diferente do módulo do deslocamento.', Movimento(0, 12, -6, 4)),
        Questao('F1Q3', 'Corrida no parque', 'Uma corredora apresenta deslocamento de 150 m em 30 s. Qual é sua velocidade média ao longo do eixo orientado?', ('5 m/s', '45 m/s', '0,2 m/s', '4 500 m/s'), 'Divida o deslocamento pelo intervalo de tempo.', 'vₘ = 150 / 30 = 5 m/s. O resultado tem unidade de comprimento por tempo.', Movimento(0, 5, 0, 30)),
        Questao('F1Q4', 'Sentido do movimento', 'Um veículo desloca-se da posição 100 m até a posição 40 m em 10 s. Qual é sua velocidade média?', ('−6 m/s', '6 m/s', '−14 m/s', '4 m/s'), 'Mantenha o sinal do deslocamento.', 'vₘ = (40 − 100)/10 = −6 m/s. O sinal negativo indica movimento no sentido oposto à orientação positiva do eixo.', Movimento(100, -6, 0, 10)),
    )),
    Fase('Movimento uniforme', 'Velocidade constante, função horária e encontros.', 'x(t) = x₀ + vt', (
        Questao('F2Q1', 'Esteira automatizada', 'Uma peça está na posição 3 m de uma esteira e avança com velocidade constante de 2 m/s. Qual será sua posição após 5 s?', ('13 m', '10 m', '15 m', '7 m'), 'Some a posição inicial ao produto da velocidade pelo tempo.', 'x = 3 + 2 × 5 = 13 m. O deslocamento foi 10 m, mas a posição final é 13 m.', Movimento(3, 2, 0, 5)),
        Questao('F2Q2', 'Retorno à origem', 'Um carrinho está em x₀ = 24 m e move-se com velocidade constante de −4 m/s. Em quanto tempo chega à origem?', ('6 s', '4 s', '96 s', '−6 s'), 'Faça x = 0 na função horária.', '0 = 24 − 4t; portanto, t = 6 s. O tempo decorrido é positivo.', Movimento(24, -4, 0, 6)),
        Questao('F2Q3', 'Unidades na rodovia', 'Um automóvel mantém velocidade de 72 km/h. Qual é o valor equivalente em metros por segundo?', ('20 m/s', '72 m/s', '25,92 m/s', '259,2 m/s'), 'Para converter km/h em m/s, divida por 3,6.', '72 km/h = 72 000 m / 3 600 s = 20 m/s.', Movimento(0, 20, 0, 5)),
        Questao('F2Q4', 'Encontro de veículos', 'Dois veículos movem-se em uma via retilínea. A parte de x = 0 m com v = 6 m/s; B parte de x = 40 m com v = −4 m/s. Quando se encontram?', ('4 s', '10 s', '20 s', '40 s'), 'Iguale as duas funções horárias: 6t = 40 − 4t.', '6t = 40 − 4t; 10t = 40; t = 4 s. Ambos estarão na posição 24 m.'),
    )),
    Fase('Movimento variado', 'Aceleração constante, frenagem e inversão de sentido.', 'v = v₀ + at   |   x = x₀ + v₀t + at²/2', (
        Questao('F3Q1', 'Partida do motor', 'Um veículo parte do repouso com aceleração constante de 3 m/s². Qual é sua velocidade após 4 s?', ('12 m/s', '7 m/s', '6 m/s', '48 m/s'), 'Use v = v₀ + at, com v₀ = 0.', 'v = 0 + 3 × 4 = 12 m/s. A velocidade aumenta 3 m/s a cada segundo.', Movimento(0, 0, 3, 4)),
        Questao('F3Q2', 'Espaço na pista', 'Uma máquina parte de x₀ = 2 m, com v₀ = 4 m/s e aceleração constante de 2 m/s². Qual é a posição em t = 3 s?', ('23 m', '14 m', '21 m', '32 m'), 'Não se esqueça de elevar o tempo ao quadrado e dividir o termo da aceleração por dois.', 'x = 2 + 4 × 3 + (2 × 3²)/2 = 2 + 12 + 9 = 23 m.', Movimento(2, 4, 2, 3)),
        Questao('F3Q3', 'Frenagem segura', 'Um veículo está a 20 m/s e passa a ter aceleração constante de −5 m/s² até parar. Qual é a distância percorrida durante a frenagem?', ('40 m', '80 m', '4 m', '100 m'), 'Use v² = v₀² + 2aΔx, com v = 0, ou determine primeiro o tempo de parada.', '0 = 20² + 2(−5)Δx; Δx = 40 m. O veículo para após 4 s e não inverte o sentido nesse intervalo.', Movimento(0, 20, -5, 4)),
        Questao('F3Q4', 'Aceleração e sentido', 'Um móvel tem velocidade inicial de −6 m/s e aceleração constante de +2 m/s². O que acontece entre t = 0 e t = 3 s?', ('O módulo da velocidade diminui até zero.', 'O módulo da velocidade aumenta.', 'A velocidade permanece constante.', 'A aceleração é negativa.'), 'Compare os sinais da velocidade e da aceleração.', 'v(t) = −6 + 2t. A velocidade passa de −6 a 0 m/s; o módulo diminui, embora a aceleração seja positiva.', Movimento(0, -6, 2, 3)),
    )),
    Fase('Leitura de gráficos', 'Interpretação de inclinações e áreas em gráficos cinemáticos.', 'Inclinação de x × t → v   |   Área sob v × t → Δx', (
        Questao('F4Q1', 'Inclinação positiva', 'Observe o gráfico posição × tempo. Qual é a velocidade constante do móvel?', ('3 m/s', '2 m/s', '5 m/s', '15 m/s'), 'Calcule a razão entre a variação da posição e a variação do tempo entre os extremos.', 'A reta vai de 2 m em 0 s a 17 m em 5 s. v = (17 − 2)/5 = 3 m/s.', Movimento(2, 3, 0, 5), 'x'),
        Questao('F4Q2', 'Área sob a reta', 'Observe o gráfico velocidade × tempo. Qual é o deslocamento entre 0 e 6 s?', ('36 m', '12 m', '6 m', '72 m'), 'A área sob o gráfico é um triângulo de base 6 s e altura 12 m/s.', 'Δx = (6 × 12)/2 = 36 m. A área algébrica sob o gráfico v × t representa deslocamento.', Movimento(0, 0, 2, 6), 'v'),
        Questao('F4Q3', 'Reta horizontal', 'Observe o gráfico posição × tempo. Qual é o estado de movimento do objeto nesse intervalo?', ('Repouso em relação ao referencial.', 'Movimento acelerado.', 'Movimento uniforme com v = 8 m/s.', 'Movimento no sentido negativo.'), 'A velocidade corresponde à inclinação do gráfico posição × tempo.', 'A posição permanece em 8 m. A inclinação é nula e v = 0; o objeto está em repouso nesse referencial.', Movimento(8, 0, 0, 5), 'x'),
        Questao('F4Q4', 'Inclinação de v × t', 'Observe o gráfico velocidade × tempo. Qual é a aceleração do objeto?', ('−2 m/s²', '2 m/s²', '−10 m/s²', '0 m/s²'), 'Use a inclinação da reta: Δv/Δt.', 'A velocidade passa de 10 a 0 m/s em 5 s. a = (0 − 10)/5 = −2 m/s².', Movimento(0, 10, -2, 5), 'v'),
    )),
    Fase('Missão final', 'Integração de conceitos em situações de mobilidade e tecnologia.', 'Selecione o modelo físico adequado a cada situação.', (
        Questao('F5Q1', 'Robô em inspeção', 'Um robô de inspeção parte de x = 0 m com v₀ = 2 m/s e aceleração de 1 m/s². Qual é a distância percorrida em 6 s?', ('30 m', '18 m', '12 m', '48 m'), 'A velocidade é sempre positiva nesse intervalo. Calcule Δx pela função horária.', 'Δx = 2 × 6 + 1 × 6²/2 = 30 m. Como não há inversão de sentido, a distância é igual ao deslocamento.', Movimento(0, 2, 1, 6)),
        Questao('F5Q2', 'Controle de qualidade', 'Uma esteira percorre 15 m nos primeiros 5 s e 15 m nos 5 s seguintes, sempre no sentido positivo do eixo. Qual afirmação é necessariamente verdadeira?', ('A velocidade média é 3 m/s em cada intervalo.', 'A velocidade instantânea é sempre 3 m/s.', 'A aceleração é sempre nula.', 'A velocidade aumenta continuamente.'), 'Distâncias iguais em intervalos iguais não garantem velocidade instantânea constante.', 'Em cada intervalo, vₘ = 15/5 = 3 m/s. Sem informações intermediárias, não podemos garantir MRU nem aceleração nula.'),
        Questao('F5Q3', 'Mudança de direção', 'Um carrinho parte de x = 0 m com v₀ = 4 m/s e a = −2 m/s². Após 4 s, quais são o deslocamento e a distância, respectivamente?', ('0 m e 8 m', '8 m e 0 m', '0 m e 4 m', '8 m e 8 m'), 'Determine a posição no instante em que v = 0 e a posição final.', 'O carrinho para momentaneamente em t = 2 s, na posição 4 m, e retorna a x = 0 em t = 4 s. Δx = 0 m; distância = 4 + 4 = 8 m.', Movimento(0, 4, -2, 4)),
        Questao('F5Q4', 'Queda idealizada', 'Uma peça é abandonada do repouso. Considere queda livre sem resistência do ar, g = 10 m/s² e eixo positivo para baixo. Qual é a distância de queda após 2 s?', ('20 m', '10 m', '40 m', '5 m'), 'Use Δx = gt²/2, pois a velocidade inicial é nula.', 'Δx = 10 × 2²/2 = 20 m. O modelo supõe que a peça ainda não atingiu o solo.', Movimento(0, 0, 10, 2)),
    )),
)
QUESTOES = {q.id: q for f in FASES for q in f.questoes}
TOTAL = len(QUESTOES)

# ---------- Persistência local, sem identificação pessoal ----------
DATA_DIR = Path.home() / 'CinematicaChallenge'
DATA_FILE = DATA_DIR / 'progresso.json'


def novo_progresso() -> dict:
    return {'versao': 1, 'respostas': {}, 'historico': [], 'concluidas': []}


def carregar(path: Path = DATA_FILE) -> dict:
    try:
        d = json.loads(path.read_text(encoding='utf-8'))
        if not isinstance(d, dict) or d.get('versao') != 1:
            return novo_progresso()
        r, h, c = d.get('respostas'), d.get('historico'), d.get('concluidas')
        if not isinstance(r, dict) or not isinstance(h, list) or not isinstance(c, list):
            return novo_progresso()
        d['respostas'] = {k: v for k, v in r.items() if k in QUESTOES and isinstance(v, dict)
                          and isinstance(v.get('correta'), bool) and isinstance(v.get('dica'), bool)}
        d['historico'] = [v for v in h if isinstance(v, dict)]
        d['concluidas'] = [v for v in c if type(v) is int and 0 <= v < len(FASES)]
        return d
    except (OSError, ValueError, TypeError):
        return novo_progresso()


def salvar(d: dict, path: Path = DATA_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
    temp.replace(path)


def desbloqueada(d: dict, fase: int) -> bool:
    return fase == 0 or all(i in d['concluidas'] for i in range(fase))


def pontuacao(d: dict) -> int:
    return sum((70 if r['dica'] else 100) for r in d['respostas'].values() if r['correta'])


def registrar(d: dict, q: Questao, resposta: str, dica: bool, segundos: float) -> bool:
    correta = resposta == q.opcoes[0]
    primeira = q.id not in d['respostas']
    evento = {'data': datetime.now().isoformat(timespec='seconds'), 'questao': q.id,
              'resposta': resposta, 'correta': correta, 'dica': dica,
              'segundos': round(max(0, segundos), 1), 'primeira_tentativa': primeira}
    d['historico'].append(evento)
    if primeira:
        d['respostas'][q.id] = evento.copy()
    return correta


def exportar_csv(d: dict, path: Path) -> None:
    campos = ['data', 'questao', 'resposta', 'correta', 'dica', 'segundos', 'primeira_tentativa']
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=campos, delimiter=';', extrasaction='ignore')
        writer.writeheader()
        for item in d['historico']:
            writer.writerow(item)

# ---------- Identidade visual ----------
BG = '#edf2f6'; WHITE = '#ffffff'; NAVY = '#10243a'; NAVY2 = '#1b354e'
INK = '#162b40'; MUTED = '#52677a'; TEAL = '#007f7b'; TEAL_D = '#006360'
PALE = '#e3f3f1'; LINE = '#d7e1e8'; GREEN = '#156849'; RED = '#9a3540'; AMBER = '#8a5b13'
FONT = 'Segoe UI'


def label(parent, text='', size=11, color=INK, bold=False, bg=None, **kw):
    return tk.Label(parent, text=text, font=(FONT, size, 'bold' if bold else 'normal'),
                    fg=color, bg=bg or parent.cget('bg'), anchor='w', justify='left', **kw)


def button(parent, text, command, primary=True, **kw):
    bg, fg = (TEAL, WHITE) if primary else (WHITE, INK)
    opts = dict(font=(FONT, 11, 'bold'), bg=bg, fg=fg, activebackground=TEAL_D if primary else PALE,
                activeforeground=WHITE if primary else INK, relief='flat', bd=0, padx=16, pady=10,
                cursor='hand2', highlightthickness=1, highlightbackground=TEAL if primary else LINE,
                highlightcolor=TEAL, takefocus=True)
    opts.update(kw)
    return tk.Button(parent, text=text, command=command, **opts)


def card(parent, **kw):
    return tk.Frame(parent, bg=WHITE, highlightthickness=1, highlightbackground=LINE, **kw)


def wrap_label(parent, text, size=11, color=INK, bold=False, bg=None, margin=12, **kw):
    l = label(parent, text, size, color, bold, bg, **kw)
    def resize(event):
        l.configure(wraplength=max(100, event.width - margin))
    l.bind('<Configure>', resize)
    return l


class ScrollArea(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        bar = ttk.Scrollbar(self, orient='vertical', command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=bar.set)
        bar.pack(side='right', fill='y'); self.canvas.pack(side='left', fill='both', expand=True)
        self.inner = tk.Frame(self.canvas, bg=BG)
        self.window = self.canvas.create_window((0, 0), window=self.inner, anchor='nw')
        self.inner.bind('<Configure>', lambda e: self.canvas.configure(scrollregion=self.canvas.bbox('all')))
        self.canvas.bind('<Configure>', lambda e: self.canvas.itemconfigure(self.window, width=e.width))
        self.canvas.bind('<MouseWheel>', self.wheel)
        self.inner.bind('<MouseWheel>', self.wheel)
        # Bind on the toplevel only while this scroll view exists, so child widgets scroll too.
        self.top = self.winfo_toplevel()
        self.bind_ids = [(seq, self.top.bind(seq, self.wheel, add='+')) for seq in ('<MouseWheel>', '<Button-4>', '<Button-5>')]
        self.bind('<Destroy>', self.cleanup, add='+')

    def wheel(self, e):
        if not self.winfo_exists():
            return
        if getattr(e, 'num', None) == 4: delta = -1
        elif getattr(e, 'num', None) == 5: delta = 1
        else: delta = -1 if e.delta > 0 else 1
        self.canvas.yview_scroll(delta * 3, 'units')
        return 'break'

    def cleanup(self, e):
        if e.widget is self:
            for seq, bid in self.bind_ids:
                try: self.top.unbind(seq, bid)
                except tk.TclError: pass


class Grafico(tk.Canvas):
    def __init__(self, parent, height=230):
        super().__init__(parent, bg=WHITE, height=height, highlightthickness=0)
        self.modelo = Movimento(); self.tipo = 'x'; self.t = None
        self.bind('<Configure>', lambda _: self.desenhar())

    def atualizar(self, modelo, tipo='x', t=None):
        self.modelo, self.tipo, self.t = modelo, tipo, t
        self.desenhar()

    def desenhar(self):
        self.delete('all')
        w, h = self.winfo_width(), self.winfo_height()
        if w < 150 or h < 100: return
        m, tipo = self.modelo, self.tipo
        f = m.x if tipo == 'x' else (m.v if tipo == 'v' else lambda _: m.a)
        unidade = {'x': 'Posição (m)', 'v': 'Velocidade (m/s)', 'a': 'Aceleração (m/s²)'}[tipo]
        ts = [m.duracao * i / 120 for i in range(121)]
        ys = [f(t) for t in ts]
        if tipo == 'x' and m.a and 0 < -m.v0/m.a < m.duracao:
            ys.append(f(-m.v0/m.a))
        lo, hi = min(0, min(ys)), max(0, max(ys))
        span = hi - lo
        pad = max(0.5, span * .12)
        lo, hi = lo-pad, hi+pad
        left, right, top, bottom = 68, w-20, 30, h-43
        def X(t): return left + t/m.duracao*(right-left)
        def Y(y): return bottom - (y-lo)/(hi-lo)*(bottom-top)
        self.create_text(left, 10, text=unidade, anchor='w', fill=MUTED, font=(FONT, 10, 'bold'))
        for i in range(5):
            y = lo+(hi-lo)*i/4
            yy = Y(y)
            self.create_line(left, yy, right, yy, fill=LINE)
            self.create_text(left-8, yy, text=fmt(y, 1), anchor='e', fill=MUTED, font=(FONT, 9))
        for i in range(6):
            t = m.duracao*i/5; xx = X(t)
            self.create_line(xx, top, xx, bottom, fill=LINE)
            self.create_text(xx, bottom+12, text=fmt(t, 1), fill=MUTED, font=(FONT, 9))
        self.create_line(left, Y(0), right, Y(0), fill='#8296a6', width=1)
        self.create_line(left, top, left, bottom, fill='#8296a6', width=1)
        self.create_text(right, h-7, text='Tempo (s)', anchor='e', fill=MUTED, font=(FONT, 9))
        coords = [c for t in ts for c in (X(t),Y(f(t)))]
        self.create_line(*coords, fill=TEAL, width=3, smooth=False)
        for t in (0, m.duracao):
            xx, yy = X(t), Y(f(t))
            self.create_oval(xx-4, yy-4, xx+4, yy+4, fill=TEAL, outline=WHITE)
            self.create_text(xx+(8 if t==0 else -8), yy-10, text=fmt(f(t)), anchor='w' if t==0 else 'e', fill=INK, font=(FONT, 9, 'bold'))
        if self.t is not None:
            xx, yy = X(self.t), Y(f(self.t))
            self.create_line(xx, top, xx, bottom, fill=AMBER, dash=(4, 3))
            self.create_oval(xx-5, yy-5, xx+5, yy+5, fill='#d38b2b', outline=WHITE, width=2)


class Pista(tk.Canvas):
    def __init__(self, parent):
        super().__init__(parent, bg='#e5eff4', height=145, highlightthickness=0)
        self.m, self.t = Movimento(), 0
        self.bind('<Configure>', lambda _: self.desenhar())

    def atualizar(self, m, t):
        self.m, self.t = m, t; self.desenhar()

    def desenhar(self):
        self.delete('all'); w, h = self.winfo_width(), self.winfo_height()
        if w < 150: return
        m, t = self.m, self.t
        xs = [m.x(0), m.x(m.duracao), 0]
        if m.a and 0 < -m.v0/m.a < m.duracao: xs.append(m.x(-m.v0/m.a))
        low, high = min(xs), max(xs)
        pad = max(1, (high-low)*.12); low -= pad; high += pad
        def X(x): return 42+(x-low)/(high-low)*(w-84)
        self.create_rectangle(0, 66, w, 112, fill='#35495a', outline='')
        self.create_line(0, 89, w, 89, fill='#f1d28a', dash=(18, 12), width=2)
        for i in range(5):
            val = low+(high-low)*i/4; xx=X(val)
            self.create_line(xx, 112, xx, 120, fill=MUTED)
            self.create_text(xx, 132, text=f'{fmt(val,1)} m', fill=MUTED, font=(FONT,9))
        x = X(m.x(t)); start=X(m.x0)
        self.create_line(start, 31, start, 65, dash=(3,3), fill=MUTED)
        self.create_text(start, 21, text='início', fill=MUTED, font=(FONT,9))
        self.create_rectangle(x-18, 65, x+18, 87, fill=TEAL, outline=WHITE, width=2)
        self.create_rectangle(x-10, 55, x+9, 66, fill='#8bd4d0', outline=TEAL)
        for dx in (-12,12): self.create_oval(x+dx-5,82,x+dx+5,92, fill=NAVY, outline=WHITE)
        v = m.v(t)
        if abs(v) > .001:
            self.create_line(x, 46, x+(26 if v>0 else -26), 46, arrow='last', fill=TEAL_D, width=3)
        self.create_text(w-12, 14, text=f't = {fmt(t)} s', anchor='e', fill=INK, font=(FONT, 10,'bold'))


class Aplicacao:
    def __init__(self, root, data_file=DATA_FILE):
        self.root = root; self.data_file = data_file; self.d = carregar(data_file)
        self.root.title('Cinemática Challenge • Laboratório de movimento')
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        w, h = min(1340, sw-50), min(870, sh-80)
        root.geometry(f'{w}x{h}+{max(0,(sw-w)//2)}+{max(0,(sh-h)//2)}')
        root.minsize(min(1000,w), min(650,h)); root.configure(bg=BG)
        style = ttk.Style(root)
        try: style.theme_use('clam')
        except tk.TclError: pass
        style.configure('TProgressbar', background=TEAL, troughcolor=LINE, bordercolor=LINE, lightcolor=TEAL, darkcolor=TEAL)
        style.configure('TCombobox', padding=6, font=(FONT,11))
        self.nav = tk.Frame(root, bg=NAVY, width=218)
        self.nav.pack(side='left', fill='y'); self.nav.pack_propagate(False)
        self.main = tk.Frame(root, bg=BG); self.main.pack(side='left', expand=True, fill='both')
        self.header = tk.Frame(self.main, bg=WHITE, height=55)
        self.header.pack(fill='x'); self.header.pack_propagate(False)
        self.breadcrumb = label(self.header, 'INÍCIO', 10, MUTED, True); self.breadcrumb.pack(side='left', padx=24)
        self.status = label(self.header, '', 10, TEAL_D, True); self.status.pack(side='right', padx=24)
        self.body = tk.Frame(self.main, bg=BG); self.body.pack(fill='both', expand=True)
        self.job = None; self.page = ''; self.nav_buttons = {}
        self.build_nav(); self.home()
        root.protocol('WM_DELETE_WINDOW', self.close)

    def build_nav(self):
        brand = tk.Frame(self.nav, bg=NAVY); brand.pack(fill='x', padx=18, pady=(24,30))
        mark = tk.Canvas(brand, width=48, height=48, bg=NAVY, highlightthickness=0)
        mark.pack(anchor='w', pady=(0,12)); mark.create_rectangle(1,1,47,47,fill=TEAL,outline='')
        mark.create_line(10,34,10,12,fill=WHITE,width=2); mark.create_line(10,34,37,34,fill=WHITE,width=2)
        mark.create_line(13,30,22,27,29,19,37,10,fill=WHITE,width=3,arrow='last')
        label(brand,'CINEMÁTICA',16,WHITE,True).pack(anchor='w')
        label(brand,'CHALLENGE',16,'#71d7d1',True).pack(anchor='w')
        label(brand,'Laboratório de Física',10,'#b0c5d5').pack(anchor='w',pady=(7,0))
        label(self.nav,'EXPLORAR',9,'#9bb1c3',True).pack(anchor='w',padx=20,pady=(0,8))
        for key, txt, cmd in [('home','01   Painel inicial',self.home),('game','02   Modo desafio',self.game_menu),('lab','03   Laboratório',self.lab),('report','04   Desempenho',self.report),('help','05   Como jogar',self.help)]:
            b = button(self.nav,txt,cmd,False,bg=NAVY,fg='#dce8ef',activebackground=NAVY2,activeforeground=WHITE,highlightbackground=NAVY,anchor='w',padx=12,pady=13)
            b.pack(fill='x',padx=12,pady=2); self.nav_buttons[key]=b
        bottom = tk.Frame(self.nav,bg=NAVY); bottom.pack(side='bottom',fill='x',padx=18,pady=20)
        label(bottom,'IFSC • MÍDIAS INTEGRADAS',8,'#a3b8c9',True).pack(anchor='w')
        label(bottom,'Projeto educacional',10,'#dce8ef').pack(anchor='w',pady=(3,0))
        label(bottom,'Versão 1.0',9,'#a3b8c9').pack(anchor='w',pady=(3,0))

    def update_status(self):
        self.status.config(text=f'{pontuacao(self.d):,}'.replace(',','.') + f' pontos   •   {len(self.d["respostas"])}/{TOTAL} desafios')

    def persist(self):
        try: salvar(self.d,self.data_file)
        except OSError as e: messagebox.showwarning('Armazenamento local',f'Não foi possível salvar o progresso.\n{e}',parent=self.root)
        self.update_status()

    def stop(self):
        if self.job is not None:
            try: self.root.after_cancel(self.job)
            except tk.TclError: pass
            self.job = None
        self.playing = False

    def close(self):
        self.stop(); self.root.destroy()

    def screen(self, key, crumb):
        self.stop(); self.root.unbind('<Return>'); self.page = key
        for child in self.body.winfo_children(): child.destroy()
        for k,b in self.nav_buttons.items(): b.config(bg=NAVY2 if k==key else NAVY, fg=WHITE if k==key else '#dce8ef')
        self.breadcrumb.config(text=crumb.upper()); self.update_status()
        self.scroll = ScrollArea(self.body); self.scroll.pack(fill='both',expand=True)
        p = tk.Frame(self.scroll.inner,bg=BG); p.pack(fill='both',expand=True,padx=24,pady=20)
        return p

    def heading(self, p, kicker, title, subtitle):
        label(p,kicker,10,TEAL_D,True).pack(anchor='w')
        wrap_label(p,title,25,INK,True).pack(fill='x',pady=(4,2))
        wrap_label(p,subtitle,11,MUTED).pack(fill='x',pady=(0,17))

    def metrics(self, p):
        row = tk.Frame(p,bg=BG); row.pack(fill='x',pady=(0,16))
        n=len(self.d['respostas']); correct=sum(r['correta'] for r in self.d['respostas'].values())
        for i,(k,v,sub) in enumerate([('PONTUAÇÃO',f'{pontuacao(self.d):,}'.replace(',','.'),'Até 2.000 pontos'),('DESAFIOS',f'{n}/{TOTAL}','Primeiras respostas registradas'),('PRECISÃO',f'{100*correct/n:.0f}%' if n else '—','Acertos na primeira tentativa'),('FASES',f'{len(set(self.d["concluidas"]))}/5','Etapas concluídas')]):
            row.grid_columnconfigure(i,weight=1,uniform='metric')
            c=card(row); c.grid(row=0,column=i,sticky='nsew',padx=(0 if i==0 else 5,0 if i==3 else 5))
            f=tk.Frame(c,bg=WHITE); f.pack(fill='both',padx=12,pady=12)
            label(f,k,9,MUTED,True).pack(anchor='w'); label(f,v,23,TEAL_D,True).pack(anchor='w',pady=(3,1))
            wrap_label(f,sub,9,MUTED).pack(fill='x')

    def home(self):
        p=self.screen('home','Painel inicial')
        hero=tk.Frame(p,bg=NAVY2); hero.pack(fill='x',pady=(0,15))
        hero.grid_columnconfigure(0,weight=1); hero.grid_columnconfigure(1,weight=0)
        left=tk.Frame(hero,bg=NAVY2); left.grid(row=0,column=0,sticky='nsew',padx=24,pady=22)
        label(left,'FÍSICA • MOVIMENTO EM UMA DIMENSÃO',10,'#78d9d3',True).pack(anchor='w')
        wrap_label(left,'Explore o movimento.',27,WHITE,True).pack(fill='x',pady=(6,5))
        wrap_label(left,'Resolva situações-problema, experimente modelos físicos e interprete gráficos de posição, velocidade e aceleração.',11,'#d8e7ef').pack(fill='x')
        actions=tk.Frame(left,bg=NAVY2); actions.pack(anchor='w',pady=(17,0))
        button(actions,'Iniciar desafios',self.game_menu).pack(side='left',padx=(0,8))
        button(actions,'Abrir laboratório',self.lab,False).pack(side='left')
        art=tk.Canvas(hero,width=250,height=170,bg=NAVY2,highlightthickness=0); art.grid(row=0,column=1,padx=18,pady=12)
        for y in (35,65,95,125): art.create_line(22,y,232,y,fill='#31516a')
        for x in (22,64,106,148,190,232): art.create_line(x,25,x,135,fill='#31516a')
        art.create_line(22,135,238,135,fill='#a9c5d6',arrow='last'); art.create_line(22,135,22,18,fill='#a9c5d6',arrow='last')
        art.create_line(*[v for i in range(101) for v in (22+2.04*i,135-.011*i*i)],fill='#6de0d6',width=4)
        art.create_text(29,14,text='x (m)',anchor='w',fill='#c0d5df',font=(FONT,9)); art.create_text(235,149,text='t (s)',anchor='e',fill='#c0d5df',font=(FONT,9))
        self.metrics(p)
        label(p,'Sua trilha de aprendizagem',17,INK,True).pack(anchor='w',pady=(3,8))
        for i,f in enumerate(FASES): self.phase_row(p,i,f)

    def phase_row(self,p,i,f):
        c=card(p); c.pack(fill='x',pady=4); c.grid_columnconfigure(1,weight=1)
        done=i in self.d['concluidas']; open_=desbloqueada(self.d,i)
        no=tk.Label(c,text=f'{i+1:02}',font=(FONT,19,'bold'),fg=TEAL_D if open_ else MUTED,bg=PALE if open_ else BG,width=3,pady=8)
        no.grid(row=0,column=0,rowspan=2,padx=12,pady=9,sticky='ns')
        label(c,f.nome,13,INK,True).grid(row=0,column=1,sticky='ew',pady=(9,0))
        wrap_label(c,f.descricao,10,MUTED).grid(row=1,column=1,sticky='ew',pady=(0,9))
        text='Revisar' if done else ('Jogar' if open_ else 'Bloqueada')
        b=button(c,text,lambda n=i:self.start_phase(n),primary=open_ and not done,width=10)
        if not open_: b.config(state='disabled',cursor='arrow',disabledforeground=MUTED)
        b.grid(row=0,column=2,rowspan=2,padx=12,pady=9)

    def game_menu(self):
        p=self.screen('game','Modo desafio')
        self.heading(p,'TRILHA DE APRENDIZAGEM','Escolha uma fase','Cinco etapas progressivas, quatro desafios por etapa. Avance ao responder todos os desafios de cada fase.')
        self.metrics(p)
        for i,f in enumerate(FASES): self.phase_row(p,i,f)
        wrap_label(p,'Regras: 100 pontos por acerto na primeira tentativa sem dica; 70 com dica; zero se a primeira resposta estiver incorreta. Revisões permitem estudar novamente sem alterar a pontuação inicial.',10,MUTED).pack(fill='x',pady=(12,0))

    def start_phase(self,i):
        if not desbloqueada(self.d,i): return
        self.phase=i; self.index=0; self.session_correct=0
        # Retoma o primeiro desafio ainda não respondido em uma fase não concluída.
        if i not in self.d['concluidas']:
            pending=[j for j,q in enumerate(FASES[i].questoes) if q.id not in self.d['respostas']]
            if not pending:
                self.d['concluidas'].append(i); self.persist(); self.phase_summary(); return
            self.index=pending[0]
        self.show_question()

    def show_question(self):
        f=FASES[self.phase]; q=f.questoes[self.index]; self.q=q
        self.hinted=False; self.answered=False; self.started=time.monotonic()
        p=self.screen('game',f'Fase {self.phase+1} / Desafio {self.index+1}')
        line=tk.Frame(p,bg=BG); line.pack(fill='x',pady=(0,8))
        label(line,f'FASE {self.phase+1:02}  •  {f.nome.upper()}',10,TEAL_D,True).pack(side='left')
        label(line,f'Desafio {self.index+1} de {len(f.questoes)}',10,MUTED,True).pack(side='right')
        bar=ttk.Progressbar(p,maximum=len(f.questoes),value=self.index,mode='determinate'); bar.pack(fill='x',pady=(0,14))
        wrap_label(p,q.titulo,24,INK,True).pack(fill='x',pady=(0,4))
        formula=tk.Frame(p,bg=PALE); formula.pack(fill='x',pady=(0,12))
        wrap_label(formula,f.formula,11,TEAL_D,True).pack(fill='x',padx=12,pady=8)
        row=tk.Frame(p,bg=BG); row.pack(fill='x'); row.grid_columnconfigure(0,weight=3,uniform='quest'); row.grid_columnconfigure(1,weight=2,uniform='quest')
        qc=card(row); qc.grid(row=0,column=0,sticky='nsew',padx=(0,8)); right=card(row); right.grid(row=0,column=1,sticky='nsew',padx=(8,0))
        inner=tk.Frame(qc,bg=WHITE); inner.pack(fill='both',expand=True,padx=17,pady=14)
        wrap_label(inner,q.enunciado,13,INK,True).pack(fill='x',pady=(0,14))
        self.option_var=tk.StringVar(value=''); opts=list(q.opcoes); random.shuffle(opts); self.radio=[]
        for idx,option in enumerate(opts):
            r=tk.Radiobutton(inner,text=f'{chr(65+idx)}.   {option}',variable=self.option_var,value=option,bg=BG,fg=INK,activebackground=PALE,activeforeground=INK,selectcolor=PALE,anchor='w',justify='left',font=(FONT,11),relief='flat',padx=10,pady=10,highlightthickness=1,highlightbackground=LINE,indicatoron=True,cursor='hand2',command=self.select_answer)
            r.pack(fill='x',pady=3); r.bind('<Configure>',lambda e, r=r:r.config(wraplength=max(110,e.width-55))); self.radio.append((r,option))
        controls=tk.Frame(inner,bg=WHITE); controls.pack(fill='x',pady=(12,0))
        self.hint_btn=button(controls,'Ver dica',self.show_hint,False); self.hint_btn.pack(side='left')
        self.submit_btn=button(controls,'Confirmar',self.submit,state='disabled',disabledforeground='#dce8e8'); self.submit_btn.pack(side='right')
        self.hint_box=wrap_label(inner,'',10,AMBER,True); self.hint_box.pack(fill='x',pady=(8,0))
        rinner=tk.Frame(right,bg=WHITE); rinner.pack(fill='both',expand=True,padx=14,pady=14)
        label(rinner,'APOIO VISUAL' if q.grafico else 'CADERNO DE MISSÃO',10,TEAL_D,True).pack(anchor='w')
        if q.grafico:
            g=Grafico(rinner,260); g.pack(fill='x',pady=(10,0)); g.atualizar(q.modelo,q.grafico)
            wrap_label(rinner,'Leia as unidades, os eixos e os valores nos extremos do gráfico.',10,MUTED).pack(fill='x',pady=(8,0))
        else:
            wrap_label(rinner,'Estratégia de resolução',16,INK,True).pack(fill='x',pady=(12,6))
            for s in ('1. Identifique as grandezas conhecidas.','2. Observe o referencial e as unidades.','3. Escolha a relação física adequada.','4. Verifique o sinal e a unidade da resposta.'):
                wrap_label(rinner,s,11,MUTED).pack(fill='x',pady=5)
            wrap_label(rinner,'Após confirmar, a solução comentada será apresentada.',10,TEAL_D,True).pack(fill='x',pady=(13,0))
        self.feedback=card(p); self.feedback_inner=tk.Frame(self.feedback,bg=WHITE); self.feedback_inner.pack(fill='both',padx=17,pady=14)
        self.feedback.pack_forget(); self.fback_parent=p
        self.root.bind('<Return>',self.enter_answer)

    def enter_answer(self,e):
        if self.page=='game' and getattr(self,'submit_btn',None) is not None and self.submit_btn.winfo_exists() and not self.answered and self.option_var.get(): self.submit()

    def select_answer(self):
        if not self.answered: self.submit_btn.config(state='normal')

    def show_hint(self):
        if self.answered: return
        self.hinted=True; self.hint_box.config(text='Dica: '+self.q.dica); self.hint_btn.config(state='disabled')

    def submit(self):
        if self.answered or not self.option_var.get(): return
        self.answered=True; answer=self.option_var.get(); first=self.q.id not in self.d['respostas']
        ok=registrar(self.d,self.q,answer,self.hinted,time.monotonic()-self.started)
        self.session_correct += int(ok); self.persist(); self.submit_btn.config(state='disabled'); self.hint_btn.config(state='disabled')
        for r,opt in self.radio:
            color=GREEN if opt==self.q.opcoes[0] else RED if opt==answer else MUTED
            r.config(state='disabled',disabledforeground=color,bg='#e8f5eb' if opt==self.q.opcoes[0] else '#fce9e9' if opt==answer else BG)
        self.feedback.pack(fill='x',pady=(12,0))
        f=self.feedback_inner
        pts=(70 if self.hinted else 100) if ok else 0
        label(f,('RESPOSTA CORRETA' if ok else 'REVEJA SEU RACIOCÍNIO') + (f'   +{pts} pontos' if first else '   •   revisão'),12,GREEN if ok else RED,True).pack(anchor='w')
        wrap_label(f,self.q.explicacao,12,INK).pack(fill='x',pady=(7,10))
        if self.q.modelo:
            button(f,'Explorar este movimento no laboratório',lambda m=self.q.modelo:self.open_example(m),False).pack(anchor='w',pady=(0,7))
        button(f,'Próximo desafio' if self.index+1<len(FASES[self.phase].questoes) else 'Finalizar fase',self.next_question).pack(anchor='e')
        self.root.update_idletasks(); self.scroll.canvas.yview_moveto(1.0)

    def open_example(self,m):
        # O registro já foi salvo; o retorno à trilha retoma o primeiro desafio pendente.
        self.lab(m,return_phase=self.phase)

    def next_question(self):
        if not self.answered: return
        if self.index+1<len(FASES[self.phase].questoes):
            self.index+=1; self.show_question(); return
        if self.phase not in self.d['concluidas']:
            self.d['concluidas'].append(self.phase); self.persist()
        self.phase_summary()

    def phase_summary(self):
        i=self.phase; f=FASES[i]; p=self.screen('game','Fase concluída')
        self.heading(p,'ETAPA CONCLUÍDA',f'Fase {i+1}: {f.nome}','Revise seu desempenho e avance para o próximo conteúdo.')
        c=card(p); c.pack(fill='x'); inner=tk.Frame(c,bg=WHITE); inner.pack(fill='x',padx=22,pady=20)
        rs=[self.d['respostas'].get(q.id,{}) for q in f.questoes]; correct=sum(r.get('correta',False) for r in rs)
        points=sum((70 if r.get('dica') else 100) for r in rs if r.get('correta'))
        label(inner,f'{correct}/4 acertos iniciais  •  {points}/400 pontos',21,TEAL_D,True).pack(anchor='w')
        wrap_label(inner,'A pontuação registra a primeira tentativa. Retorne às questões para revisar as explicações; a revisão não altera o registro inicial.',11,MUTED).pack(fill='x',pady=(6,16))
        for q in f.questoes:
            wrap_label(inner,('ACERTO' if self.d['respostas'].get(q.id,{}).get('correta') else 'REVISAR')+'  •  '+q.titulo,11,GREEN if self.d['respostas'].get(q.id,{}).get('correta') else AMBER,True).pack(fill='x',pady=4)
        b=tk.Frame(inner,bg=WHITE); b.pack(fill='x',pady=(17,0))
        button(b,'Revisar fase',lambda:self.start_phase(i),False).pack(side='left')
        if i+1<len(FASES): button(b,'Avançar para próxima fase',lambda:self.start_phase(i+1)).pack(side='right')
        else: button(b,'Ver desempenho completo',self.report).pack(side='right')

    # ---------- Laboratório interativo ----------
    def lab(self, preset=None, return_phase=None):
        p=self.screen('lab','Laboratório virtual'); self.return_phase=return_phase
        self.heading(p,'SIMULAÇÃO INTERATIVA','Laboratório de movimento','Altere os parâmetros, preveja o comportamento do móvel e compare sua hipótese com a simulação.')
        if return_phase is not None: button(p,'Voltar aos desafios',lambda:self.resume_example(return_phase),False).pack(anchor='w',pady=(0,10))
        self.model=preset or Movimento(0,4,1,8); self.t=0.0; self.playing=False; self.updating=False
        c=card(p); c.pack(fill='x',pady=(0,10)); wrap=tk.Frame(c,bg=WHITE); wrap.pack(fill='x',padx=15,pady=12)
        top=tk.Frame(wrap,bg=WHITE); top.pack(fill='x',pady=(0,8)); label(top,'CONFIGURE O EXPERIMENTO',10,TEAL_D,True).pack(side='left')
        self.presets={'Personalizado':None,'MRU • avanço':Movimento(0,5,0,8),'MRU • retorno':Movimento(30,-5,0,8),'MRUV • partida':Movimento(0,0,2,8),'MRUV • frenagem':Movimento(0,12,-3,4),'MRUV • inversão':Movimento(0,4,-2,6),'Queda livre • eixo para baixo':Movimento(0,0,9.8,3)}
        self.preset_var=tk.StringVar(value='Personalizado'); combo=ttk.Combobox(top,textvariable=self.preset_var,values=list(self.presets),state='readonly',width=27); combo.pack(side='right'); combo.bind('<<ComboboxSelected>>',self.apply_preset)
        values=tk.Frame(wrap,bg=WHITE); values.pack(fill='x'); self.fields={}
        for i,(key,caption,val) in enumerate([('x0','Posição inicial (m)',self.model.x0),('v0','Velocidade inicial (m/s)',self.model.v0),('a','Aceleração (m/s²)',self.model.a),('duracao','Duração (s)',self.model.duracao)]):
            values.grid_columnconfigure(i,weight=1,uniform='input'); cell=tk.Frame(values,bg=WHITE); cell.grid(row=0,column=i,sticky='ew',padx=(0 if i==0 else 6,0 if i==3 else 6))
            label(cell,caption,10,MUTED,True).pack(anchor='w'); var=tk.StringVar(value=fmt(val)); self.fields[key]=var
            entry=tk.Entry(cell,textvariable=var,font=(FONT,13),fg=INK,bg=BG,relief='flat',highlightbackground=LINE,highlightcolor=TEAL,highlightthickness=1); entry.pack(fill='x',ipady=6,pady=(4,0)); entry.bind('<Return>',lambda e:self.apply_fields())
        act=tk.Frame(wrap,bg=WHITE); act.pack(fill='x',pady=(10,0)); self.error=wrap_label(act,'',10,RED); self.error.pack(side='left',fill='x',expand=True); button(act,'Aplicar parâmetros',self.apply_fields).pack(side='right')
        self.formula=wrap_label(wrap,'',10,TEAL_D,True); self.formula.pack(fill='x',pady=(8,0))
        visuals=tk.Frame(p,bg=BG); visuals.pack(fill='x',pady=(0,10)); visuals.grid_columnconfigure(0,weight=1,uniform='visual'); visuals.grid_columnconfigure(1,weight=1,uniform='visual')
        c2=card(visuals); c2.grid(row=0,column=0,sticky='nsew',padx=(0,5)); w2=tk.Frame(c2,bg=WHITE); w2.pack(fill='x',padx=12,pady=12)
        label(w2,'SIMULAÇÃO DO MÓVEL',10,TEAL_D,True).pack(anchor='w'); self.track=Pista(w2); self.track.pack(fill='x',pady=(12,8))
        controls=tk.Frame(w2,bg=WHITE); controls.pack(fill='x'); self.play_btn=button(controls,'Iniciar',self.toggle_play); self.play_btn.pack(side='left',padx=(0,6)); button(controls,'Reiniciar',self.reset_sim,False).pack(side='left')
        self.scale_var=tk.DoubleVar(value=0); self.scale=ttk.Scale(w2,from_=0,to=self.model.duracao,variable=self.scale_var,command=self.scrub); self.clock=label(controls,'0,0 s',10,TEAL_D,True); self.clock.pack(side='right')
        self.scale.pack(fill='x',padx=4,pady=(8,0))
        cm=card(p); cm.pack(fill='x'); metrics=tk.Frame(cm,bg=WHITE); metrics.pack(fill='x',padx=9,pady=9); self.live={}
        for i,(key,cap) in enumerate([('x','Posição'),('v','Velocidade'),('a','Aceleração'),('dx','Deslocamento'),('dist','Distância')]):
            metrics.grid_columnconfigure(i,weight=1,uniform='live'); f=tk.Frame(metrics,bg=BG); f.grid(row=0,column=i,sticky='ew',padx=3); label(f,cap,9,MUTED).pack(anchor='w',padx=8,pady=(6,0)); self.live[key]=label(f,'',14,INK,True); self.live[key].pack(anchor='w',padx=8,pady=(0,6))
        cg=card(visuals); cg.grid(row=0,column=1,sticky='nsew',padx=(5,0)); gtop=tk.Frame(cg,bg=WHITE); gtop.pack(fill='x',padx=12,pady=(10,0)); label(gtop,'GRÁFICO CINEMÁTICO',10,TEAL_D,True).pack(anchor='w'); selectors=tk.Frame(gtop,bg=WHITE); selectors.pack(fill='x',pady=(4,0))
        self.graph_type=tk.StringVar(value='x')
        for key,cap in [('x','Posição'),('v','Velocidade'),('a','Aceleração')]:
            tk.Radiobutton(selectors,text=cap,variable=self.graph_type,value=key,command=self.refresh_lab,bg=WHITE,fg=INK,activebackground=PALE,selectcolor=PALE,font=(FONT,10)).pack(side='left',padx=3)
        self.graph=Grafico(cg,220); self.graph.pack(fill='x',padx=12,pady=(4,8))
        wrap_label(p,'Modelo unidimensional com aceleração constante. A pista utiliza escala espacial ajustada ao experimento; a posição da figura não representa uma dimensão real do veículo.',10,MUTED).pack(fill='x',pady=10)
        self.refresh_lab()

    def resume_example(self,i):
        if self.index+1 < len(FASES[i].questoes):
            self.phase=i; self.index+=1; self.show_question()
        else:
            self.phase=i
            if i not in self.d['concluidas']: self.d['concluidas'].append(i); self.persist()
            self.phase_summary()

    def apply_preset(self,_):
        m=self.presets[self.preset_var.get()]
        if m:
            for k,v in self.fields.items(): v.set(fmt(getattr(m,k)))
            self.apply_fields(from_preset=True)

    def apply_fields(self,from_preset=False):
        try:
            v={k:float(s.get().strip().replace(',','.')) for k,s in self.fields.items()}
            if not all(math.isfinite(n) for n in v.values()): raise ValueError
            if not (-1000<=v['x0']<=1000 and -100<=v['v0']<=100 and -50<=v['a']<=50 and .5<=v['duracao']<=60):
                self.error.config(text='Limites: |x₀| ≤ 1.000 m; |v₀| ≤ 100 m/s; |a| ≤ 50 m/s²; duração de 0,5 a 60 s.'); return
        except ValueError:
            self.error.config(text='Digite valores numéricos válidos, usando vírgula ou ponto decimal.'); return
        self.error.config(text=''); self.stop(); self.model=Movimento(**v); self.t=0
        if not from_preset: self.preset_var.set('Personalizado')
        self.scale.configure(to=self.model.duracao); self.refresh_lab()

    def refresh_lab(self):
        if self.page!='lab': return
        m,t=self.model,self.t
        self.formula.config(text=f'x(t) = {fmt(m.x0)} + ({fmt(m.v0)})t + ({fmt(m.a)})t²/2     |     v(t) = {fmt(m.v0)} + ({fmt(m.a)})t')
        self.updating=True; self.scale_var.set(t); self.updating=False
        self.clock.config(text=f'{fmt(t)} / {fmt(m.duracao)} s'); self.play_btn.config(text='Pausar' if self.playing else ('Repetir' if t>=m.duracao else 'Iniciar'))
        for k,val,unit in [('x',m.x(t),'m'),('v',m.v(t),'m/s'),('a',m.a,'m/s²'),('dx',m.x(t)-m.x0,'m'),('dist',m.distancia(t),'m')]: self.live[k].config(text=f'{fmt(val)} {unit}')
        self.track.atualizar(m,t); self.graph.atualizar(m,self.graph_type.get(),t)

    def toggle_play(self):
        if self.playing:
            self.stop(); self.refresh_lab(); return
        if self.t>=self.model.duracao: self.t=0
        self.playing=True; self.last_time=time.monotonic(); self.tick()

    def tick(self):
        self.job=None
        if not self.playing or self.page!='lab': return
        now=time.monotonic(); self.t=min(self.model.duracao,self.t+now-self.last_time); self.last_time=now
        if self.t>=self.model.duracao: self.playing=False
        self.refresh_lab()
        if self.playing: self.job=self.root.after(40,self.tick)

    def reset_sim(self): self.stop(); self.t=0; self.refresh_lab()

    def scrub(self,val):
        if self.updating or self.page!='lab': return
        self.stop(); self.t=float(val); self.refresh_lab()

    # ---------- Relatório e orientações ----------
    def report(self):
        p=self.screen('report','Desempenho')
        self.heading(p,'AVALIAÇÃO FORMATIVA','Meu desempenho','Acompanhe os acertos na primeira tentativa e identifique quais conteúdos precisam de revisão.')
        self.metrics(p)
        c=card(p); c.pack(fill='x',pady=(0,12)); inner=tk.Frame(c,bg=WHITE); inner.pack(fill='x',padx=18,pady=15)
        label(inner,'Desempenho por conteúdo',17,INK,True).pack(anchor='w',pady=(0,12))
        for i,f in enumerate(FASES):
            rs=[self.d['respostas'][q.id] for q in f.questoes if q.id in self.d['respostas']]; a=sum(r['correta'] for r in rs); n=len(rs)
            row=tk.Frame(inner,bg=WHITE); row.pack(fill='x',pady=5); row.grid_columnconfigure(1,weight=1)
            label(row,f'{i+1}. {f.nome}',11,INK,True,width=23).grid(row=0,column=0,sticky='w')
            ttk.Progressbar(row,maximum=4,value=a).grid(row=0,column=1,sticky='ew',padx=10)
            label(row,f'{a}/{n} acertos' if n else 'Não iniciado',10,MUTED,width=14).grid(row=0,column=2,sticky='e')
        c2=card(p); c2.pack(fill='x'); f2=tk.Frame(c2,bg=WHITE); f2.pack(fill='x',padx=18,pady=15)
        label(f2,'Histórico e dados locais',16,INK,True).pack(anchor='w')
        events=self.d['historico']; hints=sum(bool(r.get('dica')) for r in events)
        wrap_label(f2,f'{len(events)} respostas registradas, incluindo revisões. Dicas utilizadas em {hints} tentativas. A exportação CSV contém questão, resposta, acerto, dica e tempo decorrido.',11,MUTED).pack(fill='x',pady=(5,10))
        for e in events[-5:][::-1]:
            q=QUESTOES.get(e.get('questao')); name=q.titulo if q else str(e.get('questao','—'))
            wrap_label(f2,f'{name}  •  '+('Correta' if e.get('correta') else 'Incorreta')+f'  •  {e.get("segundos","—")} s',10,GREEN if e.get('correta') else AMBER).pack(fill='x',pady=2)
        row=tk.Frame(f2,bg=WHITE); row.pack(fill='x',pady=(14,0)); button(row,'Exportar CSV',self.export).pack(side='left'); button(row,'Reiniciar progresso',self.clear_data,False).pack(side='right')
        wrap_label(p,'Os dados ficam no computador e não são transmitidos pela aplicação. Não há cadastro de estudantes. O histórico não mede, por si só, ganho de aprendizagem.',10,MUTED).pack(fill='x',pady=10)

    def export(self):
        path=filedialog.asksaveasfilename(parent=self.root,title='Exportar tentativas',defaultextension='.csv',filetypes=[('Arquivo CSV','*.csv')],initialfile='cinematica_tentativas.csv')
        if not path:return
        try: exportar_csv(self.d,Path(path)); messagebox.showinfo('Exportação','Histórico exportado com sucesso.',parent=self.root)
        except OSError as e: messagebox.showerror('Exportação',str(e),parent=self.root)

    def clear_data(self):
        if messagebox.askyesno('Reiniciar progresso','Apagar todo o histórico e a pontuação deste computador? Esta ação não pode ser desfeita. Exporte o CSV antes, se desejar conservar os dados.',parent=self.root):
            self.d=novo_progresso(); self.persist(); self.report()

    def help(self):
        p=self.screen('help','Como jogar')
        self.heading(p,'GUIA DO ESTUDANTE','Como utilizar o recurso','Aprenda os conceitos, formule hipóteses e analise seus resultados.')
        for title,txt in [('01  Modo desafio','Escolha uma fase desbloqueada, leia a situação, marque uma alternativa e confirme. Se precisar, consulte a dica. Depois, analise a resolução e avance. Todas as quatro questões respondidas liberam a etapa seguinte, independentemente da pontuação.'),('02  Laboratório virtual','Escolha um experimento ou informe posição inicial, velocidade inicial, aceleração e duração. Clique em Aplicar parâmetros. Use Iniciar, Pausar, Reiniciar ou a barra de tempo. Alterne entre os gráficos de posição, velocidade e aceleração.'),('03  Avaliação formativa','A primeira resposta de cada desafio define a pontuação: 100 pontos por acerto sem dica, 70 com dica e zero por erro. As revisões registram novas tentativas, sem modificar os resultados iniciais. A aba Desempenho permite exportar os registros em CSV.'),('04  Conceitos e limites','O referencial é unidimensional. No MRU, a aceleração é zero. No MRUV, a aceleração é constante. Os gráficos representam o modelo matemático idealizado; colisões, resistência do ar e efeitos de atrito não são simulados. A queda livre usa o eixo positivo para baixo.'),('05  Sobre o projeto','Cinemática Challenge é um protótipo de jogo educacional para o ensino de Física. Projeto de TCC da Especialização em Mídias Integradas na Educação – IFSC. Autoria acadêmica: Jackeline Ribeiro Figueredo. Versão local, sem conexão obrigatória com a internet.')]:
            c=card(p); c.pack(fill='x',pady=5); f=tk.Frame(c,bg=WHITE); f.pack(fill='x',padx=17,pady=13); label(f,title,13,TEAL_D,True).pack(anchor='w'); wrap_label(f,txt,11,INK).pack(fill='x',pady=(5,0))


def main():
    root=tk.Tk(); Aplicacao(root); root.mainloop()


if __name__=='__main__': main()
