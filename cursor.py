import pygame
import os


CURSOR_DEFAULT = os.path.join("Assets", "temp_cursor.png")

def activecursor(custom=CURSOR_DEFAULT, size=(32, 32)):
    """
    Ativa um cursor personalizado.
    custom → caminho do SVG/PNG
    size → (largura, altura)
    """


    ext = os.path.splitext(custom)[1].lower()

    if ext == ".svg":
        import cairosvg
        temp_png = "temp_cursor.png"
        cairosvg.svg2png(url=custom, write_to=temp_png)
        img_path = temp_png
    else:
        img_path = custom


















if __name__ == "__main__":
    pygame.init()
    win = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("Cursor Custom Size")


    activecursor(size=(32, 32))

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        win.fill((40, 40, 40))
        pygame.display.update()

    pygame.quit()
