# gui/student_screen.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, W, END, NO, YES
from database import get_all_students, delete_student
from .student_form import StudentForm # O pop-up de formulário

class StudentScreen(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # --- Frame de Título e Navegação ---
        header_frame = ttk.Frame(self, padding=(10, 10))
        header_frame.pack(fill=X, side=TOP)
        
        back_link_label = ttk.Label(
            header_frame, 
            text="🏠 Dashboard / Gerenciamento de Alunos", 
            font=("Arial", 22, "bold"), 
            bootstyle="primary", 
            cursor="hand2"
        )
        back_link_label.pack(side=LEFT)
        back_link_label.bind("<Button-1>", lambda e: self.go_back())
        
        # --- Frame de Botões de Ação ---
        self.action_frame = ttk.Frame(self, padding=(10, 5))
        self.action_frame.pack(fill=X, side=TOP)

        # Botões de Ação (Apenas definidos, o on_show controla a visibilidade)
        self.add_button = ttk.Button(self.action_frame, text="Adicionar Novo Aluno", command=self.open_add_form, bootstyle=SUCCESS)
        self.edit_button = ttk.Button(self.action_frame, text="Editar Aluno Selecionado", command=self.open_edit_form, bootstyle=INFO)
        self.delete_button = ttk.Button(self.action_frame, text="Excluir Aluno", command=self.delete_selected, bootstyle=DANGER)
        self.refresh_button = ttk.Button(self.action_frame, text="Atualizar Lista", command=self.refresh_student_list, bootstyle=PRIMARY)
        
        # --- Tabela (Treeview) ---
        table_frame = ttk.Frame(self, padding=(10, 10))
        table_frame.pack(expand=True, fill=BOTH)

        columns = ('id', 'nome', 'matricula', 'email', 'curso', 'ano_entrada', 'edital', 'rfid_tag')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', bootstyle=PRIMARY)
        
        # ... (Configurações de Treeview)
        self.tree.heading('id', text='ID', anchor=W)
        self.tree.heading('nome', text='Nome', anchor=W)
        self.tree.heading('matricula', text='Matrícula', anchor=W)
        self.tree.heading('email', text='Email', anchor=W)
        self.tree.heading('curso', text='Curso', anchor=W)
        self.tree.heading('ano_entrada', text='Ano Entrada', anchor=W)
        self.tree.heading('edital', text='Edital', anchor=W)
        self.tree.heading('rfid_tag', text='RFID', anchor=W)

        self.tree.column('id', width=50, stretch=NO)
        self.tree.column('nome', width=250, stretch=YES) 
        self.tree.column('matricula', width=100, stretch=NO)
        self.tree.column('email', width=200, stretch=YES) 
        self.tree.column('curso', width=100, stretch=NO)
        self.tree.column('ano_entrada', width=100, stretch=NO) 
        self.tree.column('edital', width=80, stretch=NO)
        self.tree.column('rfid_tag', width=100, stretch=NO)

        v_scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=v_scrollbar.set)
        v_scrollbar.pack(side=RIGHT, fill=Y)
        self.tree.pack(expand=True, fill=BOTH)
        
        self.tree.bind("<Double-1>", lambda e: self.open_edit_form())


    def on_show(self):
        """
        Chamado ao exibir esta tela.
        Controla a visibilidade dos botões de CRUD para o User e garante que a lista seja carregada.
        """
        self.refresh_student_list() # Sempre carrega os dados
        role = self.controller.current_user_role

        # 1. ESQUECER (pack_forget) TODOS os botões para limpar o layout.
        self.add_button.pack_forget()
        self.edit_button.pack_forget()
        self.delete_button.pack_forget()
        self.refresh_button.pack_forget() # Esquece até o Atualizar para garantir a ordem

        # 2. RE-EMPACOTAR (pack) na ordem desejada
        
        # Botão Atualizar (Sempre deve ser o último à direita, por isso o pack_forget acima)
        self.refresh_button.pack(side=RIGHT, padx=5)
        
        if role != "User":
            # Admin/Super Admin: Exibe todos os botões de CRUD antes do Atualizar.
            # Empacotamos da direita para a esquerda para que fiquem alinhados à esquerda do frame,
            # mas mantendo a ordem lógica ADD -> EDIT -> DELETE.
            
            # Pack DELETE
            self.delete_button.pack(side=LEFT, padx=5)
            # Pack EDIT
            self.edit_button.pack(side=LEFT, padx=5)
            # Pack ADD
            self.add_button.pack(side=LEFT, padx=5)
            
        # Se for User, apenas o Refresh (packed no início do if/else) aparece à direita.

    def go_back(self):
        self.controller.show_frame("MainScreen")

    def refresh_student_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            students = get_all_students()
            for student in students:
                values = (
                    student['id'],
                    student['nome'],
                    student['matricula'],
                    student['email'],
                    student['curso'] or '',
                    student['ano_entrada'] or '',
                    student['edital'] or '',
                    student['rfid_tag'] or ''
                )
                self.tree.insert('', END, values=values)
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível carregar a lista de alunos: {e}")

    def get_selected_student_id(self):
        try:
            selected_item = self.tree.selection()[0]
            student_id = self.tree.item(selected_item, 'values')[0] 
            return student_id
        except IndexError:
            messagebox.showwarning("Nenhuma Seleção", "Por favor, selecione um aluno na tabela primeiro.")
            return None

    def open_add_form(self):
        StudentForm(self) 

    def open_edit_form(self):
        student_id = self.get_selected_student_id()
        if student_id:
            StudentForm(self, student_id=student_id)

    def delete_selected(self):
        student_id = self.get_selected_student_id()
        if student_id:
            if messagebox.askyesno("Confirmar Exclusão", f"Tem certeza que deseja excluir o aluno ID {student_id}? \n(Todas as solicitações e validações deste aluno também serão excluídas!)"):
                try:
                    delete_student(student_id)
                    messagebox.showinfo("Sucesso", "Aluno excluído com sucesso.")
                    self.refresh_student_list() 
                except Exception as e:
                    messagebox.showerror("Erro", f"Não foi possível excluir o aluno: {e}")