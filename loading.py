import pygame
import sys
import time
import random
import re

pygame.init()
pygame.mixer.init()


MUSIC_PATH = "Assets/Loading Screen/Music.mp3"
IMAGE_PATH = "Assets/Loading Screen/Image.png"


pygame.mixer.music.load(MUSIC_PATH)
pygame.mixer.music.set_volume(0.8)


LARGURA, ALTURA = 1280, 720
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Patinhu du bakiruns")
icone = pygame.image.load("icone.ico")
pygame.display.set_icon(icone)

fonte = pygame.font.SysFont("Arial", 24)


image = pygame.image.load(IMAGE_PATH).convert_alpha()
image_rect = image.get_rect(center=(LARGURA // 2, ALTURA // 2 - 40))


TEXTOS = [
    "Dica : Ao encontrar ######### Pegue o maximo de curvas para despistalas",
    "Dica : Eu vou te achar [censored]",
    "Dica : Carai eu so um easter egge seu sortudo do CARAMBA..\nescrevi errado de proposito"
]




def processar_texto_parcial(txt):
    """Divide o texto em partes, censurando apenas trechos proibidos."""
    partes = []
    i = 0

    while i < len(txt):


        if txt[i] == '#':
            start = i
            while i < len(txt) and txt[i] == '#':
                i += 1
            tamanho = i - start

            if tamanho >= 3:
                partes.append(("[CENSURADO]", (200, 0, 0)))
            else:
                partes.append((txt[start:i], (255, 255, 255)))
            continue


        if txt[i:i+10].lower() == "[censored]":
            partes.append(("[CENSURADO]", (200, 0, 0)))
            i += 10
            continue


        partes.append((txt[i], (255, 255, 255)))
        i += 1

    return partes




def Loadingscreen(callback=None, duracao=13):
    """
    Exibe a tela de loading.
    :param callback: função que será chamada ao finalizar o loading
    :param duracao: tempo total do loading em segundos (default 13)
    """
    pygame.mixer.music.play()
    inicio = time.time()

    texto_atual = random.choice(TEXTOS)
    troca_texto_tempo = inicio + 5

    while True:
        agora = time.time()
        decorrido = agora - inicio
        progresso = min(decorrido / duracao, 1)

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()


        tela.fill((0, 0, 0))


        tela.blit(image, image_rect)


        pygame.draw.rect(tela, (0, 0, 0), (0, ALTURA - 120, LARGURA, 120))


        if agora >= troca_texto_tempo:
            texto_atual = random.choice(TEXTOS)
            troca_texto_tempo = agora + 5




        partes = processar_texto_parcial(texto_atual)

        largura_total = sum(fonte.size(p)[0] for p, _ in partes)
        x = (LARGURA - largura_total) // 2

        for p, cor in partes:
            surf = fonte.render(p, True, cor)
            tela.blit(surf, (x, ALTURA - 80))
            x += surf.get_width()


        barra_largura = int(120 * progresso)
        pygame.draw.rect(tela, (255, 255, 255), (LARGURA - 140, ALTURA - 30, barra_largura, 10))

        pygame.display.update()

        if progresso >= 1:
            break

        pygame.time.delay(16)


    pygame.mixer.music.stop()


    if callback:
        callback()

