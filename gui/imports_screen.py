# gui/imports_screen.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, W, END, NO, YES, BOTTOM
from datetime import datetime
from database import get_all_imports
from .import_detail_screen import ImportDetailScreen # Pop-up de detalhe

class ImportsScreen(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # --- Frame de Título e Navegação ---
        header_frame = ttk.Frame(self, padding=(10, 10))
        header_frame.pack(fill=X, side=TOP)
        
        back_link_label = ttk.Label(
            header_frame, 
            text="🏠 Dashboard / Histórico de Importações", 
            font=("Arial", 22, "bold"), 
            bootstyle="primary", 
            cursor="hand2"
        )
        back_link_label.pack(side=LEFT)
        back_link_label.bind("<Button-1>", lambda e: self.go_back())

        # --- Frame de Ação ---
        action_frame = ttk.Frame(self, padding=(10, 5))
        action_frame.pack(fill=X, side=TOP)

        # Botões de Ação (Packados inicialmente)
        self.detail_button = ttk.Button(action_frame, text="Ver Detalhes da Importação", command=self.open_details, bootstyle=INFO)
        self.detail_button.pack(side=LEFT, padx=5)
        
        self.refresh_button = ttk.Button(action_frame, text="Atualizar Lista", command=self.refresh_import_list, bootstyle=PRIMARY)
        self.refresh_button.pack(side=LEFT, padx=5) 
        
        # --- Tabela (Treeview) ---
        table_frame = ttk.Frame(self, padding=(10, 10))
        table_frame.pack(expand=True, fill=BOTH)
        
        columns = ('id', 'data_importacao', 'nome_arquivo', 'total_linhas', 'novas_solicitacoes')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings', bootstyle=PRIMARY)
        
        # ... (Configuração de Treeview)
        self.tree.heading('id', text='ID', anchor=W)
        self.tree.heading('data_importacao', text='Data/Hora', anchor=W)
        self.tree.heading('nome_arquivo', text='Nome do Arquivo', anchor=W)
        self.tree.heading('total_linhas', text='Linhas Lidas', anchor=W)
        self.tree.heading('novas_solicitacoes', text='Novas Solicit.', anchor=W)

        self.tree.column('id', width=50, stretch=NO)
        self.tree.column('data_importacao', width=180, stretch=NO) 
        self.tree.column('total_linhas', width=100, stretch=NO)
        self.tree.column('novas_solicitacoes', width=120, stretch=NO)
        self.tree.column('nome_arquivo', width=300, stretch=YES) 

        v_scrollbar = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=v_scrollbar.set)
        v_scrollbar.pack(side=RIGHT, fill=Y)
        
        h_scrollbar = ttk.Scrollbar(table_frame, orient=HORIZONTAL, command=self.tree.xview)
        self.tree.configure(xscrollcommand=h_scrollbar.set)
        h_scrollbar.pack(side=BOTTOM, fill=X)

        self.tree.pack(expand=True, fill=BOTH)

        self.tree.bind("<Double-1>", self.open_details)

    def on_show(self):
        """
        Chamado ao exibir esta tela.
        Controla a visibilidade dos botões de gestão para o User e carrega os dados.
        """
        self.refresh_import_list()
        role = self.controller.current_user_role
        
        # O User (role == "User") pode apenas visualizar a lista (READ).
        if role == "User":
            self.detail_button.pack_forget() # Oculta Ver Detalhes
        else:
            # Garante que o botão seja re-empacotado antes do botão de Atualizar
            self.detail_button.pack(side=LEFT, padx=5, before=self.refresh_button) 

    def go_back(self):
        self.controller.show_frame("MainScreen")

    def refresh_import_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            imports = get_all_imports()
            for imp in imports:
                data_formatada = datetime.strptime(imp['data_importacao'], '%Y-%m-%d %H:%M:%S').strftime('%d/%m/%Y %H:%M:%S')
                values = (imp['id'], data_formatada, imp['nome_arquivo'], imp['total_linhas'], imp['novas_solicitacoes'])
                self.tree.insert('', END, values=values)
        except Exception as e:
            messagebox.showerror("Erro", f"Não foi possível carregar o histórico: {e}")

    def get_selected_import_id(self):
        try:
            selected_item = self.tree.selection()[0]
            import_id = self.tree.item(selected_item, 'values')[0]
            return import_id
        except IndexError:
            messagebox.showwarning("Nenhuma Seleção", "Por favor, selecione uma importação na tabela.")
            return None

    def open_details(self, event=None):
        import_id = self.get_selected_import_id()
        if import_id:
            ImportDetailScreen(self.controller, import_id)