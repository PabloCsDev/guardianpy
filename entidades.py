"""
entidades.py
------------
Aqui ficam as classes dos objetos que aparecem na tela: o jogador, os
inimigos, os tiros, as explosoes e as estrelas do fundo.

Todas herdam de pygame.sprite.Sprite, assim consigo usar os grupos de
sprites do pygame para desenhar e detectar colisao de forma mais facil.
"""

import random

import pygame

import config


class Estrela:
    """Estrela do fundo que desce pra dar sensacao de movimento (parallax).
    Nao e um Sprite porque eu desenho ela na mao com um circulo."""

    def __init__(self):
        self.x = random.randint(0, config.LARGURA)
        self.y = random.randint(0, config.ALTURA)
        # estrelas mais "proximas" sao maiores e descem mais rapido
        self.tamanho = random.choice([1, 1, 2, 2, 3])
        self.vel = self.tamanho * 0.6

    def atualizar(self):
        self.y += self.vel
        if self.y > config.ALTURA:
            self.y = 0
            self.x = random.randint(0, config.LARGURA)

    def desenhar(self, tela):
        cor = (200, 200, 230) if self.tamanho >= 2 else (120, 120, 150)
        pygame.draw.circle(tela, cor, (int(self.x), int(self.y)), self.tamanho)


class Tiro(pygame.sprite.Sprite):
    """Tiro disparado tanto pelo jogador quanto pelos inimigos.
    A direcao depende do sinal de vel_y (negativo sobe, positivo desce)."""

    def __init__(self, x, y, vel_y, imagem, do_jogador):
        super().__init__()
        self.image = imagem
        self.rect = self.image.get_rect(center=(x, y))
        self.vel_y = vel_y
        self.do_jogador = do_jogador  # True = tiro do jogador

    def update(self):
        self.rect.y += self.vel_y
        # se saiu da tela (em cima ou embaixo), remove o sprite
        if self.rect.bottom < 0 or self.rect.top > config.ALTURA:
            self.kill()


class Jogador(pygame.sprite.Sprite):
    """A nave controlada pelo jogador."""

    def __init__(self, imagem):
        super().__init__()
        self.image = imagem
        self.rect = self.image.get_rect()
        self.rect.centerx = config.LARGURA // 2
        self.rect.bottom = config.ALTURA - 20
        self.vidas = config.VIDAS_INICIAIS
        self.ultimo_tiro = 0      # momento (ms) do ultimo disparo
        self.invencivel_ate = 0   # apos tomar dano fica piscando e imune

    def update(self):
        teclas = pygame.key.get_pressed()
        dx = dy = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            dx -= config.VEL_JOGADOR
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            dx += config.VEL_JOGADOR
        if teclas[pygame.K_UP] or teclas[pygame.K_w]:
            dy -= config.VEL_JOGADOR
        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]:
            dy += config.VEL_JOGADOR

        self.rect.x += dx
        self.rect.y += dy
        # prende a nave dentro da tela
        self.rect.clamp_ip(pygame.Rect(0, 0, config.LARGURA, config.ALTURA))

    def pode_atirar(self, agora):
        return agora - self.ultimo_tiro >= config.COOLDOWN_TIRO

    def atirar(self, agora, imagem_tiro, grupo_tiros, grupo_geral):
        """Cria um tiro saindo da ponta da nave, respeitando o cooldown."""
        if not self.pode_atirar(agora):
            return None
        self.ultimo_tiro = agora
        tiro = Tiro(self.rect.centerx, self.rect.top,
                    config.VEL_TIRO_JOGADOR, imagem_tiro, do_jogador=True)
        grupo_tiros.add(tiro)
        grupo_geral.add(tiro)
        return tiro

    def esta_invencivel(self, agora):
        return agora < self.invencivel_ate

    def levar_dano(self, agora):
        self.vidas -= 1
        self.invencivel_ate = agora + 1500  # 1,5s de imunidade


class Inimigo(pygame.sprite.Sprite):
    """Nave inimiga que desce balancando de um lado pro outro."""

    def __init__(self, imagem, velocidade):
        super().__init__()
        self.image = imagem
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(0, config.LARGURA - self.rect.width)
        self.rect.y = random.randint(-120, -40)
        self.vel_y = velocidade
        # balanco horizontal (movimento de senoide feito na unha)
        self.base_x = float(self.rect.x)
        self.amplitude = random.randint(20, 70)
        self.fase = random.uniform(0, 6.28)
        self.giro = random.uniform(0.02, 0.05)

    def update(self):
        self.fase += self.giro
        self.rect.y += self.vel_y
        import math
        self.rect.x = int(self.base_x + math.sin(self.fase) * self.amplitude)
        # se passou da tela embaixo, o inimigo "escapou": some sem dar pontos
        if self.rect.top > config.ALTURA:
            self.kill()

    def tentar_atirar(self, imagem_tiro, grupo_tiros, grupo_geral):
        """Cada inimigo tem uma pequena chance, a cada frame, de atirar."""
        if random.random() < config.CHANCE_TIRO_INIMIGO:
            tiro = Tiro(self.rect.centerx, self.rect.bottom,
                        config.VEL_TIRO_INIMIGO, imagem_tiro, do_jogador=False)
            grupo_tiros.add(tiro)
            grupo_geral.add(tiro)


class Explosao(pygame.sprite.Sprite):
    """Animacao simples de explosao: circulos que crescem e somem.
    Desenho tudo na mao, sem precisar de imagem."""

    def __init__(self, centro, cor=(255, 170, 60)):
        super().__init__()
        self.centro = centro
        self.cor = cor
        self.raio = 4
        self.raio_max = 26
        self.image = pygame.Surface((self.raio_max * 2, self.raio_max * 2),
                                    pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=centro)
        self._desenhar()

    def _desenhar(self):
        self.image.fill((0, 0, 0, 0))
        c = self.raio_max
        pygame.draw.circle(self.image, self.cor, (c, c), self.raio)
        pygame.draw.circle(self.image, (255, 240, 200), (c, c),
                           max(1, self.raio - 6))

    def update(self):
        self.raio += 3
        if self.raio >= self.raio_max:
            self.kill()
        else:
            self._desenhar()
