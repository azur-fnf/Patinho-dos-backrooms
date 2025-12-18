import os
import sys
import json
import random
import pygame
import tkinter as tk
from tkinter import messagebox
import xml.etree.ElementTree as ET
from collections import deque


JANELA = (1280, 720)
CELL = 80



GRID_COLS = 500
GRID_ROWS = 500

DOOR_RECT = pygame.Rect(0, 0, 120, 180)
CODE_CORRETO = "5314"
TARGET_CONFIG = {"level": 8}

CONFIG_FILE = "config.json"


PATO_IMG = "Assets/Personagem/Patohh.png"
PATO_XML = "Assets/Personagem/Patohh.xml"
CEN_IMG = "Assets/Cenario/texture.png"
CEN_XML = "Assets/Cenario/texture.xml"


def criar_config():
    data = {"level": 5}
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)
    return data

def carregar_config():
    if not os.path.exists(CONFIG_FILE):
        return criar_config()
    try:
        with open(CONFIG_FILE,"r",encoding="utf-8") as f:
            return json.load(f)
    except:
        root=tk.Tk(); root.withdraw()

        try:
            with open(CONFIG_FILE,"r",encoding="utf-8") as f:
                c=f.read()
        except:
            c = "Não foi possível ler o arquivo de configuração."
        messagebox.showerror("Erro", f"Config inválido:\n{c}")
        sys.exit()


try:
    config = carregar_config()
except SystemExit:
    sys.exit()


def load_frames(xml_file, image_file, scale=1.0):

    if not os.path.exists(image_file) or not os.path.exists(xml_file):
        root=tk.Tk(); root.withdraw()
        messagebox.showerror("Erro de Arquivo", f"Um ou mais arquivos de asset não foram encontrados:\n- {image_file}\n- {xml_file}")
        sys.exit()

    img = pygame.image.load(image_file).convert_alpha()
    tree = ET.parse(xml_file)
    root = tree.getroot()
    frames={}
    for sub in root.findall("SubTexture"):
        name=sub.get("name")
        x,y,w,h = map(int, (sub.get("x"),sub.get("y"),sub.get("width"),sub.get("height")))
        frame = img.subsurface((x,y,w,h))

        frame = frame.convert_alpha()
        frame = pygame.transform.smoothscale(frame,(int(w*scale), int(h*scale)))
        frames[name] = frame
    return frames

