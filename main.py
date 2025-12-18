import os
import json
import pygame
import tkinter as tk
from tkinter import messagebox
import loading
import cursor
import game




pygame.init()
cursor.activecursor()




CONFIG_FILE = "config.json"

def criar_config():
    config_data = {"level": 5}
    with open(CONFIG_FILE, "w") as f:
        json.dump(config_data, f, indent=4)
    print("config.json criado com level 5")
    return config_data

def carregar_config():
    if not os.path.exists(CONFIG_FILE):
        return criar_config()
    else:
        try:
            with open(CONFIG_FILE, "r") as f:
                config_data = json.load(f)

            if "level" not in config_data or not isinstance(config_data["level"], int):
                raise ValueError("Config inválido")
            return config_data
        except Exception as e:

            root = tk.Tk()
            root.withdraw()
            with open(CONFIG_FILE, "r") as f:
                content = f.read()
            messagebox.showerror("Erro", f"Download cumpretadghro\n\nConteúdo atual do config.json:\n{content}")
            exit()

config = carregar_config()




def start_game():
    game.run_game()




loading.Loadingscreen(callback=start_game, duracao=90)
