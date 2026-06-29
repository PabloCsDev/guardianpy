"""
==============================================================================
  GUARDIAO ESTELAR  -  um shoot'em up 2D feito em Python com a biblioteca
  pygame.

  Disciplina: Linguagem de Programacao Aplicada (2026)

  OBJETIVO DO JOGO:
    Voce pilota a ultima nave de defesa. Destrua as naves inimigas e alcance
    a pontuacao da meta para vencer. Se perder todas as vidas, e game over.

  CONTROLES:
    Setas ou W A S D ... mover a nave
    Espaco ............. atirar
    P .................. pausar / continuar
    Enter .............. iniciar / reiniciar
    ESC ................ voltar ao menu / sair

  ESTRUTURA DO CODIGO:
    config.py     -> constantes e caminhos dos arquivos
    entidades.py  -> classes (Jogador, Inimigo, Tiro, Explosao, Estrela)
    main.py       -> este arquivo: o loop principal e os estados de tela
==============================================================================
"""

import random

import pygame

import config
from entidades import Jogador, Inimigo, Tiro, Explosao, Estrela

# Estados possiveis da tela. Uso strings simples pra ficar legivel.
MENU = "menu"
JOGANDO = "jogando"
PAUSADO = "pausado"
VITORIA = "vitoria"
DERROTA = "derrota"


