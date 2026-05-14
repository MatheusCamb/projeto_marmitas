# gui/report_screen.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox, filedialog
from database import get_monthly_report_data
from logic.reporter import create_report
import datetime
import os

class ReportScreen(ttk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Gerar Relatório Mensal")
        
        width, height = 350, 200
        self.geometry(f"{width}x{height}")
        self.center_window(width, height)
        
        self.transient(parent)
        self.grab_set()

        # Frame Principal - Expande no Toplevel
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(expand=True, fill=BOTH)

        # Container centralizado para Mês/Ano/Botão
        center_container = ttk.Frame(main_frame)
        center_container.place(relx=0.5, rely=0.5, anchor=CENTER) # Centraliza no frame principal
        
        # Configurações de Mês e Ano - Dentro do container centralizado
        center_container.columnconfigure(0, weight=1) # Coluna de Label
        center_container.columnconfigure(1, weight=1) # Coluna de Combobox/Spinbox

        row_counter = 0
        
        # Mês
        ttk.Label(center_container, text="Mês:").grid(row=row_counter, column=0, padx=5, pady=5, sticky="w")
        self.month_var = ttk.StringVar(value=f"{datetime.date.today().month:02d}")
        self.month_combo = ttk.Combobox(
            center_container, textvariable=self.month_var,
            values=[f"{m:02d}" for m in range(1, 13)],
            width=5, state="readonly", bootstyle=PRIMARY
        )
        self.month_combo.grid(row=row_counter, column=1, padx=5, pady=5, sticky="ew")

        row_counter += 1
        
        # Ano
        current_year = datetime.date.today().year
        ttk.Label(center_container, text="Ano:").grid(row=row_counter, column=0, padx=5, pady=5, sticky="w")
        self.year_var = ttk.StringVar(value=str(current_year))
        self.year_spinbox = ttk.Spinbox(
            center_container, textvariable=self.year_var,
            from_=current_year - 5, to=current_year + 5,
            width=5, bootstyle=PRIMARY
        )
        self.year_spinbox.grid(row=row_counter, column=1, padx=5, pady=5, sticky="ew")
        
        row_counter += 1
        
        # Botão Gerar (Centralizado na última linha)
        generate_button = ttk.Button(
            center_container, text="Gerar PDF", command=self.generate_report,
            bootstyle=SUCCESS, width=20
        )
        generate_button.grid(row=row_counter, column=0, columnspan=2, pady=15, sticky="ew")

    def center_window(self, width, height):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        x = (screen_width / 2) - (width / 2)
        y = (screen_height / 2) - (height / 2)
        
        self.geometry(f'{width}x{height}+{int(x)}+{int(y)}')

    def generate_report(self):
        month = self.month_var.get()
        year = self.year_var.get()
        
        if not month or not year:
            messagebox.showwarning("Atenção", "Selecione o Mês e o Ano.", parent=self)
            return

        month_year_str = f"{year}-{month}"
        
        try:
            month_name = datetime.date(int(year), int(month), 1).strftime('%B')
            month_for_title = f"{month_name.capitalize()}/{year}" 
        except Exception:
            month_for_title = month_year_str
        
        try:
            self.config(cursor="watch")
            self.update_idletasks()
            report_rows = get_monthly_report_data(month_year_str)
            self.config(cursor="")
            
            if not report_rows:
                messagebox.showinfo("Sem Dados", f"Nenhum dado encontrado para {month_for_title}.", parent=self)
                return

            # Conversão segura para dicts
            report_data = [dict(row) for row in report_rows]
            
        except Exception as e:
            self.config(cursor="")
            messagebox.showerror("Erro de Banco", f"Falha ao buscar dados: {e}", parent=self)
            return

        default_filename = f"Relatorio_Marmitas_{year}_{month}.pdf"
        filepath = filedialog.asksaveasfilename(
            title="Salvar Relatório PDF",
            initialfile=default_filename,
            defaultextension=".pdf",
            filetypes=[("PDF Documents", "*.pdf")]
        )
        if not filepath: return

        try:
            self.config(cursor="watch")
            self.update_idletasks()
            
            success, message = create_report(month_for_title, report_data, filepath)
            
            self.config(cursor="")
            
            if success:
                messagebox.showinfo("Sucesso", f"Relatório salvo com sucesso em:\n{message}", parent=self)
                try:
                    if os.name == 'nt':
                        os.startfile(os.path.realpath(filepath))
                    elif os.name == 'posix':
                        os.system(f'xdg-open "{os.path.realpath(filepath)}" || open "{os.path.realpath(filepath)}"')
                except Exception:
                    pass
                self.destroy()
            else:
                messagebox.showerror("Erro ao Gerar PDF", message, parent=self)
                
        except Exception as e:
            self.config(cursor="")
            messagebox.showerror("Erro Crítico", f"Falha ao gerar o arquivo PDF: {e}", parent=self)