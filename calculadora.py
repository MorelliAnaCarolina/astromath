"""
Calculadora Alien 👽
Estilo: fundo preto + verde neon, botões 3D.

Requer apenas Python 3 (tkinter já vem incluso).
Opcional: pip install pillow  -> redimensiona PNG com qualidade melhor.

Execute:  python calculadora_alien.py

IMAGEM (PNG):
  - Coloque o arquivo PNG na mesma pasta do script
  - Edite a linha CAMINHO_IMAGEM logo abaixo (ex.: "alien.png")
  - A imagem é ajustada ao tamanho do quadro sem distorcer.
  - Para mudar o tamanho do quadro, edite SLOT_W e SLOT_H.
"""

import ast
import operator
import os
import tkinter as tk
from fractions import Fraction

try:
    from PIL import Image, ImageTk
    PIL_OK = True
except ImportError:
    PIL_OK = False

# ---------- Tamanho do quadro da imagem ----------
SLOT_W = 332
SLOT_H = 120

# ---------- Imagem PNG (edite aqui) ----------
# Nome do arquivo (na mesma pasta do script) ou caminho completo.
# Exemplos: "alien.png"  |  "imagens/logo.png"  |  r"C:\\Users\\voce\\alien.png"
# Deixe "" para ficar sem imagem.
CAMINHO_IMAGEM = "alien.png"

# ---------- Paleta ----------
BG = "#000000"
PAINEL = "#050a06"
NEON = "#4cff3f"
NEON_FRACO = "#1f8f1a"
VERDE_MEDIO = "#85c96f"
VERDE_ESCURO = "#0d2b12"
AMARELO = "#f4ff5c"

FONTE_BOTAO = ("Courier New", 17, "bold")

# ---------- Avaliador seguro ----------
OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.USub: operator.neg,
}


def avaliar(no):
    if isinstance(no, ast.Expression):
        return avaliar(no.body)
    if isinstance(no, ast.Constant) and isinstance(no.value, (int, float)):
        return no.value
    if isinstance(no, ast.BinOp) and type(no.op) in OPS:
        return OPS[type(no.op)](avaliar(no.left), avaliar(no.right))
    if isinstance(no, ast.UnaryOp) and type(no.op) in OPS:
        return OPS[type(no.op)](avaliar(no.operand))
    raise ValueError("expressão inválida")


def calcular(expr: str) -> str:
    expr = expr.replace("×", "*").replace("÷", "/").replace("−", "-")
    resultado = avaliar(ast.parse(expr, mode="eval"))
    if isinstance(resultado, float) and resultado.is_integer():
        resultado = int(resultado)
    elif isinstance(resultado, float):
        resultado = round(resultado, 10)
    return str(resultado)


