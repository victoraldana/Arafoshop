import tkinter as tk
import os
from PIL import Image, ImageTk
from resource_path import resource_path
from clients_window import ClientsWindow
from expenses_window import ExpensesWindow
from pos_window import POSWindow
from receivables_window import ReceivablesWindow
from reports_window import ReportsWindow

class CashierWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Panel de Cajero")
        self.root.geometry("1024x768")
        
        # Center the window
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x_cordinate = int((screen_width/2) - (1024/2))
        y_cordinate = int((screen_height/2) - (768/2))
        self.root.geometry(f"1024x768+{x_cordinate}+{y_cordinate}")
        self.root.configure(bg="#ecf0f1")

        # --- HEADER ---
        header = tk.Frame(self.root, bg="#34495e", height=100)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="💼 Panel de Cajero", font=("Arial", 22, "bold"), 
                bg="#34495e", fg="white").pack(pady=(20, 5))
        tk.Label(header, text="Acceso a módulos operativos del sistema", font=("Arial", 11), 
                bg="#34495e", fg="#bdc3c7").pack()

        # Grid Container
        grid_frame = tk.Frame(self.root, bg="#ecf0f1")
        grid_frame.pack(expand=True, fill="both", padx=50, pady=30)

        # Modules Configuration
        # "Caja", "Gastos", "Cuentas por Cobrar", "Reportes", "Clientes"
        modules = [
            {"text": "Caja", "icon": "icon_pos.png", "command": self.open_pos},
            {"text": "Gastos", "icon": "icon_expenses.png", "command": self.open_expenses},
            {"text": "Cuentas por Cobrar", "icon": "icon_receivables.png", "command": self.open_receivables},
            {"text": "Reportes", "icon": "icon_reports.png", "command": self.open_reports},
            {"text": "Clientes", "icon": "icon_clients.png", "command": self.open_clients},
        ]

        self.images = [] # Keep references to avoid garbage collection

        for i, mod in enumerate(modules):
            # Load Icon
            try:
                # We assume icons are shared in the same assets folder
                img_path = resource_path(os.path.join("assets", mod["icon"]))
                
                # Check if file exists, if not use fallback immediately to avoid error
                if os.path.exists(img_path):
                     # Use PIL to open and resize
                    pil_image = Image.open(img_path)
                    pil_image = pil_image.resize((64, 64), Image.LANCZOS)
                    image = ImageTk.PhotoImage(pil_image)
                    
                    self.images.append(image)
                    
                    btn = tk.Button(grid_frame, text=mod["text"], image=image, compound="top", 
                                    font=("Arial", 13, "bold"), command=mod["command"], width=180, height=180,
                                    bg="white", relief="raised", borderwidth=2, cursor="hand2")
                else:
                     raise FileNotFoundError(f"Icon not found: {mod['icon']}")

                row = i // 3
                col = i % 3
                btn.grid(row=row, column=col, padx=20, pady=20)
                
            except Exception as e:
                print(f"Error loading icon {mod['icon']}: {e}")
                # Fallback button without icon
                btn = tk.Button(grid_frame, text=mod["text"], font=("Arial", 13, "bold"), 
                                command=mod["command"], width=20, height=8,
                                bg="white", relief="raised", borderwidth=2, cursor="hand2")
                row = i // 3
                col = i % 3
                btn.grid(row=row, column=col, padx=20, pady=20)

        # Logout Button
        logout_btn = tk.Button(self.root, text="🚪 Cerrar Sesión", command=self.logout, 
                              bg="#e74c3c", fg="white", font=("Arial", 12, "bold"),
                              relief="flat", cursor="hand2", padx=30, pady=10)
        logout_btn.pack(pady=20)

    def logout(self):
        self.root.destroy()
    
    def open_pos(self):
        new_window = tk.Toplevel(self.root)
        POSWindow(new_window)
        
    def open_expenses(self):
        new_window = tk.Toplevel(self.root)
        ExpensesWindow(new_window)

    def open_receivables(self):
        new_window = tk.Toplevel(self.root)
        ReceivablesWindow(new_window)

    def open_reports(self):
        new_window = tk.Toplevel(self.root)
        ReportsWindow(new_window)

    def open_clients(self):
        new_window = tk.Toplevel(self.root)
        ClientsWindow(new_window)
