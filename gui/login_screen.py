# gui/login_screen.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, END
from database import validate_login

class LoginScreen(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        
        self.controller = controller
        
        # Container centralizado
        frame_login = ttk.Frame(self, padding=20)
        frame_login.place(relx=0.5, rely=0.5, anchor=CENTER)

        ttk.Label(frame_login, text="Sistema de Marmitas", font=("Arial", 18, "bold"), bootstyle=PRIMARY).grid(row=0, column=0, columnspan=2, pady=(0, 20))

        ttk.Label(frame_login, text="Usuário:").grid(row=1, column=0, padx=5, pady=10, sticky="w")
        self.user_entry = ttk.Entry(frame_login, width=30, bootstyle=PRIMARY)
        self.user_entry.grid(row=1, column=1, padx=5, pady=10)

        ttk.Label(frame_login, text="Senha:").grid(row=2, column=0, padx=5, pady=10, sticky="w")
        self.pass_entry = ttk.Entry(frame_login, show="*", width=30, bootstyle=PRIMARY)
        self.pass_entry.grid(row=2, column=1, padx=5, pady=10)

        login_button = ttk.Button(frame_login, text="Login", command=self.attempt_login, bootstyle=SUCCESS, width=15)
        login_button.grid(row=3, column=0, columnspan=2, pady=20)

        self.pass_entry.bind("<Return>", self.attempt_login)
        self.user_entry.focus_set()

    def attempt_login(self, event=None):
        raw_username = self.user_entry.get()
        password = self.pass_entry.get()

        # Normaliza o username para evitar falhas por espaços ou caixa
        username = raw_username.strip().lower() 

        if validate_login(username, password):
            
            # Define o papel do usuário (Role) no controlador principal
            self.controller.set_user_role(username) 
            
            main_frame = self.controller.frames["MainScreen"]
            main_frame.update_dashboard_stats() 
            self.controller.show_frame("MainScreen")
            
            self.user_entry.delete(0, END)
            self.pass_entry.delete(0, END)
        else:
            messagebox.showerror("Erro de Login", "Usuário ou senha inválidos.")
            self.pass_entry.delete(0, END)