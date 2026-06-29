"""
Configuracoes gerais do jogo Guardiao Estelar.
Centralizei aqui as constantes pra nao ficar com "numero magico" espalhado
pelo codigo. Se quiser mudar dificuldade, cores ou tamanho da tela, mexe aqui.
"""

import os
import sys

# ---------------------------------------------------------------------------
# Caminho dos arquivos (imagens e sons)
# ---------------------------------------------------------------------------
# Uso sempre caminho RELATIVO em vez de absoluto, senao o jogo so funcionaria
# no meu computador. A funcao abaixo descobre a pasta base do projeto.
# O "if hasattr(sys, '_MEIPASS')" trata o caso do executavel gerado pelo
# PyInstaller, que descompacta os assets numa pasta temporaria.
def caminho_recurso(relativo):
    # Monto uma lista de pastas-base onde o arquivo PODE estar e uso a
    # primeira que existir. Isso cobre os tres casos:
    #   1) rodando o .py normalmente   -> pasta do projeto
    #   2) .exe com assets embutidos   -> pasta temporaria do PyInstaller
    #   3) .exe com a pasta assets/ copiada ao lado dele (Dica 2 do trabalho)
    candidatos = []
    if getattr(sys, "frozen", False):           # esta rodando como .exe
        candidatos.append(os.path.dirname(sys.executable))   # ao lado do exe
        if hasattr(sys, "_MEIPASS"):
            candidatos.append(sys._MEIPASS)                  # embutido no exe
    else:                                       # esta rodando como .py
        candidatos.append(os.path.dirname(os.path.abspath(__file__)))

    for base in candidatos:
        caminho = os.path.join(base, relativo)
        if os.path.exists(caminho):
            return caminho
    return os.path.join(candidatos[0], relativo)  # fallback


# ---------------------------------------------------------------------------
# Janela
# ---------------------------------------------------------------------------
LARGURA = 800
ALTURA = 600
FPS = 60
TITULO = "Guardiao Estelar"

# ---------------------------------------------------------------------------
# Regras do jogo
# ---------------------------------------------------------------------------
VIDAS_INICIAIS = 3
META_PONTOS = 500          # pontuacao para vencer
PONTOS_POR_INIMIGO = 25

VEL_JOGADOR = 6
COOLDOWN_TIRO = 250        # tempo (ms) entre um tiro e outro do jogador
VEL_TIRO_JOGADOR = -10     # negativo = sobe

VEL_INIMIGO_MIN = 2
VEL_INIMIGO_MAX = 4
VEL_TIRO_INIMIGO = 5
INTERVALO_SPAWN = 900      # ms entre o surgimento de inimigos (vai diminuindo)
CHANCE_TIRO_INIMIGO = 0.004  # probabilidade por frame de um inimigo atirar

# ---------------------------------------------------------------------------
# Cores (R, G, B)
# ---------------------------------------------------------------------------
BRANCO = (240, 240, 245)
PRETO = (10, 10, 18)
CIANO = (90, 220, 255)
AMARELO = (255, 215, 80)
VERMELHO = (235, 80, 80)
VERDE = (110, 230, 140)
CINZA = (130, 130, 150)
ROXO = (150, 110, 220)
