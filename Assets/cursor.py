import pygame
import os

# Caminho padrão do cursor
CURSOR_DEFAULT = os.path.join("Assets", "temp_cursor.png")

def activecursor(custom=CURSOR_DEFAULT, size=(32, 32)):
    """
    Ativa um cursor personalizado.
    custom → caminho do SVG/PNG
    size → (largura, altura)
    """

    # Converte SVG para PNG se necessário
    ext = os.path.splitext(custom)[1].lower()

    if ext == ".svg":
        import cairosvg
        temp_png = "temp_cursor.png"
        cairosvg.svg2png(url=custom, write_to=temp_png)
        img_path = temp_png
    else:
        img_path = custom

    # Carrega a imagem
#    cursor_img = pygame.image.load(img_path).convert_alpha()

    # Redimensiona
#    cursor_img = pygame.transform.smoothscale(cursor_img, size)

    # Hotspot padrão no topo-esquerda (0,0)
#    hotspot = (0, 0)

    # Cria cursor do pygame
#    cursor_obj = pygame.cursors.Cursor(hotspot, cursor_img)

    # Aplica
#    pygame.mouse.set_cursor(cursor_obj)


# Exemplo caso rode diretamente
if __name__ == "__main__":
    pygame.init()
    win = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Cursor Custom Size")

    # Exemplo de uso com tamanho customizado
    activecursor(size=(32, 32))

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        win.fill((40, 40, 40))
        pygame.display.update()

    pygame.quit()