class Jogo:
    def __init__(self):
        pygame.init()
        # tenta iniciar o som; se a maquina nao tiver audio, o jogo segue mudo
        try:
            pygame.mixer.init()
            self.tem_som = True
        except pygame.error:
            self.tem_som = False

        self.tela = pygame.display.set_mode((config.LARGURA, config.ALTURA))
        pygame.display.set_caption(config.TITULO)
        self.relogio = pygame.time.Clock()

        self._carregar_recursos()
        self._criar_fontes()

        # campo de estrelas do fundo
        self.estrelas = [Estrela() for _ in range(70)]

        self.recorde = 0
        self.estado = MENU
        self.rodando = True

    # ------------------------------------------------------------------
    # Carregamento de imagens e sons (sempre com caminho relativo)
    # ------------------------------------------------------------------
    def _carregar_recursos(self):
        def img(nome):
            caminho = config.caminho_recurso("assets/imagens/" + nome)
            return pygame.image.load(caminho).convert_alpha()

        self.img_fundo = pygame.image.load(
            config.caminho_recurso("assets/imagens/fundo.png")).convert()
        self.img_nave = img("nave.png")
        self.img_inimigo = img("inimigo.png")
        self.img_tiro = img("tiro.png")
        self.img_tiro_inimigo = img("tiro_inimigo.png")
        # icone de vida = a propria nave em tamanho menor
        self.img_vida = pygame.transform.smoothscale(self.img_nave, (24, 24))

        self.sons = {}
        if self.tem_som:
            for nome in ("tiro", "explosao", "dano", "vitoria", "gameover"):
                caminho = config.caminho_recurso("assets/sons/%s.wav" % nome)
                try:
                    self.sons[nome] = pygame.mixer.Sound(caminho)
                except pygame.error:
                    pass
            # deixo o tiro mais baixo pra nao cansar o ouvido
            if "tiro" in self.sons:
                self.sons["tiro"].set_volume(0.3)

    def tocar(self, nome):
        if self.tem_som and nome in self.sons:
            self.sons[nome].play()

    def _criar_fontes(self):
        # uso a fonte padrao do pygame pra nao depender de arquivo de fonte
        self.fonte_titulo = pygame.font.SysFont("consolas,arial", 64, bold=True)
        self.fonte_media = pygame.font.SysFont("consolas,arial", 30, bold=True)
        self.fonte_peq = pygame.font.SysFont("consolas,arial", 22)

    # ------------------------------------------------------------------
    # Preparar uma nova partida
    # ------------------------------------------------------------------
    def novo_jogo(self):
        self.todos = pygame.sprite.Group()
        self.inimigos = pygame.sprite.Group()
        self.tiros_jogador = pygame.sprite.Group()
        self.tiros_inimigos = pygame.sprite.Group()
        self.explosoes = pygame.sprite.Group()

        self.jogador = Jogador(self.img_nave)
        self.todos.add(self.jogador)

        self.pontos = 0
        self.ultimo_spawn = pygame.time.get_ticks()
        self.estado = JOGANDO

    def intervalo_spawn_atual(self):
        """A cada 100 pontos os inimigos surgem mais rapido (dificuldade)."""
        reducao = (self.pontos // 100) * 90
        return max(280, config.INTERVALO_SPAWN - reducao)

    # ==================================================================
    # LOOP PRINCIPAL
    # ==================================================================
    def executar(self):
        while self.rodando:
            self.relogio.tick(config.FPS)
            self._tratar_eventos()

            if self.estado == JOGANDO:
                self._atualizar_jogo()

            self._desenhar()
            pygame.display.flip()

        pygame.quit()

    # ------------------------------------------------------------------
    # Eventos (teclado e fechar janela)
    # ------------------------------------------------------------------
    def _tratar_eventos(self):
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False

            elif evento.type == pygame.KEYDOWN:
                if self.estado == MENU:
                    if evento.key == pygame.K_RETURN:
                        self.novo_jogo()
                    elif evento.key == pygame.K_ESCAPE:
                        self.rodando = False

                elif self.estado == JOGANDO:
                    if evento.key == pygame.K_p:
                        self.estado = PAUSADO
                    elif evento.key == pygame.K_ESCAPE:
                        self.estado = MENU

                elif self.estado == PAUSADO:
                    if evento.key in (pygame.K_p, pygame.K_RETURN):
                        self.estado = JOGANDO
                    elif evento.key == pygame.K_ESCAPE:
                        self.estado = MENU

                elif self.estado in (VITORIA, DERROTA):
                    if evento.key == pygame.K_RETURN:
                        self.novo_jogo()
                    elif evento.key == pygame.K_ESCAPE:
                        self.estado = MENU

    # ------------------------------------------------------------------
    # Atualizacao da logica durante a partida
    # ------------------------------------------------------------------
    def _atualizar_jogo(self):
        agora = pygame.time.get_ticks()

        # tiro continuo enquanto segura espaco (respeitando o cooldown)
        if pygame.key.get_pressed()[pygame.K_SPACE]:
            if self.jogador.atirar(agora, self.img_tiro,
                                   self.tiros_jogador, self.todos):
                self.tocar("tiro")

        # surgimento de novos inimigos
        if agora - self.ultimo_spawn >= self.intervalo_spawn_atual():
            self.ultimo_spawn = agora
            vel = random.uniform(config.VEL_INIMIGO_MIN, config.VEL_INIMIGO_MAX)
            inimigo = Inimigo(self.img_inimigo, vel)
            self.inimigos.add(inimigo)
            self.todos.add(inimigo)

        # inimigos podem atirar
        for inimigo in self.inimigos:
            inimigo.tentar_atirar(self.img_tiro_inimigo,
                                  self.tiros_inimigos, self.todos)

        # atualiza todos os sprites
        self.jogador.update()
        self.inimigos.update()
        self.tiros_jogador.update()
        self.tiros_inimigos.update()
        self.explosoes.update()
        for e in self.estrelas:
            e.atualizar()

        self._tratar_colisoes(agora)
        self._verificar_fim()

    def _tratar_colisoes(self, agora):
        # 1) tiro do jogador acerta inimigo
        atingidos = pygame.sprite.groupcollide(
            self.inimigos, self.tiros_jogador, True, True)
        for inimigo in atingidos:
            self.pontos += config.PONTOS_POR_INIMIGO
            exp = Explosao(inimigo.rect.center)
            self.explosoes.add(exp)
            self.todos.add(exp)
            self.tocar("explosao")

        # se o jogador esta imune (piscando), nao sofre dano
        if self.jogador.esta_invencivel(agora):
            return

        # 2) tiro inimigo acerta o jogador
        if pygame.sprite.spritecollide(self.jogador, self.tiros_inimigos, True):
            self._dano_no_jogador(agora)
            return

        # 3) inimigo bate de frente no jogador
        if pygame.sprite.spritecollide(self.jogador, self.inimigos, True):
            self._dano_no_jogador(agora)

    def _dano_no_jogador(self, agora):
        self.jogador.levar_dano(agora)
        exp = Explosao(self.jogador.rect.center, cor=(255, 90, 90))
        self.explosoes.add(exp)
        self.todos.add(exp)
        self.tocar("dano")

    def _verificar_fim(self):
        if self.pontos >= config.META_PONTOS:
            self.recorde = max(self.recorde, self.pontos)
            self.estado = VITORIA
            self.tocar("vitoria")
        elif self.jogador.vidas <= 0:
            self.recorde = max(self.recorde, self.pontos)
            self.estado = DERROTA
            self.tocar("gameover")

    # ==================================================================
    # DESENHO
    # ==================================================================
    def _texto(self, texto, fonte, cor, centro_x, y, sombra=True):
        if sombra:
            s = fonte.render(texto, True, config.PRETO)
            r = s.get_rect(center=(centro_x + 2, y + 2))
            self.tela.blit(s, r)
        img = fonte.render(texto, True, cor)
        rect = img.get_rect(center=(centro_x, y))
        self.tela.blit(img, rect)
        return rect

    def _desenhar_fundo(self):
        self.tela.blit(self.img_fundo, (0, 0))
        for e in self.estrelas:
            e.desenhar(self.tela)

    def _desenhar(self):
        self._desenhar_fundo()

        if self.estado == MENU:
            self._tela_menu()
        elif self.estado in (JOGANDO, PAUSADO):
            self.todos.draw(self.tela)
            self._desenhar_hud()
            if self.estado == PAUSADO:
                self._overlay_central("PAUSADO",
                                      "P ou ENTER para continuar", config.CIANO)
        elif self.estado == VITORIA:
            self.todos.draw(self.tela)
            self._desenhar_hud()
            self._tela_fim("VOCE VENCEU!", config.VERDE)
        elif self.estado == DERROTA:
            self.todos.draw(self.tela)
            self._desenhar_hud()
            self._tela_fim("GAME OVER", config.VERMELHO)

    def _desenhar_hud(self):
        cx = config.LARGURA // 2
        # pontuacao
        self._texto("Pontos: %d" % self.pontos, self.fonte_peq,
                    config.BRANCO, 90, 24, sombra=False)
        # vidas (desenho um iconezinho de nave por vida)
        for i in range(self.jogador.vidas):
            self.tela.blit(self.img_vida, (config.LARGURA - 40 - i * 30, 12))

        # barra de progresso ate a meta
        larg = 300
        x0 = cx - larg // 2
        frac = min(1.0, self.pontos / config.META_PONTOS)
        pygame.draw.rect(self.tela, config.CINZA, (x0, 18, larg, 14), 2,
                         border_radius=6)
        pygame.draw.rect(self.tela, config.AMARELO,
                         (x0 + 2, 20, int((larg - 4) * frac), 10),
                         border_radius=6)
        self._texto("META %d" % config.META_PONTOS, self.fonte_peq,
                    config.CINZA, cx, 46, sombra=False)

    def _overlay_central(self, titulo, sub, cor):
        veu = pygame.Surface((config.LARGURA, config.ALTURA), pygame.SRCALPHA)
        veu.fill((0, 0, 0, 130))
        self.tela.blit(veu, (0, 0))
        cx = config.LARGURA // 2
        self._texto(titulo, self.fonte_titulo, cor, cx, 250)
        self._texto(sub, self.fonte_media, config.BRANCO, cx, 330)

    def _tela_fim(self, titulo, cor):
        veu = pygame.Surface((config.LARGURA, config.ALTURA), pygame.SRCALPHA)
        veu.fill((0, 0, 0, 150))
        self.tela.blit(veu, (0, 0))
        cx = config.LARGURA // 2
        self._texto(titulo, self.fonte_titulo, cor, cx, 220)
        self._texto("Pontuacao: %d" % self.pontos, self.fonte_media,
                    config.BRANCO, cx, 300)
        self._texto("Recorde: %d" % self.recorde, self.fonte_peq,
                    config.AMARELO, cx, 345)
        self._texto("ENTER - jogar de novo     ESC - menu",
                    self.fonte_peq, config.CIANO, cx, 410)

    def _tela_menu(self):
        cx = config.LARGURA // 2
        self._texto("GUARDIAO", self.fonte_titulo, config.CIANO, cx, 110)
        self._texto("ESTELAR", self.fonte_titulo, config.ROXO, cx, 175)

        # caixa com os comandos (exigencia do trabalho: mostrar no menu)
        caixa = pygame.Rect(0, 0, 420, 200)
        caixa.center = (cx, 360)
        veu = pygame.Surface(caixa.size, pygame.SRCALPHA)
        veu.fill((20, 20, 40, 160))
        self.tela.blit(veu, caixa.topleft)
        pygame.draw.rect(self.tela, config.CIANO, caixa, 2, border_radius=10)

        self._texto("COMANDOS", self.fonte_media, config.AMARELO, cx, 290,
                    sombra=False)
        linhas = [
            "Setas / W A S D  -  Mover a nave",
            "ESPACO  -  Atirar",
            "P  -  Pausar",
            "ENTER  -  Iniciar      ESC  -  Sair",
        ]
        y = 330
        for ln in linhas:
            self._texto(ln, self.fonte_peq, config.BRANCO, cx, y, sombra=False)
            y += 32

        # texto piscando chamando pra iniciar
        if (pygame.time.get_ticks() // 500) % 2 == 0:
            self._texto("Pressione ENTER para comecar", self.fonte_media,
                        config.VERDE, cx, 500)
        self._texto("Destrua os inimigos e chegue a %d pontos!"
                    % config.META_PONTOS, self.fonte_peq, config.CINZA, cx, 555,
                    sombra=False)


if __name__ == "__main__":
    Jogo().executar()