# ---------- Utilidades ----------
def clarear(hex_cor, f=0.25):
    """Mistura a cor com branco (f = 0..1)."""
    hex_cor = hex_cor.lstrip("#")
    r, g, b = (int(hex_cor[i:i + 2], 16) for i in (0, 2, 4))
    r, g, b = (int(c + (255 - c) * f) for c in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def carregar_png(caminho, max_w, max_h):
    """Carrega o PNG e ajusta ao quadro (sem distorcer, centralizado)."""
    if PIL_OK:
        img = Image.open(caminho).convert("RGBA")
        escala = min(max_w / img.width, max_h / img.height)
        novo = (max(1, int(img.width * escala)), max(1, int(img.height * escala)))
        img = img.resize(novo, Image.LANCZOS)
        return ImageTk.PhotoImage(img)

    # Sem Pillow: usa subsample/zoom do próprio tkinter (escala aproximada)
    foto = tk.PhotoImage(file=caminho)
    escala = min(max_w / foto.width(), max_h / foto.height())
    frac = Fraction(escala).limit_denominator(12)
    n, d = frac.numerator, frac.denominator
    if n == 0:
        n, d = 1, max(1, int(1 / escala))
    if d > 1:
        foto = foto.subsample(d, d)
    if n > 1:
        foto = foto.zoom(n, n)
    return foto


# ---------- Botão 3D ----------
class Botao3D(tk.Canvas):
    def __init__(self, master, texto, w, h, face, base, fg, comando, prof=7):
        super().__init__(master, width=w, height=h + prof, bg=BG,
                         highlightthickness=0, cursor="hand2")
        self.texto, self.w, self.h, self.prof = texto, w, h, prof
        self.face, self.base, self.fg, self.comando = face, base, fg, comando
        self.pressionado = False
        self.hover = False
        self.dentro = False

        self.bind("<Enter>", self._entrar)
        self.bind("<Leave>", self._sair)
        self.bind("<ButtonPress-1>", self._apertar)
        self.bind("<ButtonRelease-1>", self._soltar)
        self._desenhar()

    def _retangulo(self, x1, y1, x2, y2, r, **kw):
        pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
               x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
               x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
        return self.create_polygon(pts, smooth=True, **kw)

    def _desenhar(self):
        self.delete("all")
        w, h, p = self.w, self.h, self.prof
        deslocamento = p - 3 if self.pressionado else 0
        cor_face = clarear(self.face, 0.18) if self.hover else self.face
        brilho = clarear(self.face, 0.45)

        # lateral / sombra (dá a profundidade)
        self._retangulo(2, p, w - 2, h + p - 1, 12, fill=self.base,
                        outline=self.base)
        # face do botão
        y0 = deslocamento
        self._retangulo(2, y0 + 1, w - 2, y0 + h - 1, 12, fill=cor_face,
                        outline=NEON_FRACO, width=1)
        # reflexo no topo
        self.create_line(14, y0 + 5, w - 14, y0 + 5, fill=brilho, width=2,
                         capstyle="round")
        # texto
        self.create_text(w / 2, y0 + h / 2 + 1, text=self.texto,
                         font=FONTE_BOTAO, fill=self.fg)

    def _entrar(self, _):
        self.hover = True
        self.dentro = True
        self._desenhar()

    def _sair(self, _):
        self.hover = False
        self.dentro = False
        self.pressionado = False
        self._desenhar()

    def _apertar(self, _):
        self.pressionado = True
        self._desenhar()

    def _soltar(self, _):
        if self.pressionado and self.dentro:
            self.comando(self.texto)
        self.pressionado = False
        self._desenhar()

    def piscar(self):
        """Simula o clique (usado pelo teclado)."""
        self.pressionado = True
        self._desenhar()

        def soltar():
            self.pressionado = False
            self._desenhar()
        self.after(90, soltar)
        self.comando(self.texto)


# ---------- Interface ----------
class CalculadoraAlien(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculadora Alien")
        self.configure(bg=BG, padx=18, pady=16)
        self.resizable(False, False)

        self.expressao = ""
        self.limpar_na_proxima = False
        self.botoes = {}
        self._foto = None

        self._criar_slot_imagem()
        self._criar_display()
        self._criar_botoes()
        self._atalhos_teclado()

    # --- quadro para a imagem PNG (definida em CAMINHO_IMAGEM) ---
    def _criar_slot_imagem(self):
        self.slot = tk.Canvas(self, width=SLOT_W, height=SLOT_H, bg=BG,
                              highlightthickness=0)
        self.slot.pack()
        self._foto = None

        if not CAMINHO_IMAGEM:
            return self.slot.pack_forget()

        caminho = CAMINHO_IMAGEM
        if not os.path.isabs(caminho):
            pasta = os.path.dirname(os.path.abspath(__file__))
            caminho = os.path.join(pasta, caminho)

        if not os.path.isfile(caminho):
            return self._aviso(f"imagem não encontrada:\n{CAMINHO_IMAGEM}")
        try:
            self._foto = carregar_png(caminho, SLOT_W - 6, SLOT_H - 6)
        except Exception as erro:
            return self._aviso(f"erro ao abrir a imagem:\n{erro}")
        self.slot.create_image(SLOT_W / 2, SLOT_H / 2, image=self._foto)

    def _aviso(self, texto):
        self.slot.create_rectangle(3, 3, SLOT_W - 3, SLOT_H - 3,
                                   outline=NEON_FRACO, dash=(6, 4), width=2)
        self.slot.create_text(SLOT_W / 2, SLOT_H / 2, text=texto,
                              font=("Courier New", 10), fill=VERDE_MEDIO,
                              justify="center", width=SLOT_W - 24)

    # --- display ---
    def _criar_display(self):
        externa = tk.Frame(self, bg=NEON, padx=2, pady=2)
        externa.pack(fill="x", pady=(12, 14))

        espaco = tk.Frame(externa, bg=BG, padx=2, pady=2)
        espaco.pack(fill="x")

        interno = tk.Frame(espaco, bg=PAINEL)
        interno.pack(fill="x")

        self.linha_expr = tk.Label(
            interno, text="", font=("Courier New", 12), fg=VERDE_MEDIO,
            bg=PAINEL, anchor="e",
        )
        self.linha_expr.pack(fill="x", padx=10, pady=(8, 0))

        self.display = tk.Label(
            interno, text="0", font=("Courier New", 30, "bold"), fg=NEON,
            bg=PAINEL, anchor="e",
        )
        self.display.pack(fill="x", padx=10, pady=(0, 8))

    # --- botões 3D ---
    def _criar_botoes(self):
        grade = tk.Frame(self, bg=BG)
        grade.pack()

        layout = [
            [("C", 2), ("⌫", 1), ("÷", 1)],
            [("7", 1), ("8", 1), ("9", 1), ("×", 1)],
            [("4", 1), ("5", 1), ("6", 1), ("−", 1)],
            [("1", 1), ("2", 1), ("3", 1), ("+", 1)],
            [("0", 2), (".", 1), ("=", 1)],
        ]
        operadores = {"÷", "×", "−", "+"}

        LARG, ALT, GAP = 76, 54, 8

        for r, linha in enumerate(layout):
            col = 0
            for texto, span in linha:
                if texto == "=":
                    face, base, fg = NEON, NEON_FRACO, BG
                elif texto in ("C", "⌫"):
                    face, base, fg = "#3a1a14", "#1a0a07", "#ff6b4a"
                elif texto in operadores:
                    face, base, fg = "#17451f", "#071a0b", NEON
                else:
                    face, base, fg = "#0f2414", "#040b06", NEON

                largura = LARG * span + GAP * (span - 1)
                b = Botao3D(grade, texto, largura, ALT, face, base, fg,
                            self.pressionar)
                b.grid(row=r, column=col, columnspan=span,
                       padx=GAP // 2, pady=GAP // 2)
                self.botoes[texto] = b
                col += span

    def _atalhos_teclado(self):
        self.bind("<Key>", self._tecla)
        self.bind("<Return>", lambda e: self.botoes["="].piscar())
        self.bind("<KP_Enter>", lambda e: self.botoes["="].piscar())
        self.bind("<BackSpace>", lambda e: self.botoes["⌫"].piscar())
        self.bind("<Escape>", lambda e: self.botoes["C"].piscar())

    def _tecla(self, e):
        mapa = {"*": "×", "/": "÷", "-": "−", ",": "."}
        t = mapa.get(e.char, e.char)
        if t and t in self.botoes and t not in ("C", "⌫", "="):
            self.botoes[t].piscar()

    # --- lógica ---
    def pressionar(self, t):
        if t == "C":
            self.expressao = ""
            self.linha_expr.config(text="")
            self._mostrar("0")
            return

        if t == "⌫":
            self.expressao = self.expressao[:-1]
            self._mostrar(self.expressao or "0")
            return

        if t == "=":
            if not self.expressao:
                return
            try:
                res = calcular(self.expressao)
                self.linha_expr.config(text=self.expressao + " =")
                self.expressao = res
                self._mostrar(res)
                self.limpar_na_proxima = True
            except ZeroDivisionError:
                self._erro("÷ por zero! 👽")
            except Exception:
                self._erro("Erro 👽")
            return

        # dígito após resultado começa nova conta; operador continua
        if self.limpar_na_proxima and t not in "+−×÷":
            self.expressao = ""
        self.limpar_na_proxima = False

        # evita dois operadores seguidos
        if self.expressao and self.expressao[-1] in "+−×÷" and t in "+−×÷":
            self.expressao = self.expressao[:-1]

        self.expressao += t
        self._mostrar(self.expressao)

    def _mostrar(self, texto):
        tam = 30 if len(texto) <= 11 else 20 if len(texto) <= 18 else 14
        self.display.config(text=texto, font=("Courier New", tam, "bold"), fg=NEON)

    def _erro(self, msg):
        self.expressao = ""
        self.limpar_na_proxima = False
        self.display.config(text=msg, font=("Courier New", 18, "bold"), fg=AMARELO)


if __name__ == "__main__":
    CalculadoraAlien().mainloop()