def generate_backrooms(seed, cols, rows, room_chance=0.12):
    random.seed(seed)
    grid=[[0 for _ in range(cols)] for _ in range(rows)]

    def carve(sr, sc):
        stack=[(sr,sc)]
        grid[sr][sc]=1
        while stack:
            r,c=stack[-1]
            dirs=[(0,2),(0,-2),(2,0),(-2,0)]
            random.shuffle(dirs)
            carved=False
            for dr,dc in dirs:
                nr,nc=r+dr, c+dc
                if 0<=nr<rows and 0<=nc<cols and grid[nr][nc]==0:
                    grid[r+dr//2][c+dc//2]=1
                    grid[nr][nc]=1
                    stack.append((nr,nc))
                    carved=True
                    break
            if not carved:
                stack.pop()


    carve_attempts = max(1, min(rows//10, cols//10))
    for _ in range(carve_attempts):
        carve(random.randrange(1,rows,2), random.randrange(1,cols,2))


    attempts=int(rows*cols*room_chance)
    for _ in range(attempts):
        rw,rh=random.randint(2,5), random.randint(2,5)
        rr,rc=random.randint(1,rows-rh-1), random.randint(1,cols-rw-1)

        if rr+rh < rows and rc+rw < cols:
            for r in range(rr, rr+rh):
                for c in range(rc, rc+rw):
                    grid[r][c]=1

    return grid

def ensure_main_room(grid, center_r, center_c):
    """Cria a sala principal onde fica a porta."""

    start_r = max(0, center_r - 4)
    end_r = min(GRID_ROWS, center_r + 5)
    start_c = max(0, center_c - 4)
    end_c = min(GRID_COLS, center_c + 5)

    for r in range(start_r, end_r):
        for c in range(start_c, end_c):
            grid[r][c] = 1

def grid_to_rects(grid):


    floor=[]
    walls=[]
    secrets=[]

    for r,row in enumerate(grid):
        for c,val in enumerate(row):
            x,y=c*CELL, r*CELL
            rect = pygame.Rect(x,y,CELL,CELL)
            if val==1:
                floor.append(rect)
                if random.random() <= 0.0005:
                    secrets.append((x,y))
            else:
                walls.append(rect)

    return floor, walls, secrets

def find_spawn(floors):
    midx = GRID_COLS*CELL//2
    midy = GRID_ROWS*CELL//2

    if not floors:
        return 0, 0
    sorted_tiles = sorted(floors, key=lambda r: abs(r.centerx-midx)+abs(r.centery-midy))
    r = sorted_tiles[0]
    return r.x+8, r.y+8


def run_game():

    root_tk = tk.Tk()
    root_tk.withdraw()

    pygame.init()
    try:
        WIN = pygame.display.set_mode(JANELA)
    except pygame.error as e:
        messagebox.showerror("Erro Pygame", f"Não foi possível iniciar o modo de vídeo: {e}")
        sys.exit()


    CLOCK = pygame.time.Clock()
    FPS=60

    try:

        duck = load_frames(PATO_XML, PATO_IMG, 0.25)
        cen = load_frames(CEN_XML, CEN_IMG)
    except SystemExit:
        pygame.quit()
        sys.exit()


    if not duck or "Idle0000" not in duck or not cen or "chao0000" not in cen:
        messagebox.showerror("Erro de Asset", "Os frames de Pato ou Cenario não foram carregados corretamente. Verifique os arquivos XML e PNG.")
        pygame.quit()
        sys.exit()


    idle=[duck["Idle0000"]]
    walk=[duck["Walking0000"], duck["Walking0001"], duck["Walking0002"]]


    tile = pygame.transform.smoothscale(cen["chao0000"], (CELL,CELL)).convert()

    font = pygame.font.SysFont("Arial",32)
    font_small = pygame.font.SysFont("Arial", 18)



    BACKROOM_SEED = config.get("level", 5)
    random.seed(BACKROOM_SEED)

    grid = generate_backrooms(BACKROOM_SEED, GRID_COLS, GRID_ROWS)

    center_r = GRID_ROWS//2
    center_c = GRID_COLS//2

    ensure_main_room(grid, center_r, center_c)


    DOOR_RECT.x = center_c*CELL - 60
    DOOR_RECT.y = center_r*CELL - 20

    floors, walls, secrets = grid_to_rects(grid)

    player_x, player_y = find_spawn(floors)
    speed=4
    flip=False


    monster_start_x = (center_c + 10) * CELL
    monster_start_y = (center_r + 10) * CELL
    monster = pygame.Rect(monster_start_x, monster_start_y, 80, 200)
    monster_speed=3.2
    monster_touch=0

    health=100
    max_health=100
    recovery=15
    damage_rate = 50

    digitando=False
    entrada=""

    anim_i=0
    anim_t=0
    anim_spd=0.18

    camera_x=0
    camera_y=0



    def draw_code():
        """Desenha a tela de entrada de código."""


        t1=font.render("Digite o código de 4 dígitos:", True,(255,255,255))
        WIN.blit(t1,(JANELA[0]//2-t1.get_width()//2,200))
        c=font.render(entrada + ("_" if pygame.time.get_ticks()%700<350 else ""), True,(255,255,0))
        WIN.blit(c,(JANELA[0]//2-c.get_width()//2,260))

        hint = font_small.render("Pressione ESC para cancelar.", True, (150, 150, 150))
        WIN.blit(hint, (JANELA[0]//2 - hint.get_width()//2, 330))


    def draw_game_scene():
        """Desenha apenas o que está visível na tela (Frustum Culling)."""
        WIN.fill((0,0,0))



        view_rect = pygame.Rect(camera_x - CELL, camera_y - CELL, JANELA[0] + CELL*2, JANELA[1] + CELL*2)


        for f in floors:
            if view_rect.colliderect(f):

                WIN.blit(tile, (f.x - camera_x, f.y - camera_y))


        for (sx, sy) in secrets:
            secret_rect = pygame.Rect(sx, sy, CELL, CELL)
            if view_rect.colliderect(secret_rect):
                txt = font_small.render(CODE_CORRETO, True, (60, 60, 60))
                WIN.blit(txt, (sx - camera_x + 10, sy - camera_y + 10))


        for w in walls:
            if view_rect.colliderect(w):

                r = pygame.Rect(w.x-camera_x, w.y-camera_y, w.width, w.height)


                pygame.draw.rect(WIN, (210,205,170), (r.x+3, r.y+3, r.width-6, r.height-6))
                pygame.draw.rect(WIN, (150,140,120), r, 3)


        door_r = pygame.Rect(DOOR_RECT.x - camera_x, DOOR_RECT.y - camera_y,
                             DOOR_RECT.width, DOOR_RECT.height)
        pygame.draw.rect(WIN, (60, 60, 60), door_r)
        pygame.draw.rect(WIN, (140, 140, 140), door_r, 6)


        if pato_rect.colliderect(DOOR_RECT):
            action_text = font_small.render("[Pressione E para Interagir]", True, (255, 255, 255))
            WIN.blit(action_text, (door_r.centerx - action_text.get_width()//2, door_r.y - 30))


        WIN.blit(frame, (player_x - camera_x, player_y - camera_y))


        monster_r = pygame.Rect(monster.x - camera_x, monster.y - camera_y, monster.width, monster.height)
        pygame.draw.rect(WIN, (200, 50, 50), monster_r)



        pygame.draw.rect(WIN, (100, 100, 100), (10, 10, 200, 20), 0, 3)
        pygame.draw.rect(WIN, (200, 0, 0), (10, 10, 200 * health / max_health, 20), 0, 3)

        health_text = font_small.render(f"Nível {config.get('level', 5)} | HP: {int(health)}", True, (255, 255, 255))
        WIN.blit(health_text, (220, 10))




    running=True
    while running:
        dt = CLOCK.tick(FPS)/1000


        events = pygame.event.get()
        keys = pygame.key.get_pressed()
        keydowns=[e for e in events if e.type==pygame.KEYDOWN]

        for e in events:
            if e.type==pygame.QUIT:
                running=False


        if digitando:
            WIN.fill((0,0,0))
            for e in keydowns:
                if e.key==pygame.K_ESCAPE:
                    digitando=False; entrada=""
                elif e.key==pygame.K_RETURN:
                    if entrada==CODE_CORRETO:

                        new_level = config.get("level", 5) + 1
                        with open(CONFIG_FILE,"w",encoding="utf-8") as f:
                            json.dump({"level": new_level}, f, indent=4)
                        pygame.quit(); sys.exit()
                    else:

                        messagebox.showinfo("Erro", "Código Incorreto! Tente Novamente.")
                        entrada=""
                elif e.key==pygame.K_BACKSPACE:
                    entrada=entrada[:-1]
                else:
                    if e.unicode and e.unicode.isdigit():
                        if len(entrada) < 4:
                            entrada += e.unicode
            draw_code()
            pygame.display.update()
            continue


        moving=False
        ox,oy=player_x,player_y

        if keys[pygame.K_w]: player_y-=speed; moving=True
        if keys[pygame.K_s]: player_y+=speed; moving=True
        if keys[pygame.K_a]: player_x-=speed; flip=True; moving=True
        if keys[pygame.K_d]: player_x+=speed; flip=False; moving=True


        frame=walk[0]
        pato_rect = frame.get_rect(topleft=(player_x,player_y))


        blocked=False
        for w in walls:
            if pato_rect.colliderect(w):
                blocked=True
                break
        if blocked:
            player_x, player_y = ox, oy
            pato_rect.topleft = (player_x, player_y)


        dx = player_x - monster.x
        dy = player_y - monster.y
        dist=max(1,(dx*dx+dy*dy)**0.5)


        monster.x += int(monster_speed*dx/dist)
        monster.y += int(monster_speed*dy/dist)


        if pato_rect.colliderect(monster):
            monster_touch += dt

            health -= damage_rate * dt
            if health <= 0:
                messagebox.showerror("Game Over", f"Você foi pego! Tempo de contato: {monster_touch:.2f}s")
                pygame.quit(); sys.exit()
        else:
            monster_touch=0

            health=min(max_health, health + recovery*dt)


        if pato_rect.colliderect(DOOR_RECT):
            if any(e.key==pygame.K_e for e in keydowns):
                digitando=True
                entrada=""


        if moving:
            anim_t+=anim_spd
            if anim_t>=1:
                anim_t=0
                anim_i=(anim_i+1)%len(walk)
            frame=walk[anim_i]
        else:
            frame=idle[0]

        if flip:
            frame=pygame.transform.flip(frame,True,False)


        camera_x = player_x - JANELA[0]//2
        camera_y = player_y - JANELA[1]//2


        draw_game_scene()

        pygame.display.update()

    pygame.quit()
    sys.exit()
