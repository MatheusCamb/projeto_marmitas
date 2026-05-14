# gui/student_form.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, END
from database import add_student, update_student, get_student_by_id, get_all_cursos_names
import datetime

class StudentForm(ttk.Toplevel):
    def __init__(self, parent, student_id=None):
        """
        Inicia o formulário.
        Se student_id for None, é modo "Criar".
        Se student_id for um número, é modo "Editar".
        """
        super().__init__(parent)
        
        self.parent = parent
        self.student_id = student_id
        
        if self.student_id:
            self.title("Editar Aluno")
        else:
            self.title("Adicionar Novo Aluno")
            
        width, height = 550, 500 # Aumentado o tamanho da janela
        self.geometry(f"{width}x{height}")
        self.center_window(width, height) 
        
        self.transient(parent)
        self.grab_set()

        form_frame = ttk.Frame(self, padding=15)
        form_frame.pack(expand=True, fill=BOTH)
        form_frame.grid_columnconfigure(1, weight=1) 
        
        # --- CAMPOS DO FORMULÁRIO ---
        
        text_fields = ["Nome Completo:", "Matrícula:", "Email Institucional:", "Edital:", "RFID Tag:"]
        self.entries = {}
        row_counter = 0

        for field in text_fields:
            ttk.Label(form_frame, text=field).grid(row=row_counter, column=0, padx=5, pady=5, sticky="w")
            entry = ttk.Entry(form_frame, bootstyle=PRIMARY)
            entry.grid(row=row_counter, column=1, padx=5, pady=5, sticky="ew")
            self.entries[field] = entry
            row_counter += 1
            
        # 1. Campo Curso (ComboBox)
        ttk.Label(form_frame, text="Curso:").grid(row=row_counter, column=0, padx=5, pady=5, sticky="w")
        self.curso_var = ttk.StringVar()
        self.curso_combo = ttk.Combobox(
            form_frame, textvariable=self.curso_var, state="readonly", bootstyle=PRIMARY
        )
        self.curso_combo.grid(row=row_counter, column=1, padx=5, pady=5, sticky="ew")
        self.load_cursos()
        # Inicializa vazio se for novo cadastro
        if not student_id:
            self.curso_var.set("")
            self.curso_combo.set("")
        row_counter += 1

        # 2. Campo Ano de Entrada (Spinbox)
        ttk.Label(form_frame, text="Ano de Entrada:").grid(row=row_counter, column=0, padx=5, pady=5, sticky="w")
        current_year = datetime.date.today().year
        # Inicializa com o ano corrente (Corrigido para preencher apenas o ano)
        self.year_var = ttk.StringVar(value=str(current_year) if not student_id else "")
        self.year_spinbox = ttk.Spinbox(
            form_frame, textvariable=self.year_var, 
            from_=current_year - 10, to=current_year + 5,
            width=7, state="readonly", bootstyle=PRIMARY
        )
        self.year_spinbox.grid(row=row_counter, column=1, padx=5, pady=5, sticky="w")
        row_counter += 1
        
        # 3. Campo TAMANHO DA MARMITA (ComboBox)
        ttk.Label(form_frame, text="Tamanho Marmita:").grid(row=row_counter, column=0, padx=5, pady=5, sticky="w")
        # Inicializa vazio se for novo cadastro
        self.tamanho_var = ttk.StringVar(value='' if not student_id else 'Pequena') 
        self.tamanho_combo = ttk.Combobox(
            form_frame, textvariable=self.tamanho_var, 
            values=['Pequena', 'Grande'], 
            state="readonly", bootstyle=PRIMARY
        )
        self.tamanho_combo.grid(row=row_counter, column=1, padx=5, pady=5, sticky="ew")
        # Limpa o campo se for novo cadastro
        if not student_id:
            self.tamanho_var.set("")
            self.tamanho_combo.set("")
        row_counter += 1
            
        # 4. Botão Salvar
        save_button = ttk.Button(
            form_frame, 
            text="Salvar Aluno", 
            command=self.save_student, 
            bootstyle=SUCCESS,
            width=15
        )
        save_button.grid(row=row_counter, column=0, columnspan=2, pady=20)

        if self.student_id:
            self.load_student_data()
            
    def center_window(self, width, height):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width / 2) - (width / 2)
        y = (screen_height / 2) - (height / 2)
        self.geometry(f'{width}x{height}+{int(x)}+{int(y)}')

    def load_cursos(self):
        try:
            cursos = get_all_cursos_names() 
            self.curso_combo['values'] = cursos
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível carregar os cursos: {e}", parent=self)

    def load_student_data(self):
        try:
            student_data = get_student_by_id(self.student_id)
            if student_data:
                data = dict(student_data) 
                
                self.entries["Nome Completo:"].insert(0, data.get('nome', ''))
                self.entries["Matrícula:"].insert(0, data.get('matricula', ''))
                self.entries["Email Institucional:"].insert(0, data.get('email', ''))
                self.entries["Edital:"].insert(0, data.get('edital', ''))
                self.entries["RFID Tag:"].insert(0, data.get('rfid_tag', ''))
                
                # Popula Comboboxes
                if data.get('curso'):
                    self.curso_var.set(data['curso'])
                if data.get('ano_entrada'):
                    self.year_var.set(str(data['ano_entrada']))
                if data.get('tamanho_marmita'): 
                    self.tamanho_var.set(data['tamanho_marmita'])
                    
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível carregar dados do aluno: {e}", parent=self)

    def save_student(self):
        nome = self.entries["Nome Completo:"].get()
        matricula = self.entries["Matrícula:"].get()
        email = self.entries["Email Institucional:"].get()
        edital = self.entries["Edital:"].get()
        rfid_tag = self.entries["RFID Tag:"].get()
        
        curso = self.curso_var.get()
        ano_str = self.year_var.get()
        tamanho_marmita = self.tamanho_var.get()

        if not nome or not matricula or not email or not curso:
            messagebox.showwarning("Campos Obrigatórios", "Nome, Matrícula, Email e Curso são obrigatórios.", parent=self)
            return

        try:
            try:
                ano_entrada = int(ano_str)
            except ValueError:
                ano_entrada = 0 
            
            if self.student_id:
                # O argumento 'tamanho_marmita' deve ser passado na função do DB
                update_student(self.student_id, nome, matricula, email, curso, ano_entrada, edital, rfid_tag, tamanho_marmita)
                messagebox.showinfo("Sucesso", f"Aluno {nome} atualizado com sucesso!", parent=self)
            else:
                add_student(nome, matricula, email, curso, ano_entrada, edital, rfid_tag, tamanho_marmita)
                messagebox.showinfo("Sucesso", f"Aluno {nome} cadastrado com sucesso!", parent=self)
            
            self.parent.refresh_student_list()
            self.destroy() 

        except Exception as e:
            messagebox.showerror("Erro ao Salvar", f"Não foi possível salvar o aluno: {e}", parent=self)