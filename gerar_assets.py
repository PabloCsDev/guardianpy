"""
gerar_assets.py
---------------
Esse script cria as imagens (.png) e os sons (.wav) usados no jogo e salva
dentro da pasta assets/. Rodei ele uma vez para gerar os arquivos; eles ja
ficam salvos no projeto, entao nao precisa rodar de novo para jogar.

Deixei aqui no projeto pra mostrar de onde os assets vieram e pra poder
regerar caso eu queira mudar alguma cor ou formato.

Uso:  python gerar_assets.py
"""

import os
import math
import wave
import struct
import random

import pygame

PASTA = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(PASTA, "assets", "imagens")
SOM = os.path.join(PASTA, "assets", "sons")
os.makedirs(IMG, exist_ok=True)
os.makedirs(SOM, exist_ok=True)

pygame.init()
# precisamos de um display para algumas operacoes de superficie com alpha
pygame.display.set_mode((1, 1))


# ===========================================================================
# IMAGENS
# ===========================================================================
def salvar(surf, nome):
    pygame.image.save(surf, os.path.join(IMG, nome))
    print("imagem:", nome)


def gerar_nave():
    s = pygame.Surface((50, 50), pygame.SRCALPHA)
    corpo = (90, 220, 255)
    detalhe = (40, 130, 200)
    # corpo triangular da nave apontando pra cima
    pygame.draw.polygon(s, corpo, [(25, 2), (6, 44), (44, 44)])
    pygame.draw.polygon(s, detalhe, [(25, 12), (16, 44), (34, 44)])
    # asas
    pygame.draw.polygon(s, detalhe, [(6, 44), (0, 50), (14, 40)])
    pygame.draw.polygon(s, detalhe, [(44, 44), (50, 50), (36, 40)])
    # cabine
    pygame.draw.circle(s, (255, 255, 255), (25, 26), 5)
    pygame.draw.circle(s, (200, 240, 255), (25, 26), 3)
    # chamas do motor
    pygame.draw.polygon(s, (255, 170, 60), [(20, 44), (25, 50), (30, 44)])
    salvar(s, "nave.png")


def gerar_inimigo():
    s = pygame.Surface((46, 46), pygame.SRCALPHA)
    corpo = (200, 90, 220)
    detalhe = (120, 50, 150)
    # nave inimiga apontando pra baixo (formato de "morcego"/disco)
    pygame.draw.ellipse(s, corpo, (3, 8, 40, 26))
    pygame.draw.ellipse(s, detalhe, (10, 14, 26, 14))
    pygame.draw.polygon(s, corpo, [(8, 28), (0, 44), (16, 30)])
    pygame.draw.polygon(s, corpo, [(38, 28), (46, 44), (30, 30)])
    # "olho" vermelho
    pygame.draw.circle(s, (255, 80, 80), (23, 21), 5)
    pygame.draw.circle(s, (255, 200, 200), (23, 21), 2)
    salvar(s, "inimigo.png")


def gerar_tiro(nome, cor):
    s = pygame.Surface((8, 20), pygame.SRCALPHA)
    pygame.draw.rect(s, cor, (2, 0, 4, 20), border_radius=2)
    pygame.draw.rect(s, (255, 255, 255), (3, 2, 2, 6))
    salvar(s, nome)


def gerar_fundo():
    s = pygame.Surface((800, 600))
    # gradiente vertical do azul bem escuro para o quase preto
    for y in range(600):
        t = y / 600
        r = int(12 + 8 * (1 - t))
        g = int(10 + 14 * (1 - t))
        b = int(30 + 40 * (1 - t))
        pygame.draw.line(s, (r, g, b), (0, y), (800, y))
    # umas estrelas estaticas distantes (as proximas sao animadas no jogo)
    rnd = random.Random(7)  # semente fixa pra gerar sempre igual
    for _ in range(140):
        x = rnd.randint(0, 799)
        y = rnd.randint(0, 599)
        brilho = rnd.randint(40, 120)
        s.set_at((x, y), (brilho, brilho, brilho + 20))
    salvar(s, "fundo.png")


# ===========================================================================
# SONS (.wav)  -  sintetizados na mao, sem bibliotecas externas
# ===========================================================================
TAXA = 22050  # amostras por segundo


def escrever_wav(nome, amostras):
    """Recebe uma lista de floats entre -1 e 1 e grava um WAV mono 16 bits."""
    caminho = os.path.join(SOM, nome)
    with wave.open(caminho, "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TAXA)
        quadros = bytearray()
        for a in amostras:
            valor = int(max(-1.0, min(1.0, a)) * 32767)
            quadros += struct.pack("<h", valor)
        w.writeframes(bytes(quadros))
    print("som:", nome)


def tom(freq, dur, volume=0.5, onda="seno"):
    n = int(TAXA * dur)
    out = []
    for i in range(n):
        t = i / TAXA
        if onda == "quadrada":
            v = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        else:
            v = math.sin(2 * math.pi * freq * t)
        # envelope simples para nao "estalar" no inicio/fim
        env = min(1.0, i / 200) * min(1.0, (n - i) / 400)
        out.append(v * volume * env)
    return out


def ruido(dur, volume=0.5, decaimento=True):
    n = int(TAXA * dur)
    rnd = random.Random(3)
    out = []
    for i in range(n):
        env = (1 - i / n) if decaimento else 1.0
        out.append((rnd.uniform(-1, 1)) * volume * env)
    return out


def gerar_sons():
    # tiro do jogador: blip curto descendo de tom
    s = []
    n = int(TAXA * 0.12)
    for i in range(n):
        t = i / TAXA
        freq = 880 - 500 * (i / n)
        env = (1 - i / n)
        s.append(math.sin(2 * math.pi * freq * t) * 0.4 * env)
    escrever_wav("tiro.wav", s)

    # explosao do inimigo: ruido com decaimento + um grave
    exp = ruido(0.35, 0.6)
    grave = tom(90, 0.35, 0.3)
    escrever_wav("explosao.wav", [a + b for a, b in zip(exp, grave)])

    # dano no jogador: buzz grave curto
    escrever_wav("dano.wav", tom(140, 0.25, 0.5, onda="quadrada"))

    # vitoria: arpejo subindo (do - mi - sol - do)
    vit = []
    for f in (523, 659, 784, 1046):
        vit += tom(f, 0.16, 0.45)
    escrever_wav("vitoria.wav", vit)

    # game over: tons descendo
    go = []
    for f in (440, 349, 261, 196):
        go += tom(f, 0.20, 0.45, onda="quadrada")
    escrever_wav("gameover.wav", go)


if __name__ == "__main__":
    gerar_nave()
    gerar_inimigo()
    gerar_tiro("tiro.png", (255, 230, 90))
    gerar_tiro("tiro_inimigo.png", (255, 100, 100))
    gerar_fundo()
    gerar_sons()
    print("\nAssets gerados em assets/imagens e assets/sons.")
    pygame.quit()
