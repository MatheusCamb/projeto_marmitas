# gui/main_screen.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, filedialog, X, Y, NE, BOTTOM, NO, YES, W, CENTER

# Import relativo das outras telas
from .report_screen import ReportScreen
from .chegada_screen import ChegadaScreen   
from .entrega_screen import EntregaScreen   

from logic.importer import import_forms_sheet
from database import get_dashboard_stats_hoje, get_user_info, get_solicitacoes_hoje_com_status 

class MainScreen(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        
        self.controller = controller
        # Armazenar o ID da tarefa de atualização automática
        self.auto_refresh_job = None 
        
        # 1. Menu Lateral Esquerdo
        menu_frame = ttk.Frame(self, width=200, padding=10, bootstyle=SECONDARY)
        menu_frame.pack(side=LEFT, fill=Y)
        
        # Título Clicável (Simula logo/imagem para voltar ao Dashboard)
        title_label = ttk.Label(
            menu_frame, 
            text="SIS-MARMITAS", 
            font=("Arial", 16, "bold"), 
            bootstyle="inverse-secondary",
            cursor="hand2" 
        )
        title_label.pack(pady=10)
        title_label.bind("<Button-1>", lambda e: self.controller.show_frame("MainScreen")) 

        # --- Label para o Nome do Usuário Logado (Exibe o Nome Completo) ---
        self.lbl_user_name = ttk.Label(
            menu_frame, 
            text="", # Será preenchido em on_show
            font=("Arial", 10), 
            bootstyle="inverse-secondary",
            anchor='center',
            justify='center'
        )
        self.lbl_user_name.pack(pady=(0, 10))
        # -----------------------------------------------

        # --- PADRONIZAÇÃO: Botões de Cadastro e Dados/Relatórios usam INFO-OUTLINE ---
        btn_data_report_style = "info-outline" 

        # --- SEÇÃO 1: CADASTROS/GERENCIAMENTO ---
        self.lbl_cadastros = ttk.Label(menu_frame, text="Cadastros", font=("Arial", 12, "bold"), bootstyle="inverse-secondary")
        
        self.btn_alunos = ttk.Button(menu_frame, text="Gerenciar Alunos", bootstyle=btn_data_report_style, command=self.open_student_crud)
        self.btn_cursos = ttk.Button(menu_frame, text="Gerenciar Cursos", bootstyle=btn_data_report_style, command=self.open_curso_crud)
        self.btn_user_management = ttk.Button(menu_frame, text="Gerenciar Usuários", bootstyle=btn_data_report_style, command=self.open_user_crud)

        self.separator_1 = ttk.Separator(menu_frame)

        # --- SEÇÃO 2: DADOS/RELATÓRIOS ---
        self.lbl_dados = ttk.Label(menu_frame, text="Dados & Relatórios", font=("Arial", 12, "bold"), bootstyle="inverse-secondary")
        
        self.btn_importar = ttk.Button(menu_frame, text="Importar Planilha", bootstyle=btn_data_report_style, command=self.import_sheet)
        self.btn_historico = ttk.Button(menu_frame, text="Histórico de Importações", bootstyle=btn_data_report_style, command=self.open_import_history)
        self.btn_relatorios = ttk.Button(menu_frame, text="Relatórios Mensais", bootstyle=btn_data_report_style, command=self.open_reports)
        
        self.separator_2 = ttk.Separator(menu_frame)

        # --- SEÇÃO 3: VALIDAÇÕES DE HOJE ---
        self.lbl_validacoes = ttk.Label(menu_frame, text="Validações Hoje", font=("Arial", 12, "bold"), bootstyle="inverse-secondary")
        self.lbl_validacoes.pack(pady=(5, 5), anchor="w", padx=10) # Âncora Estável
        
        self.btn_chegada = ttk.Button(menu_frame, text="Validar CHEGADA", bootstyle="success", command=self.open_chegada)
        self.btn_chegada.pack(fill=X, padx=10, pady=5) 
        
        self.btn_entrega = ttk.Button(menu_frame, text="Validar ENTREGA", bootstyle="info", command=self.open_entrega)
        self.btn_entrega.pack(fill=X, padx=10, pady=5) 
        
        # --- BOTÃO LOGOUT ---
        ttk.Button(menu_frame, text="Logout", bootstyle="danger", command=self.logout).pack(fill=X, padx=10, pady=20, side=BOTTOM)

        # 2. Área de Dashboard (Principal)
        dashboard_frame = ttk.Frame(self, padding=20)
        dashboard_frame.pack(side=RIGHT, fill=BOTH, expand=True)
        
        # Botão de Tema (Canto superior direito)
        self.theme_button = ttk.Button(
            dashboard_frame,
            text="🌙" if self.controller.current_theme == self.controller.light_theme else "☀",  
            command=self.toggle_theme_and_icon,
            bootstyle="secondary", 
            width=3 
        )
        self.theme_button.place(relx=1.0, rely=0.0, x=-20, y=20, anchor=NE)
        
        # Dashboard Principal agora usa cor INFO (igual a Importar Planilha)
        ttk.Label(dashboard_frame, text="Dashboard Principal", font=("Arial", 20, "bold"), bootstyle=INFO).pack(pady=10, anchor="w")

        # Container 1: Cards de Status
        status_container = ttk.Frame(dashboard_frame)
        status_container.pack(pady=20, fill=X)
        status_container.columnconfigure((0, 1, 2), weight=1)

        self.create_status_card(status_container, 0, "SOLICITADO", "primary", "Total Solicitado: 0", "solicitados_label")
        self.create_status_card(status_container, 1, "CHEGADA", "success", "Chegada Confirmada: 0", "chegada_label")
        self.create_status_card(status_container, 2, "ENTREGA", "info", "Marmita Entregue: 0", "entrega_label")
        
        # Container 2: Lista de Status em Tempo Real
        realtime_status_frame = ttk.Frame(dashboard_frame, padding=10)
        realtime_status_frame.pack(pady=(20, 10), expand=True, fill=BOTH)
        
        ttk.Label(realtime_status_frame, text="Status de Entrega de Marmitas (Hoje)", font=("Arial", 14)).pack(anchor="w", pady=5)
        
        # ALTERAÇÃO: Nova Ordem das Colunas: Aluno, Chegada, Entrega, Tamanho, Proteína
        columns = ('nome', 'chegada', 'entrega', 'tamanho', 'proteina') 
        self.status_tree = ttk.Treeview(realtime_status_frame, columns=columns, show='headings', bootstyle=PRIMARY)
        
        # Configuração dos Cabeçalhos
        self.status_tree.heading('nome', text='Aluno', anchor=W)
        self.status_tree.heading('chegada', text='Chegada', anchor=CENTER)
        self.status_tree.heading('entrega', text='Entrega', anchor=CENTER)
        self.status_tree.heading('tamanho', text='Tamanho', anchor=CENTER)
        self.status_tree.heading('proteina', text='Proteína', anchor=W)
        
        # CORREÇÃO DE LARGURA: Aproximando Chegada/Entrega do Nome e dando mais espaço ao Nome.
        self.status_tree.column('nome', width=350, stretch=YES) # Mais largo e flexível
        self.status_tree.column('chegada', width=80, stretch=NO, anchor=CENTER)
        self.status_tree.column('entrega', width=80, stretch=NO, anchor=CENTER)
        self.status_tree.column('tamanho', width=100, stretch=NO, anchor=CENTER) # Manteve largura
        self.status_tree.column('proteina', width=120, stretch=NO) # Manteve largura
        
        v_scrollbar = ttk.Scrollbar(realtime_status_frame, orient=VERTICAL, command=self.status_tree.yview)
        self.status_tree.configure(yscrollcommand=v_scrollbar.set)
        v_scrollbar.pack(side=RIGHT, fill=Y)
        self.status_tree.pack(expand=True, fill=BOTH)

        # Container 3: Progresso e Botão Atualizar
        progress_frame = ttk.Frame(dashboard_frame, padding=10)
        progress_frame.pack(pady=10, fill=X)
        
        ttk.Label(progress_frame, text="Progresso de Entregas:", font=("Arial", 14)).pack(side=LEFT, anchor="w", pady=5)

        self.progress_bar = ttk.Progressbar(progress_frame, orient=HORIZONTAL, length=300, mode='determinate', bootstyle=SUCCESS)
        self.progress_bar.pack(side=LEFT, fill=X, expand=True, padx=(10, 20))
        
        # Botão Atualizar Status (Mantido para uso manual)
        ttk.Button(progress_frame, text="Atualizar Status", command=self.on_show, bootstyle="primary").pack(side=LEFT, pady=10)
        
        # Inicializa o agendamento da atualização automática
        self.schedule_auto_refresh()

    def schedule_auto_refresh(self):
        """Agenda a atualização automática a cada 5000ms (5 segundos)."""
        if hasattr(self, 'auto_refresh_job') and self.auto_refresh_job:
            self.after_cancel(self.auto_refresh_job)
        
        # Chama update_status_only a cada 5 segundos
        self.auto_refresh_job = self.after(5000, self.update_status_only) 

    def update_status_only(self):
        """Função que apenas atualiza os dados visuais (contadores e lista)."""
        self.update_dashboard_stats()
        self.update_realtime_status_list()
        
        # Reagenda
        self.schedule_auto_refresh()

    def on_show(self):
        """
        Chamado pelo 'main' sempre que esta tela é exibida.
        Controla a visibilidade dos botões e labels de gestão com base na ROLE do usuário.
        """
        self.update_dashboard_stats()
        self.update_realtime_status_list() # Carrega a lista na primeira exibição
        self.schedule_auto_refresh() # Garante que o agendamento comece na exibição
        
        role = self.controller.current_user_role
        
        # 1. Obter e exibir o Nome do Usuário
        user_info = get_user_info(self.controller.logged_in_username) 
        display_name = user_info['nome_completo'] if user_info and user_info['nome_completo'] else self.controller.logged_in_username
        self.lbl_user_name.config(text=f"Bem-vindo(a),\n{display_name}")
        
        # 2. Esquece/Oculta TODOS os widgets de gestão para refazer o layout do zero
        widgets_gestao = [
            self.lbl_cadastros, self.btn_alunos, self.btn_cursos, self.btn_user_management, 
            self.lbl_dados, self.btn_importar, self.btn_historico, self.btn_relatorios,
            self.separator_1, self.separator_2
        ]
        for widget in widgets_gestao:
            widget.pack_forget()

        anchor_widget = self.lbl_validacoes
        
        # --- 3. EXIBIÇÃO BASEADA NA ROLE ---
        
        if role == "User":
            
            # CADASTROS (User pode ver Cadastros)
            
            # GARANTIA DE ORDEM (de baixo para cima, antes do anchor_widget)
            self.separator_1.pack(fill=X, padx=10, pady=10, before=anchor_widget)
            self.btn_cursos.pack(fill=X, padx=10, pady=5, before=self.separator_1)
            self.btn_alunos.pack(fill=X, padx=10, pady=5, before=self.btn_cursos)
            self.lbl_cadastros.pack(pady=(15, 5), anchor="w", padx=10, before=self.btn_alunos)
            
            # DADOS E RELATÓRIOS: Ocultados 
            
        elif role == "Admin":
            
            # DADOS E RELATÓRIOS
            self.separator_2.pack(fill=X, padx=10, pady=10, before=anchor_widget)
            self.btn_relatorios.pack(fill=X, padx=10, pady=5, before=self.separator_2)
            self.btn_historico.pack(fill=X, padx=10, pady=5, before=self.btn_relatorios)
            self.btn_importar.pack(fill=X, padx=10, pady=5, before=self.btn_historico)
            self.lbl_dados.pack(pady=(5, 5), anchor="w", padx=10, before=self.btn_importar)

            # CADASTROS
            self.separator_1.pack(fill=X, padx=10, pady=10, before=self.lbl_dados)
            self.btn_cursos.pack(fill=X, padx=10, pady=5, before=self.separator_1)
            self.btn_alunos.pack(fill=X, padx=10, pady=5, before=self.btn_cursos)
            self.lbl_cadastros.pack(pady=(15, 5), anchor="w", padx=10, before=self.btn_alunos)
            
        elif role == "Super Admin":
            
            # DADOS E RELATÓRIOS
            self.separator_2.pack(fill=X, padx=10, pady=10, before=anchor_widget)
            self.btn_relatorios.pack(fill=X, padx=10, pady=5, before=self.separator_2)
            self.btn_historico.pack(fill=X, padx=10, pady=5, before=self.btn_relatorios)
            self.btn_importar.pack(fill=X, padx=10, pady=5, before=self.btn_historico)
            self.lbl_dados.pack(pady=(5, 5), anchor="w", padx=10, before=self.btn_importar)

            # CADASTROS
            self.separator_1.pack(fill=X, padx=10, pady=10, before=self.lbl_dados)
            self.btn_user_management.pack(fill=X, padx=10, pady=5, before=self.separator_1)
            self.btn_cursos.pack(fill=X, padx=10, pady=5, before=self.btn_user_management)
            self.btn_alunos.pack(fill=X, padx=10, pady=5, before=self.btn_cursos)
            self.lbl_cadastros.pack(pady=(15, 5), anchor="w", padx=10, before=self.btn_alunos)

    def toggle_theme_and_icon(self):
        self.controller.toggle_theme() 
        
        if self.controller.current_theme == self.controller.light_theme:
            self.theme_button.config(text="🌙") 
        else:
            self.theme_button.config(text="☀") 
            
        self.update_idletasks()
        
    def create_status_card(self, parent_frame, column, title, bootstyle, initial_text, label_attr):
        """Cria um card de status padronizado."""
        card = ttk.Frame(parent_frame, padding=20, bootstyle=bootstyle)
        card.grid(row=0, column=column, padx=10, sticky="nsew")
        
        ttk.Label(card, text=title, font=("Arial", 12, "bold"), bootstyle=f"inverse-{bootstyle}").pack(anchor="w")
        ttk.Separator(card, bootstyle=f"secondary").pack(fill=X, pady=5)
        
        value_label = ttk.Label(card, text=initial_text, font=("Arial", 16), bootstyle=f"inverse-{bootstyle}")
        value_label.pack(anchor="w", pady=5)
        
        setattr(self, label_attr, value_label)

    def update_dashboard_stats(self):
        try:
            solicitados, chegadas, entregas = get_dashboard_stats_hoje()
            
            self.solicitados_label.config(text=f"Total Solicitado: {solicitados}")
            self.chegada_label.config(text=f"Chegada Confirmada: {chegadas}")
            self.entrega_label.config(text=f"Marmita Entregue: {entregas}")
            
            if solicitados > 0:
                percentual = (entregas / solicitados) * 100
                self.progress_bar['value'] = percentual
            else:
                self.progress_bar['value'] = 0
        except Exception as e:
            messagebox.showerror("Erro de Dashboard", f"Não foi possível atualizar o status: {e}")

    def update_realtime_status_list(self):
        """Atualiza a lista de alunos com status de chegada e entrega."""
        for item in self.status_tree.get_children():
            self.status_tree.delete(item)
            
        try:
            solicitacoes = get_solicitacoes_hoje_com_status()
            
            # Símbolos para status
            CHECK = "✅"
            X_MARK = "❌"
            
            for row in solicitacoes:
                status_chegada = CHECK if row['checada'] else X_MARK
                status_entrega = CHECK if row['entregue'] else X_MARK
                
                # ALTERAÇÃO NA ORDEM DE INSERÇÃO: Aluno, Chegada, Entrega, Tamanho, Proteína
                values = (
                    row['nome'],
                    status_chegada, # POSIÇÃO 1
                    status_entrega, # POSIÇÃO 2
                    row['tamanho_marmita'], # POSIÇÃO 3
                    row['tipo_proteina'] # POSIÇÃO 4
                )
                self.status_tree.insert('', END, values=values)
        except Exception as e:
            # Captura e exibe erros, mas não impede o sistema de rodar
            messagebox.showerror("Erro na Lista", f"Falha ao carregar lista de status: {e}")

    # --- MÉTODOS DE NAVEGAÇÃO ---
    def open_student_crud(self): self.controller.show_frame("StudentScreen")
    def open_curso_crud(self): self.controller.show_frame("CursoScreen")
    def open_user_crud(self): self.controller.show_frame("UserScreen")
    def open_import_history(self): self.controller.show_frame("ImportsScreen")
    
    def import_sheet(self):
        filepath = filedialog.askopenfilename(title="Selecione a planilha do Forms", filetypes=[("Excel files", "*.xlsx"), ("CSV files", "*.csv"), ("All files", "*.*")])
        if not filepath: return 

        try:
            self.config(cursor="watch"); self.update_idletasks()
            from logic.importer import import_forms_sheet
            resultado = import_forms_sheet(filepath) 
            self.config(cursor="")
            
            if "error" in resultado:
                messagebox.showerror("Erro na Importação", resultado["error"]); return

            msg = (f"Importação Concluída!\n\n" f"Linhas lidas: {resultado['total_linhas']}\n" f"Novas solicitações: {resultado['novas_solicitacoes']}\n" f"Duplicadas (ignoradas): {resultado['solicitacoes_duplicadas']}\n")
            if resultado['emails_nao_encontrados']:
                msg += f"\nEmails não encontrados ({len(resultado['emails_nao_encontrados'])}):\n"
                msg_emails = ", ".join(resultado['emails_nao_encontrados'][:5]); msg += (msg_emails + (", ..." if len(resultado['emails_nao_encontrados']) > 5 else ""))
            messagebox.showinfo("Importação", msg); self.update_dashboard_stats()

        except Exception as e:
            self.config(cursor=""); messagebox.showerror("Erro Crítico", f"Ocorreu um erro inesperado: {e}")
        
    def open_chegada(self): ChegadaScreen(self, self.update_status_only)
    def open_entrega(self): EntregaScreen(self, self.update_status_only)
    def open_reports(self): ReportScreen(self)
    def logout(self): self.controller.show_frame("LoginScreen")