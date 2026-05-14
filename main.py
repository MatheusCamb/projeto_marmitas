# main.py
import sys
import os
import ttkbootstrap as ttk
from ttkbootstrap.constants import *

# --- Configuração de Path ---
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.append(PROJECT_ROOT)
# --- Fim da Configuração ---

from database import create_tables, load_theme, save_theme, get_user_role 

# Importa as classes das nossas telas
from gui.login_screen import LoginScreen
from gui.main_screen import MainScreen
from gui.student_screen import StudentScreen
from gui.imports_screen import ImportsScreen 
from gui.curso_screen import CursoScreen 
from gui.user_screen import UserScreen 

class App(ttk.Window): 
    def __init__(self):
        # 1. Carrega o tema salvo ou usa 'litera' como padrão
        self.light_theme = "litera"
        self.dark_theme = "darkly" 
        self.current_theme = load_theme() 
        self.current_user_role = None 
        self.logged_in_username = None 
        
        super().__init__(themename=self.current_theme) 
        
        self.title("Sistema de Gestão de Marmitas")
        self.state('zoomed') 

        container = ttk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        
        telas_para_gerenciar = {
            "LoginScreen": LoginScreen,
            "MainScreen": MainScreen,
            "StudentScreen": StudentScreen, 
            "ImportsScreen": ImportsScreen,
            "CursoScreen": CursoScreen, 
            "UserScreen": UserScreen,
        }

        for nome, F_class in telas_para_gerenciar.items():
            frame = F_class(container, self) 
            self.frames[nome] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("LoginScreen")

    def set_user_role(self, username):
        """Define o nível de acesso e salva o username logado."""
        self.logged_in_username = username 
        self.current_user_role = get_user_role(username)

    def toggle_theme(self):
        if self.current_theme == self.light_theme:
            self.current_theme = self.dark_theme
        else:
            self.current_theme = self.light_theme
            
        self.style.theme_use(self.current_theme)
        save_theme(self.current_theme) 

    def show_frame(self, frame_name):
        frame = self.frames[frame_name]
        if hasattr(frame, 'on_show'):
            frame.on_show()
        frame.tkraise()

if __name__ == "__main__":
    print("Inicializando banco de dados...")
    create_tables()
    
    print("Iniciando aplicação...")
    app = App()
    app.mainloop()