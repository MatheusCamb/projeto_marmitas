# gui/user_form.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, END, NO, YES
from database import add_user, update_user, get_user_by_id, ROLES

class UserForm(ttk.Toplevel):
    def __init__(self, parent, user_id=None):
        super().__init__(parent)
        
        self.parent = parent
        self.user_id = user_id
        
        if self.user_id:
            self.title("Editar Usuário")
        else:
            self.title("Adicionar Novo Usuário")
            
        width, height = 500, 400
        self.geometry(f"{width}x{height}")
        self.center_window(width, height)
        
        self.transient(parent)
        self.grab_set()

        form_frame = ttk.Frame(self, padding=15)
        form_frame.pack(expand=True, fill=BOTH)
        form_frame.grid_columnconfigure(1, weight=1) 
        
        row_counter = 0

        # Campo NOME COMPLETO (NOVO)
        ttk.Label(form_frame, text="Nome Completo:").grid(row=row_counter, column=0, padx=5, pady=8, sticky="w")
        self.nome_completo_entry = ttk.Entry(form_frame, bootstyle=PRIMARY)
        self.nome_completo_entry.grid(row=row_counter, column=1, padx=5, pady=8, sticky="ew")
        row_counter += 1
        
        # Campo Login (Username)
        ttk.Label(form_frame, text="Login (Usuário):").grid(row=row_counter, column=0, padx=5, pady=8, sticky="w")
        self.username_entry = ttk.Entry(form_frame, bootstyle=PRIMARY)
        self.username_entry.grid(row=row_counter, column=1, padx=5, pady=8, sticky="ew")
        row_counter += 1

        # Campo Senha
        ttk.Label(form_frame, text="Senha:").grid(row=row_counter, column=0, padx=5, pady=8, sticky="w")
        self.password_entry = ttk.Entry(form_frame, show="*", bootstyle=PRIMARY)
        self.password_entry.grid(row=row_counter, column=1, padx=5, pady=8, sticky="ew")
        row_counter += 1
        
        # Campo CONFIRMAÇÃO DE SENHA (NOVO)
        ttk.Label(form_frame, text="Confirme a Senha:").grid(row=row_counter, column=0, padx=5, pady=8, sticky="w")
        self.confirm_password_entry = ttk.Entry(form_frame, show="*", bootstyle=PRIMARY)
        self.confirm_password_entry.grid(row=row_counter, column=1, padx=5, pady=8, sticky="ew")
        row_counter += 1

        # Campo Nível de Acesso (Role)
        ttk.Label(form_frame, text="Nível de Acesso:").grid(row=row_counter, column=0, padx=5, pady=8, sticky="w")
        self.role_var = ttk.StringVar()
        self.role_combo = ttk.Combobox(
            form_frame, textvariable=self.role_var, values=ROLES, state="readonly", bootstyle=PRIMARY
        )
        self.role_combo.grid(row=row_counter, column=1, padx=5, pady=8, sticky="ew")
        self.role_var.set(ROLES[-1]) # Padrão para 'User'
        row_counter += 1
            
        # Botão Salvar
        save_button = ttk.Button(
            form_frame, 
            text="Salvar", 
            command=self.save_user, 
            bootstyle=SUCCESS,
            width=15
        )
        save_button.grid(row=row_counter, column=0, columnspan=2, pady=20)

        # Configurações para modo edição
        if self.user_id:
            self.load_user_data()
            # Se edição, configura o placeholder da senha
            self.password_entry.insert(0, "Deixe em branco para manter a senha atual")
            self.password_entry.config(show="", foreground='gray')
            self.password_entry.bind('<FocusIn>', self.clear_password_placeholder)
            self.password_entry.bind('<FocusOut>', self.add_password_placeholder)
            # Confirmação de senha deve ser limpa
            self.confirm_password_entry.delete(0, END)

    def center_window(self, width, height):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width / 2) - (width / 2)
        y = (screen_height / 2) - (height / 2)
        self.geometry(f'{width}x{height}+{int(x)}+{int(y)}')

    def clear_password_placeholder(self, event):
        if self.password_entry.get() == "Deixe em branco para manter a senha atual":
            self.password_entry.delete(0, END)
            self.password_entry.config(show="*", foreground='black')
            self.confirm_password_entry.delete(0, END)

    def add_password_placeholder(self, event):
        if not self.password_entry.get() and self.user_id:
            self.password_entry.insert(0, "Deixe em branco para manter a senha atual")
            self.password_entry.config(show="", foreground='gray')
            self.confirm_password_entry.delete(0, END) # Limpa a confirmação se a senha não será alterada

    def load_user_data(self):
        """Busca os dados do usuário no DB e preenche os campos."""
        try:
            user = get_user_by_id(self.user_id)
            if user:
                self.nome_completo_entry.insert(0, user['nome_completo'] or "")
                self.username_entry.insert(0, user['username'])
                self.role_var.set(user['role'])
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível carregar dados do usuário: {e}", parent=self)

    def save_user(self):
        nome_completo = self.nome_completo_entry.get().strip()
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        role = self.role_combo.get()

        is_password_placeholder = self.user_id and password == "Deixe em branco para manter a senha atual"
        
        if not nome_completo or not username or not role:
            messagebox.showwarning("Campos Obrigatórios", "Nome Completo, Login e Nível de Acesso são obrigatórios.", parent=self)
            return

        # Validação de Senha (Nova ou Alteração)
        if not is_password_placeholder:
            if not password or not confirm_password:
                messagebox.showwarning("Campos Obrigatórios", "A Senha e a Confirmação são obrigatórias.", parent=self)
                return
            if password != confirm_password:
                messagebox.showwarning("Erro de Senha", "A Senha e a Confirmação não coincidem.", parent=self)
                return
        
        try:
            if self.user_id:
                # MODO UPDATE: Passa a senha apenas se não for o placeholder
                pwd_to_save = password if not is_password_placeholder else None 
                update_user(self.user_id, nome_completo, username, pwd_to_save, role)
                messagebox.showinfo("Sucesso", f"Usuário {username} atualizado com sucesso!", parent=self)
            else:
                # MODO CREATE
                add_user(nome_completo, username, password, role)
                messagebox.showinfo("Sucesso", f"Usuário {username} cadastrado com sucesso!", parent=self)
            
            self.parent.refresh_user_list()
            self.destroy() 

        except ValueError as e:
            messagebox.showerror("Erro ao Salvar", str(e), parent=self)
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro inesperado: {e}", parent=self)