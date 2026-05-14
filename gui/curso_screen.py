# gui/curso_screen.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, END, W, NO, YES
from database import get_all_cursos, add_curso, delete_curso

class CursoScreen(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # --- Frame de Título e Navegação ---
        header_frame = ttk.Frame(self, padding=(10, 10))
        header_frame.pack(fill=X, side=TOP)
        
        back_link_label = ttk.Label(
            header_frame, 
            text="🏠 Dashboard / Gerenciamento de Cursos", 
            font=("Arial", 22, "bold"), 
            bootstyle="primary", 
            cursor="hand2"
        )
        back_link_label.pack(side=LEFT)
        back_link_label.bind("<Button-1>", lambda e: self.go_back())

        # --- Frame de Entrada e Ação ---
        self.action_frame = ttk.Frame(self, padding=(10, 5))
        self.action_frame.pack(fill=X, side=TOP)
        
        # Elementos da action_frame (Criados mas não empacotados fora do on_show)
        self.lbl_novo_curso = ttk.Label(self.action_frame, text="Novo Curso:")
        self.curso_entry = ttk.Entry(self.action_frame, bootstyle=PRIMARY)
        self.add_button = ttk.Button(self.action_frame, text="Adicionar", command=self.add_new_curso, bootstyle=SUCCESS)
        self.delete_button = ttk.Button(self.action_frame, text="Excluir Selecionado", command=self.delete_selected, bootstyle=DANGER)
        
        # --- Tabela (Treeview) para Listar Cursos ---
        table_frame = ttk.Frame(self, padding=(10, 10))
        table_frame.pack(expand=True, fill=BOTH, side=TOP)
        
        columns = ('id', 'nome')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', bootstyle=PRIMARY)
        
        self.tree.heading('id', text='ID', anchor=W)
        self.tree.heading('nome', text='Nome do Curso', anchor=W)

        self.tree.column('id', width=60, stretch=NO)
        self.tree.column('nome', width=600, stretch=YES) 

        v_scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=v_scrollbar.set)
        v_scrollbar.pack(side=RIGHT, fill=Y)
        self.tree.pack(expand=True, fill=BOTH)

    def on_show(self):
        """
        Chamado ao exibir esta tela.
        Controla a visibilidade dos botões de CRUD para o User e carrega os dados.
        """
        self.refresh_curso_list() # Sempre carrega os dados
        role = self.controller.current_user_role
        
        # 1. ESQUECER (pack_forget) TODOS os elementos de CRUD/Entrada
        self.lbl_novo_curso.pack_forget()
        self.curso_entry.pack_forget()
        self.add_button.pack_forget()
        self.delete_button.pack_forget()
        
        # 2. Re-empacotar baseado na permissão (READ-ONLY vs. FULL CRUD)
        
        if role != "User":
            # Admin/Super Admin: Permite adicionar, editar e excluir.
            # ORDEM DE RE-EMPACOTAMENTO:
            self.lbl_novo_curso.pack(side=LEFT, padx=5)
            self.curso_entry.pack(side=LEFT, padx=5, fill=X, expand=True) 
            self.add_button.pack(side=LEFT, padx=5)
            self.delete_button.pack(side=RIGHT, padx=5)
            self.curso_entry.config(state="normal") # Edição permitida

        else:
            # User: READ-ONLY (Apenas a tabela de Treeview deve ser visível)
            self.curso_entry.config(state="readonly") # Entrada bloqueada
            # Nenhum botão de CRUD é re-empacotado, apenas a Treeview permanece.
            pass


    def go_back(self):
        self.controller.show_frame("MainScreen")

    def refresh_curso_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            cursos = get_all_cursos() 
            for curso in cursos:
                self.tree.insert('', END, values=(curso['id'], curso['nome']))
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível carregar a lista de cursos: {e}")

    def add_new_curso(self):
        role = self.controller.current_user_role
        if role == "User":
            messagebox.showwarning("Permissão Negada", "Seu nível de acesso não permite adicionar novos cursos.")
            return

        nome = self.curso_entry.get().strip()
        if not nome:
            messagebox.showwarning("Atenção", "O nome do curso não pode ser vazio.")
            return

        try:
            success, message = add_curso(nome)
            if success:
                messagebox.showinfo("Sucesso", message)
            else:
                messagebox.showerror("Erro", message)
            self.curso_entry.delete(0, END)
            self.refresh_curso_list()
        except Exception as e:
            messagebox.showerror("Erro", f"Ocorreu um erro: {e}")

    def delete_selected(self):
        role = self.controller.current_user_role
        if role == "User":
            messagebox.showwarning("Permissão Negada", "Seu nível de acesso não permite excluir cursos.")
            return
            
        try:
            selected_item = self.tree.selection()[0]
            curso_nome = self.tree.item(selected_item, 'values')[1] 
            
            if messagebox.askyesno("Confirmar Exclusão", f"Tem certeza que deseja excluir o curso '{curso_nome}'? \n(Alunos vinculados terão o campo curso zerado.)"):
                delete_curso(curso_nome)
                messagebox.showinfo("Sucesso", "Curso excluído com sucesso.")
                self.refresh_curso_list()
        except IndexError:
            messagebox.showwarning("Nenhuma Seleção", "Por favor, selecione um curso na tabela.")
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível excluir o curso: {e}")