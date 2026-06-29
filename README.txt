==============================================================================
  GUARDIAO ESTELAR  -  Demo de jogo 2D em Python
  Disciplina: Linguagem de Programacao Aplicada (2026)
==============================================================================

SOBRE O JOGO
------------
Shoot'em up espacial 2D. Voce controla a ultima nave de defesa: precisa
destruir as naves inimigas e alcancar a META de pontos para vencer. Se as
suas vidas acabarem, e game over.

  - Controle do jogador: mover a nave e atirar
  - Desafio: inimigos surgem cada vez mais rapido e atiram de volta
  - Condicao de VITORIA: alcancar 500 pontos
  - Condicao de DERROTA: perder as 3 vidas

CONTROLES (tambem aparecem no menu do jogo)
-------------------------------------------
  Setas ou W A S D  ->  mover a nave
  ESPACO            ->  atirar
  P                 ->  pausar / continuar
  ENTER             ->  iniciar / reiniciar
  ESC               ->  voltar ao menu / sair

COMO RODAR (pelo codigo Python)
-------------------------------
  1) Instalar o Python 3 (https://www.python.org)
  2) Instalar a biblioteca pygame:
         pip install pygame
  3) Rodar o jogo:
         python main.py

ESTRUTURA DO PROJETO
--------------------
  main.py            -> loop principal, estados de tela (menu/jogo/fim)
  entidades.py       -> classes: Jogador, Inimigo, Tiro, Explosao, Estrela
  config.py          -> constantes e funcao de caminho dos arquivos
  gerar_assets.py    -> script que cria as imagens e sons (ja foram gerados)
  assets/imagens/    -> nave.png, inimigo.png, tiro.png, tiro_inimigo.png, fundo.png
  assets/sons/       -> tiro.wav, explosao.wav, dano.wav, vitoria.wav, gameover.wav

  Obs.: todos os arquivos sao carregados por CAMINHO RELATIVO (ver a funcao
  caminho_recurso em config.py), entao o jogo funciona em qualquer maquina,
  sem depender da letra do disco (C:, D: ...).

COMO GERAR O EXECUTAVEL PARA WINDOWS (.exe)
-------------------------------------------
  No Windows, com o projeto aberto na pasta:

  1) Instalar o PyInstaller:
         pip install pyinstaller

  2A) OPCAO RECOMENDADA - tudo dentro de um unico .exe (assets embutidos):
         pyinstaller --onefile --windowed --add-data "assets;assets" main.py
      O executavel sai em:  dist\main.exe
      (no Windows o separador do --add-data e PONTO E VIRGULA ";")

  2B) OPCAO ALTERNATIVA - exe + pasta assets ao lado (como diz a Dica 2):
         pyinstaller --onefile --windowed main.py
      Depois copie a pasta "assets" para dentro de "dist", ao lado do
      main.exe, mantendo a mesma hierarquia do projeto.

  O codigo ja trata os dois casos automaticamente.

  Dica: se o .exe der erro ao abrir, rode ele pelo CMD para ver a mensagem.

==============================================================================
