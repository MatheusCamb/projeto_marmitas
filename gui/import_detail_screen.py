# gui/import_detail_screen.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from database import get_solicitacoes_by_import_id
from datetime import datetime

class ImportDetailScreen(ttk.Toplevel):
    def __init__(self, parent, import_id):
        super().__init__(parent)
        self.import_id = import_id
        self.title(f"Detalhes da Importação ID: {self.import_id}")
        self.geometry("800x600")
        
        self.transient(parent)
        self.grab_set()

        table_frame = ttk.Frame(self, padding=(10, 10))
        table_frame.pack(expand=True, fill=BOTH)
        
        # Colunas
        columns = ('nome', 'matricula', 'proteina', 'chegada', 'entrega')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', bootstyle=PRIMARY)
        
        self.tree.heading('nome', text='Aluno', anchor=W)
        self.tree.heading('matricula', text='Matrícula', anchor=W)
        self.tree.heading('proteina', text='Proteína', anchor=W)
        self.tree.heading('chegada', text='Chegada Confirmada', anchor=W)
        self.tree.heading('entrega', text='Entrega Confirmada', anchor=W)

        self.tree.column('nome', width=250)
        self.tree.column('matricula', width=100)
        self.tree.column('proteina', width=100)
        self.tree.column('chegada', width=150)
        self.tree.column('entrega', width=150)

        v_scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=v_scrollbar.set)
        v_scrollbar.pack(side=RIGHT, fill=Y)
        
        h_scrollbar = ttk.Scrollbar(table_frame, orient=HORIZONTAL, command=self.tree.xview)
        self.tree.configure(xscrollcommand=h_scrollbar.set)
        h_scrollbar.pack(side=BOTTOM, fill=X)
        
        self.tree.pack(expand=True, fill=BOTH)
        
        # Carrega os dados
        self.load_details()

    def format_timestamp(self, ts):
        """Formata a data/hora ou retorna 'NÃO'"""
        if ts:
            try:
                # Formata para mostrar apenas hora/minuto/segundo
                return datetime.strptime(ts, '%Y-%m-%d %H:%M:%S').strftime('%H:%M:%S')
            except Exception:
                return "Sim" # Fallback
        return "NÃO"

    def load_details(self):
        try:
            solicitacoes = get_solicitacoes_by_import_id(self.import_id)
            for s in solicitacoes:
                chegada_status = self.format_timestamp(s['data_chegada'])
                entrega_status = self.format_timestamp(s['data_entrega'])
                
                values = (
                    s['nome'], 
                    s['matricula'], 
                    s['tipo_proteina'], 
                    chegada_status, 
                    entrega_status
                )
                self.tree.insert('', END, values=values)
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível carregar os detalhes: {e}", parent=self)