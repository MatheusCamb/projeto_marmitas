# gui/user_screen.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, W, END, NO, YES
from database import get_all_users, delete_user, ROLES
from .user_form import UserForm # Pop-up para Adicionar/Editar

class UserScreen(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # --- Frame de Título e Navegação ---
        header_frame = ttk.Frame(self, padding=(10, 10))
        header_frame.pack(fill=X, side=TOP)
        
        back_link_label = ttk.Label(
            header_frame, 
            text="🏠 Dashboard / Gerenciamento de Usuários", 
            font=("Arial", 22, "bold"), 
            bootstyle="primary", 
            cursor="hand2"
        )
        back_link_label.pack(side=LEFT)
        back_link_label.bind("<Button-1>", lambda e: self.go_back())
        
        # --- Frame de Botões de Ação ---
        action_frame = ttk.Frame(self, padding=(10, 5))
        action_frame.pack(fill=X, side=TOP)

        # Botões de Ação (Visibilidade controlada em on_show)
        self.add_button = ttk.Button(action_frame, text="Adicionar Novo Usuário", command=self.open_add_form, bootstyle=SUCCESS)
        self.add_button.pack(side=LEFT, padx=5)
        
        self.edit_button = ttk.Button(action_frame, text="Editar Selecionado", command=self.open_edit_form, bootstyle=INFO)
        self.edit_button.pack(side=LEFT, padx=5)

        self.delete_button = ttk.Button(action_frame, text="Excluir Selecionado", command=self.delete_selected, bootstyle=DANGER)
        self.delete_button.pack(side=LEFT, padx=5)
        
        self.refresh_button = ttk.Button(action_frame, text="Atualizar Lista", command=self.refresh_user_list, bootstyle=PRIMARY)
        self.refresh_button.pack(side=LEFT, padx=5) 

        # --- Tabela (Treeview) para Listar Usuários ---
        table_frame = ttk.Frame(self, padding=(10, 10))
        table_frame.pack(expand=True, fill=BOTH, side=TOP)
        
        # Colunas (NOVO: Inclui nome_completo)
        columns = ('id', 'nome_completo', 'username', 'role')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', bootstyle=PRIMARY)
        
        # Cabeçalhos
        self.tree.heading('id', text='ID', anchor=W)
        self.tree.heading('nome_completo', text='Nome Completo', anchor=W)
        self.tree.heading('username', text='Login (Usuário)', anchor=W)
        self.tree.heading('role', text='Nível de Acesso', anchor=W)

        # Largura das Colunas
        self.tree.column('id', width=50, stretch=NO)
        self.tree.column('nome_completo', width=300, stretch=YES) # Expansível
        self.tree.column('username', width=150, stretch=NO)
        self.tree.column('role', width=150, stretch=NO)

        # Barras de Rolagem
        v_scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=v_scrollbar.set)
        v_scrollbar.pack(side=RIGHT, fill=Y)
        
        self.tree.pack(expand=True, fill=BOTH)

    def on_show(self):
        """
        Chamado pelo 'main' sempre que esta tela é exibida.
        Controla a visibilidade dos botões.
        """
        self.refresh_user_list()
        role = self.controller.current_user_role
        
        # O User não pode adicionar, editar ou excluir.
        if role == "User":
            self.add_button.pack_forget()
            self.edit_button.pack_forget()
            self.delete_button.pack_forget()
            # O botão Atualizar Lista (self.refresh_button) deve permanecer.
        else:
            self.add_button.pack(side=LEFT, padx=5)
            self.edit_button.pack(side=LEFT, padx=5)
            self.delete_button.pack(side=LEFT, padx=5)

    def refresh_user_list(self):
        """Limpa a tabela e recarrega os dados do banco."""
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            users = get_all_users()
            for user in users:
                # NOVO: Pega nome_completo para a coluna 1
                values = (user['id'], user['nome_completo'], user['username'], user['role'])
                self.tree.insert('', END, values=values)
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível carregar a lista de usuários: {e}")

    def get_selected_user_id(self):
        """Helper para pegar o ID do usuário selecionado na tabela."""
        try:
            selected_item = self.tree.selection()[0]
            user_id = self.tree.item(selected_item, 'values')[0]
            return user_id
        except IndexError:
            messagebox.showwarning("Nenhuma Seleção", "Por favor, selecione um usuário na tabela.")
            return None

    def open_add_form(self):
        """Abre o formulário em modo 'Adicionar'."""
        UserForm(self) 

    def open_edit_form(self):
        """Abre o formulário em modo 'Editar' com o usuário selecionado."""
        user_id = self.get_selected_user_id()
        if user_id:
            UserForm(self, user_id=user_id)

    def delete_selected(self):
        """Deleta o usuário selecionado."""
        user_id = self.get_selected_user_id()
        if user_id:
            # Proteção contra exclusão do Super Admin
            if str(user_id) == '1' and self.controller.current_user_role == "Super Admin":
                messagebox.showwarning("Erro de Acesso", "O usuário Super Admin não pode ser excluído por ele mesmo.")
                return

            if messagebox.askyesno("Confirmar Exclusão", f"Tem certeza que deseja excluir o usuário ID {user_id}?"):
                try:
                    delete_user(user_id)
                    messagebox.showinfo("Sucesso", "Usuário excluído com sucesso.")
                    self.refresh_user_list() 
                except Exception as e:
                    messagebox.showerror("Erro", f"Não foi possível excluir o usuário: {e}")

    def go_back(self):
        """Volta para o Dashboard."""
        self.controller.show_frame("MainScreen")