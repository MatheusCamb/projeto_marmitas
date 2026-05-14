# gui/entrega_screen.py
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from database import process_rfid_entrega

class EntregaScreen(ttk.Toplevel):
    def __init__(self, parent, update_callback):
        super().__init__(parent)
        self.title("Validação de ENTREGA de Marmita")
        
        width, height = 700, 500
        self.geometry(f"{width}x{height}")
        self.center_window(width, height)

        self.update_callback = update_callback 

        self.transient(parent)
        self.grab_set()

        self.style_map = {
            "AGUARDANDO": "info", 
            "SUCESSO": "success",
            "JA_VALIDADO": "warning",
            "NAO_SOLICITADO": "warning",
            "NAO_CADASTRADO": "danger",
            "ERRO_DB": "danger",
            "ALERTA": "warning"
        }

        self.main_frame = ttk.Frame(self, padding=20, bootstyle=self.style_map["AGUARDANDO"])
        self.main_frame.pack(expand=True, fill=BOTH)

        self.status_label = ttk.Label(
            self.main_frame, text="Aproxime o cartão para RECEBER A MARMITA...",
            font=("Arial", 28, "bold"), anchor=CENTER, bootstyle="inverse-info"
        )
        # NOVO: Configurar o wraplength para usar a largura do frame pai (responsividade do texto)
        self.status_label.bind("<Configure>", self.update_wraplength)
        self.status_label.pack(expand=True, fill=BOTH)

        self.rfid_entry = ttk.Entry(self)
        self.rfid_entry.place(x=-500, y=-500) 
        self.rfid_entry.focus_set()
        
        self.rfid_entry.bind("<Return>", self.handle_rfid_scan)
        self.bind("<FocusIn>", self.force_focus)
        self.status_label.bind("<Button-1>", self.force_focus)
        
    def update_wraplength(self, event):
        # Garante que a quebra de linha do texto se ajuste à largura atual do Label, menos uma margem
        self.status_label.config(wraplength=event.width - 40)
        
    def center_window(self, width, height):
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width / 2) - (width / 2)
        y = (screen_height / 2) - (height / 2)
        self.geometry(f'{width}x{height}+{int(x)}+{int(y)}')
        
    def force_focus(self, event=None):
        self.rfid_entry.focus_set()

    def handle_rfid_scan(self, event):
        tag_id = self.rfid_entry.get()
        self.rfid_entry.delete(0, END)
        if not tag_id: return

        status_code, message = process_rfid_entrega(tag_id)
        
        self.update_status_ui(status_code, message)
        
        if status_code == "SUCESSO":
            self.update_callback()

    def update_status_ui(self, status, message):
        bootstyle_color = self.style_map.get(status, "info")
        
        self.status_label.config(text=message, bootstyle=f"inverse-{bootstyle_color}")
        self.main_frame.config(bootstyle=bootstyle_color)
        
        self.after(3000, self.reset_ui)

    def reset_ui(self):
        style_color = self.style_map["AGUARDANDO"]
        self.status_label.config(text="Aproxime o cartão para RECEBER A MARMITA...", bootstyle=f"inverse-{style_color}")
        self.main_frame.config(bootstyle=style_color)
        self.force_focus()