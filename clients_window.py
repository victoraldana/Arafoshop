import tkinter as tk
from tkinter import ttk, messagebox
import database
import os

class ClientsWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Clientes")
        self.root.geometry("1000x800")
        self.root.state('zoomed')  # Start maximized
        
        # --- HEADER ---
        header = tk.Frame(self.root, bg="#16a085", height=80)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        
        # Title
        title_label = tk.Label(header, text="👥 Gestión de Clientes", 
                              font=("Arial", 18, "bold"), bg="#16a085", fg="white")
        title_label.pack(pady=10, anchor="w", padx=20)
        
        # Subtitle
        subtitle_label = tk.Label(header, text="Administra la información de tus clientes", 
                                 font=("Arial", 10), bg="#16a085", fg="#d5f4e6")
        subtitle_label.pack(anchor="w", padx=20)
        
        # --- SEARCH BAR ---
        search_bar = tk.Frame(self.root, bg="#ecf0f1", height=70)
        search_bar.pack(fill="x", side="top")
        search_bar.pack_propagate(False)
        
        
        # Search container
        search_container = tk.Frame(search_bar, bg="#ecf0f1")
        search_container.pack(side="left", padx=20, pady=15)
        
        tk.Label(search_container, text="🔍 Buscar Cliente:", font=("Arial", 11, "bold"), 
                bg="#ecf0f1", fg="#2c3e50").pack(side="left", padx=(0, 10))
        
        search_entry = tk.Entry(search_container, font=("Arial", 12), width=35, 
                               relief="solid", borderwidth=1)
        search_entry.pack(side="left")

        # Search Var Binding
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.filter_clients)
        search_entry.config(textvariable=self.search_var)

        # Add Button
        add_btn = tk.Button(search_bar, text="➕ Agregar Cliente", bg="#27ae60", fg="white", 
                           font=("Arial", 11, "bold"), command=self.open_add_modal, 
                           relief="flat", padx=20, pady=8, cursor="hand2")
        add_btn.pack(side="right", padx=20, pady=15)

        # --- MAIN CONTENT (SCROLLABLE) ---
        self.canvas = tk.Canvas(self.root)
        self.scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # Bind resize event
        self.root.bind("<Configure>", self.on_window_resize)

        # Load Data
        self.load_clients()

    def load_clients(self):
        self.clients = database.get_clients()
        self.filtered_clients = list(self.clients)
        self.render_grid()

    def filter_clients(self, *args):
        search_query = self.search_var.get().lower()
        if search_query == "buscar cliente...":
            search_query = ""
            
        self.filtered_clients = []
        for c in self.clients:
            if search_query in c["name"].lower() or search_query in str(c.get("phone", "")).lower():
                self.filtered_clients.append(c)
                
        self.render_grid()

    def render_grid(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        cols = 4
        for i, client in enumerate(self.filtered_clients):
            self.create_client_card(client, i, cols)

    def create_client_card(self, client, index, cols):
        row = index // cols
        col = index % cols
        
        card = tk.Frame(self.scrollable_frame, relief="raised", borderwidth=1, bg="white")
        card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
        self.scrollable_frame.grid_columnconfigure(col, weight=1)
        
        # Icon Area (Placeholder)
        icon_frame = tk.Frame(card, height=100, bg="#e3f2fd")
        icon_frame.pack(fill="x")
        icon_frame.pack_propagate(False) 
        tk.Label(icon_frame, text="👤", font=("Arial", 40), bg="#e3f2fd", fg="#007bff").place(relx=0.5, rely=0.5, anchor="center")
        
        # Info Area
        info_frame = tk.Frame(card, bg="white", padx=10, pady=10)
        info_frame.pack(fill="both", expand=True)
        
        tk.Label(info_frame, text=client["name"], font=("Arial", 12, "bold"), bg="white", anchor="w").pack(fill="x")
        
        phone_txt = f"📞 {client['phone']}" if client.get('phone') else ""
        tk.Label(info_frame, text=phone_txt, font=("Arial", 10), fg="#666", bg="white", anchor="w").pack(fill="x")
        
        addr_txt = f"🏠 {client['address']}" if client.get('address') else ""
        tk.Label(info_frame, text=addr_txt, font=("Arial", 9), fg="#888", bg="white", wraplength=180, justify="left", anchor="w").pack(fill="x", pady=(2,0))
        
        # Edit Button
        tk.Button(info_frame, text="Editar", bg="#3498db", fg="white", font=("Arial", 9),
                  relief="flat", cursor="hand2", command=lambda c=client: self.open_edit_modal(c)).pack(fill="x", pady=(10, 0))

    def on_window_resize(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def open_add_modal(self):
        AddClientModal(self.root, on_save=self.on_save_client)

    def open_edit_modal(self, client):
        AddClientModal(self.root, client_data=client, on_save=self.on_save_client)

    def on_save_client(self, client_data, is_new):
        if is_new:
            database.add_client(
                client_data["name"],
                client_data["phone"],
                client_data["address"]
            )
        else:
            database.update_client(
                client_data["id"],
                client_data["name"],
                client_data["phone"],
                client_data["address"]
            )
        
        self.load_clients()
        self.filter_clients()

class AddClientModal:
    def __init__(self, parent, client_data=None, on_save=None):
        self.window = tk.Toplevel(parent)
        self.client_data = client_data
        self.on_save = on_save
        
        title = "Editar Cliente" if client_data else "Agregar Cliente"
        self.window.title(title)
        self.window.geometry("400x450")
        self.window.transient(parent)
        self.window.grab_set()
        
        # Center
        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_w = parent.winfo_width()
        parent_h = parent.winfo_height()
        self.window.geometry("+{}+{}".format(parent_x + int(parent_w/2 - 200), parent_y + int(parent_h/2 - 225)))

        self.create_form()

    def create_form(self):
        padding = 20
        
        # Name
        tk.Label(self.window, text="Nombre Completo *").pack(anchor="w", padx=padding, pady=(20, 5))
        self.name_entry = tk.Entry(self.window, font=("Arial", 11))
        self.name_entry.pack(fill="x", padx=padding)

        # Phone
        tk.Label(self.window, text="Teléfono").pack(anchor="w", padx=padding, pady=(15, 5))
        self.phone_entry = tk.Entry(self.window, font=("Arial", 11))
        self.phone_entry.pack(fill="x", padx=padding)

        # Address
        tk.Label(self.window, text="Dirección").pack(anchor="w", padx=padding, pady=(15, 5))
        self.addr_text = tk.Text(self.window, height=3, font=("Arial", 10))
        self.addr_text.pack(fill="x", padx=padding)

        # Submit
        btn_text = "Actualizar Cliente" if self.client_data else "Guardar Cliente"
        submit_btn = tk.Button(self.window, text=btn_text, bg="#27ae60", fg="white", 
                               font=("Arial", 12, "bold"), height=2, command=self.save_client,
                               relief="flat", cursor="hand2")
        submit_btn.pack(fill="x", padx=padding, pady=30, side="bottom")

        # PRE-FILL DATA
        if self.client_data:
            self.name_entry.insert(0, self.client_data["name"])
            self.phone_entry.insert(0, self.client_data.get("phone", ""))
            self.addr_text.insert("1.0", self.client_data.get("address", ""))

    def save_client(self):
        name = self.name_entry.get().strip()
        phone = self.phone_entry.get().strip()
        address = self.addr_text.get("1.0", "end-1c").strip()
        
        if not name:
            messagebox.showerror("Error", "El nombre es obligatorio")
            return
            
        new_data = {
            "name": name,
            "phone": phone,
            "address": address
        }
        
        is_new = self.client_data is None
        if not is_new:
            new_data["id"] = self.client_data["id"]

        if self.on_save:
            self.on_save(new_data, is_new)
            
        self.window.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ClientsWindow(root)
    root.mainloop()
