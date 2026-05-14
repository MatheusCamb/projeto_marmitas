# gui/validation_screen.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from database import process_rfid_validation

class ValidationScreen(ttk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Validação de Refeições")
        self.geometry("700x500")
        
        self.transient(parent)
        self.grab_set()

        # Estilos de Feedback Visual (agora usa bootstyle)
        self.style_map = {
            "AGUARDANDO": "primary",
            "SUCESSO": "success",
            "ALERTA": "warning",
            "ERRO": "danger"
        }

        self.main_frame = ttk.Frame(self, padding=20, bootstyle=self.style_map["AGUARDANDO"])
        self.main_frame.pack(expand=True, fill=BOTH)

        self.status_label = ttk.Label(
            self.main_frame, 
            text="Aproxime o cartão do leitor...",
            font=("Arial", 28, "bold"),
            anchor=CENTER,
            bootstyle="inverse-primary" # Texto branco sobre fundo colorido
        )
        self.status_label.pack(expand=True, fill=BOTH)

        self.rfid_entry = ttk.Entry(self)
        self.rfid_entry.place(x=-500, y=-500) 
        self.rfid_entry.focus_set()
        
        self.rfid_entry.bind("<Return>", self.handle_rfid_scan)
        self.bind("<FocusIn>", self.force_focus)
        self.status_label.bind("<Button-1>", self.force_focus)
        
        # Referência ao dashboard
        self.parent_dashboard = parent.controller.frames["MainScreen"]
        
    def force_focus(self, event=None):
        self.rfid_entry.focus_set()

    def handle_rfid_scan(self, event):
        tag_id = self.rfid_entry.get()
        self.rfid_entry.delete(0, END)
        if not tag_id: return

        status_code, message = process_rfid_validation(tag_id)
        
        self.update_status_ui(status_code, message)
        
        if status_code == "SUCESSO":
            self.parent_dashboard.update_dashboard_stats()

    def update_status_ui(self, status, message):
        style_key = "AGUARDANDO"
        if status == "SUCESSO":
            style_key = "SUCESSO"
        elif status in ("JA_VALIDADO", "NAO_SOLICITADO"):
            style_key = "ALERTA"
        elif status in ("NAO_CADASTRADO", "ERRO_DB"):
            style_key = "ERRO"

        bootstyle_color = self.style_map.get(style_key, "primary")
        
        self.status_label.config(text=message, bootstyle=f"inverse-{bootstyle_color}")
        self.main_frame.config(bootstyle=bootstyle_color)
        
        self.after(3000, self.reset_ui)

    def reset_ui(self):
        style_color = self.style_map["AGUARDANDO"]
        self.status_label.config(text="Aproxime o cartão do leitor...", bootstyle=f"inverse-{style_color}")
        self.main_frame.config(bootstyle=style_color)
        self.force_focus()