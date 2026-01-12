import tkinter as tk
from tkinter import ttk, messagebox
import database
from datetime import datetime
from PIL import Image, ImageTk
import os
from clients_window import AddClientModal
import win32print
import win32ui
from PIL import ImageWin


class POSWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Punto de Venta (POS)")
        self.root.geometry("1024x768")
        self.root.state("zoomed") # Start maximized

        # Variables
        self.cart = [] # List of dicts: product, quantity, subtotal
        self.products = []
        self.clients = []
        self.selected_client_id = tk.IntVar()
        
        # --- LEFT PANEL (Products) ---
        left_panel = tk.Frame(self.root, width=600)
        left_panel.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        
        # Header for Products
        products_header = tk.Frame(left_panel, bg="#34495e", height=60)
        products_header.pack(fill="x")
        products_header.pack_propagate(False)
        
        tk.Label(products_header, text="🛒 Catálogo de Productos", 
                font=("Arial", 16, "bold"), bg="#34495e", fg="white").pack(anchor="w", padx=15, pady=5)
        tk.Label(products_header, text="Selecciona productos para agregar al carrito", 
                font=("Arial", 9), bg="#34495e", fg="#bdc3c7").pack(anchor="w", padx=15)
        
        # Search Bar
        search_frame = tk.Frame(left_panel, bg="#ecf0f1")
        search_frame.pack(fill="x", pady=10, padx=5)
        
        tk.Label(search_frame, text="🔍 Buscar Producto:", font=("Arial", 11, "bold"),
                bg="#ecf0f1", fg="#2c3e50").pack(side="left", padx=10)
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.filter_products)
        tk.Entry(search_frame, textvariable=self.search_var, font=("Arial", 12), 
                relief="solid", borderwidth=1).pack(side="left", fill="x", expand=True, padx=10, pady=8)
        
        # Product Grid (Canvas)
        self.canvas = tk.Canvas(left_panel)
        self.scrollbar = ttk.Scrollbar(left_panel, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas)
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        # --- RIGHT PANEL (Cart & Client) ---
        right_panel = tk.Frame(self.root, width=400, bg="#f8f9fa", relief="sunken", borderwidth=1)
        right_panel.pack(side="right", fill="y", padx=10, pady=10)
        
        # Client Selector
        client_frame = tk.LabelFrame(right_panel, text="Cliente", padx=10, pady=10, bg="#f8f9fa")
        client_frame.pack(fill="x", padx=10, pady=10)
        
        self.client_combo = ttk.Combobox(client_frame, state="readonly")
        self.client_combo.pack(side="left", fill="x", expand=True)
        
        tk.Button(client_frame, text="+", command=self.open_add_client, bg="#007bff", fg="white", width=3).pack(side="left", padx=5)
        
        # Payment Method
        
        # Payment Method
        payment_frame = tk.LabelFrame(right_panel, text="Método de Pago", padx=10, pady=10, bg="#f8f9fa")
        payment_frame.pack(fill="x", padx=10, pady=5)
        
        self.payment_combo = ttk.Combobox(payment_frame, state="readonly", 
                                          values=["Efectivo", "Tarjeta", "Transferencia", "Credito"])
        self.payment_combo.current(0)
        self.payment_combo.pack(fill="x")
        
        # Cart Treeview
        cart_frame = tk.Frame(right_panel, bg="#f8f9fa")
        cart_frame.pack(fill="both", expand=True, padx=10)
        
        tk.Label(cart_frame, text="Carrito de Compras", font=("Arial", 12, "bold"), bg="#f8f9fa").pack(anchor="w", pady=5)
        
        columns = ("qty", "item", "price", "subtotal")
        self.cart_tree = ttk.Treeview(cart_frame, columns=columns, show="headings", height=15)
        self.cart_tree.heading("qty", text="Cant")
        self.cart_tree.heading("item", text="Producto")
        self.cart_tree.heading("price", text="Precio")
        self.cart_tree.heading("subtotal", text="Subtotal")
        
        self.cart_tree.column("qty", width=40, anchor="center")
        self.cart_tree.column("item", width=120, anchor="w")
        self.cart_tree.column("price", width=70, anchor="e")
        self.cart_tree.column("subtotal", width=70, anchor="e")
        
        self.cart_tree.pack(fill="both", expand=True)
        
        # Remove Item Button
        tk.Button(cart_frame, text="Eliminar Item", command=self.remove_from_cart, bg="#dc3545", fg="white").pack(fill="x", pady=5)
        
        # Total & Actions
        total_frame = tk.Frame(right_panel, bg="#f8f9fa", pady=20)
        total_frame.pack(fill="x", side="bottom")
        
        self.total_label = tk.Label(total_frame, text="Total: $0.00", font=("Arial", 20, "bold"), bg="#f8f9fa", fg="#28a745")
        self.total_label.pack(pady=10)
        
        tk.Button(total_frame, text="PROCESAR VENTA", command=self.process_sale, 
                 bg="#007bff", fg="white", font=("Arial", 14, "bold"), height=2).pack(fill="x", padx=20)

        # Load Data
        self.load_data()
        
    def load_data(self):
        # Clients
        self.clients = database.get_clients()
        # Create list of "Name (ID)"
        client_names = [f"{c['name']} (ID: {c['id']})" for c in self.clients]
        self.client_combo['values'] = client_names
        if client_names:
            self.client_combo.current(0)
            
        # Products
        self.products = database.get_products(active_only=True)
        self.display_products(self.products)
        
    def open_add_client(self):
        AddClientModal(self.root, on_save=self.on_client_saved)
        
    def on_client_saved(self, client_data, is_new):
        # Save to DB
        if is_new:
            database.add_client(
                client_data["name"],
                client_data["phone"],
                client_data["address"]
            )
            
        # Refresh List
        self.clients = database.get_clients()
        client_names = [f"{c['name']} (ID: {c['id']})" for c in self.clients]
        self.client_combo['values'] = client_names
        
        # Select the new client
        if self.clients:
            newest_client = max(self.clients, key=lambda x: x['id'])
            new_val = f"{newest_client['name']} (ID: {newest_client['id']})"
            self.client_combo.set(new_val)

    def filter_products(self, *args):
        query = self.search_var.get().lower()
        if not query:
            self.filtered_products = self.products
            self.display_products(self.products)
            return
            
        filtered = [
            p for p in self.products 
            if (query in p.get("code", "").lower() or 
                query in p["name"].lower() or 
                query in p["description"].lower())
        ]
        self.filtered_products = filtered
        self.display_products(filtered)
        
    def display_products(self, products):
        # Clear frame
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        if not products:
            tk.Label(self.scrollable_frame, text="No hay productos", font=("Arial", 14)).pack(pady=50)
            return
        
        # Simple 4-column grid
        cols = 4
        
        for i, product in enumerate(products):
            row = i // cols
            col = i % cols
            
            # Card with fixed size (increased height for description)
            card = tk.Frame(self.scrollable_frame, relief="raised", borderwidth=1, 
                           bg="white", width=160, height=250)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            card.grid_propagate(False)
            self.scrollable_frame.grid_columnconfigure(col, weight=1)
            
            # Image
            if product.get("image_path") and os.path.exists(product["image_path"]):
                try:
                    img = Image.open(product["image_path"])
                    img = img.resize((70, 70), Image.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    lbl = tk.Label(card, image=photo, bg="white")
                    lbl.image = photo
                    lbl.pack(pady=3)
                except:
                    tk.Label(card, text="📷", font=("Arial", 20), bg="white").pack(pady=3)
            else:
                tk.Label(card, text="📷", font=("Arial", 20), bg="white").pack(pady=3)
                
            # Info
            title = product["name"] if len(product["name"]) < 16 else product["name"][:13] + "..."
            tk.Label(card, text=title, font=("Arial", 10, "bold"), bg="white").pack()
            
            code_text = f"Cód: {product.get('code', 'N/A')}"
            tk.Label(card, text=code_text, font=("Arial", 8), fg="#666", bg="white").pack()
            
            # Description (truncated if too long)
            desc = product.get("description", "")
            if desc:
                desc_text = desc if len(desc) < 30 else desc[:27] + "..."
                tk.Label(card, text=desc_text, font=("Arial", 8), fg="#555", bg="white", wraplength=140).pack(pady=2)
            
            tk.Label(card, text=f"${product['price']:.2f}", font=("Arial", 11, "bold"), fg="green", bg="white").pack()
            tk.Label(card, text=f"Stock: {product['stock']}", font=("Arial", 8), bg="white").pack(pady=(0, 3))
            
            # Add Button
            btn = tk.Button(card, text="Agregar", bg="#007bff", fg="white", 
                           font=("Arial", 9, "bold"), relief="flat", cursor="hand2",
                           command=lambda p=product: self.add_to_cart(p))
            btn.pack(side="bottom", fill="x", padx=8, pady=5)

    def add_to_cart(self, product):
        if product["stock"] <= 0:
             messagebox.showwarning("Stock", "Producto sin stock disponible.")
             return

        # Check if already in cart
        found = False
        current_qty_in_cart = 0
        
        for item in self.cart:
            if item["product"]["id"] == product["id"]:
                current_qty_in_cart = item["quantity"]
                if current_qty_in_cart + 1 > product["stock"]:
                     messagebox.showwarning("Stock", "No hay suficiente stock.")
                     return
                item["quantity"] += 1
                item["subtotal"] = item["quantity"] * item["price"]
                found = True
                break
                
        if not found:
             self.cart.append({
                 "product": product,
                 "quantity": 1,
                 "price": product["price"],
                 "subtotal": product["price"]
             })
             
        self.update_cart_ui()
        
    def remove_from_cart(self):
        selected = self.cart_tree.selection()
        if not selected:
            return
            
        # Get index
        index = self.cart_tree.index(selected[0])
        del self.cart[index]
        self.update_cart_ui()
        
    def update_cart_ui(self):
        # Clear
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
            
        total = 0.0
        for item in self.cart:
            self.cart_tree.insert("", "end", values=(
                item["quantity"],
                item["product"]["name"],
                f"${item['price']:.2f}",
                f"${item['subtotal']:.2f}"
            ))
            total += item["subtotal"]
            
        self.total_label.config(text=f"Total: ${total:.2f}")
        
    def process_sale(self):
        if not self.cart:
            messagebox.showwarning("Carrito Vacío", "Agregue productos para procesar la venta.")
            return
            
        # Get Client
        client_str = self.client_combo.get()
        client_id = None
        if client_str:
            try:
                client_id = int(client_str.split("ID: ")[1].replace(")", ""))
            except:
                 pass
        
        payment_method = self.payment_combo.get()
        
        if payment_method == "Credito" and not client_id:
             messagebox.showwarning("Venta a Crédito", "Debe seleccionar un cliente para ventas a crédito.")
             return
             
        # Prepare Data
        items = []
        total = 0.0
        for item in self.cart:
            items.append({
                "product_id": item["product"]["id"],
                "quantity": item["quantity"],
                "price": item["price"],
                "subtotal": item["subtotal"]
            })
            total += item["subtotal"]
            
        # Save to DB
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sale_id = database.create_sale(client_id, total, items, date_str, payment_method)
        
        if sale_id:
            messagebox.showinfo("Éxito", "Venta procesada correctamente.")
            
            # Check if auto-print is enabled
            auto_print = database.get_setting("auto_print_receipt", "0")
            if auto_print == "1":
                client_name = client_str.split(" (ID:")[0] if client_str else "Consumidor Final"
                self.print_receipt(sale_id, client_name, payment_method, self.cart, total, date_str)
            
            self.cart = []
            self.update_cart_ui()
            self.load_data() # Refresh stock
        else:
            messagebox.showerror("Error", "Ocurrió un error al guardar la venta.")
    
    def print_receipt(self, sale_id, client_name, payment_method, cart_items, total, date_str):
        """Print receipt to configured printer using ESC/POS commands for 48mm paper"""
        try:
            printer_name = database.get_setting("printer_name")
            if not printer_name:
                return  # Silently skip if no printer configured
            
            # ESC/POS Commands
            ESC = '\x1B'
            GS = '\x1D'
            CENTER = ESC + 'a' + '\x01'
            LEFT = ESC + 'a' + '\x00'
            BOLD_ON = ESC + 'E' + '\x01'
            BOLD_OFF = ESC + 'E' + '\x00'
            CUT = GS + 'V' + '\x41' + '\x03'
            
            # Line separator for 48mm (approx 32 chars)
            LINE = '--------------------------------'
            
            # Build receipt
            receipt_lines = []
            
            # Header
            receipt_lines.append(CENTER + BOLD_ON + "ARAFOSHOP" + BOLD_OFF)
            receipt_lines.append(CENTER + date_str)
            receipt_lines.append(CENTER + f"Ticket: {sale_id}")
            receipt_lines.append(LEFT + LINE)
            
            # Client
            receipt_lines.append(LEFT + f"Cliente: {client_name[:20]}")
            receipt_lines.append(LEFT + LINE)
            
            # Items header
            receipt_lines.append(LEFT + BOLD_ON + "CANT PRODUCTO      SUBTOTAL" + BOLD_OFF)
            receipt_lines.append(LEFT + LINE)
            
            # Items
            for item in cart_items:
                name = item["product"]["name"]
                if len(name) > 14:
                    name = name[:11] + "..."
                
                qty = str(item['quantity'])
                subtotal = f"${item['subtotal']:.2f}"
                
                # Format: "2    Producto...    $100.00"
                line = f"{qty:<4} {name:<14} {subtotal:>10}"
                receipt_lines.append(LEFT + line)
            
            # Footer
            receipt_lines.append(LEFT + LINE)
            receipt_lines.append(LEFT + f"Metodo: {payment_method}")
            receipt_lines.append(LEFT + BOLD_ON + f"TOTAL: ${total:.2f}" + BOLD_OFF)
            receipt_lines.append(LEFT + LINE)
            receipt_lines.append(CENTER + "Gracias por su compra")
            receipt_lines.append(CENTER + "")
            receipt_lines.append("")  # Feed
            receipt_lines.append(CUT)  # Cut paper
            
            # Join all lines
            receipt_text = "\n".join(receipt_lines)
            
            # Send to printer using raw printing
            hprinter = win32print.OpenPrinter(printer_name)
            try:
                job = win32print.StartDocPrinter(hprinter, 1, ("Recibo de Venta", None, "RAW"))
                win32print.StartPagePrinter(hprinter)
                win32print.WritePrinter(hprinter, receipt_text.encode('cp437', errors='replace'))
                win32print.EndPagePrinter(hprinter)
                win32print.EndDocPrinter(hprinter)
            finally:
                win32print.ClosePrinter(hprinter)
                
        except Exception as e:
            # Don't show error to user, just log it
            print(f"Error al imprimir recibo: {e}")



if __name__ == "__main__":
    db_test = True
    root = tk.Tk()
    app = POSWindow(root)
    root.mainloop()
