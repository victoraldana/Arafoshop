import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import filedialog
import database
from PIL import Image, ImageTk
import os
import database

class InventoryWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Inventario")
        self.root.geometry("1000x800")
        self.root.state('zoomed')  # Start maximized
        
        # --- HEADER ---
        header = tk.Frame(self.root, bg="#2c3e50", height=80)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        
        # Title
        title_label = tk.Label(header, text="📦 Gestión de Inventario", 
                              font=("Arial", 18, "bold"), bg="#2c3e50", fg="white")
        title_label.pack(pady=10, anchor="w", padx=20)
        
        # Subtitle
        subtitle_label = tk.Label(header, text="Administra tus productos, stock y categorías", 
                                 font=("Arial", 10), bg="#2c3e50", fg="#bdc3c7")
        subtitle_label.pack(anchor="w", padx=20)
        
        # --- SEARCH BAR ---
        search_bar = tk.Frame(self.root, bg="#ecf0f1", height=70)
        search_bar.pack(fill="x", side="top")
        search_bar.pack_propagate(False)
        
        # Search container
        search_container = tk.Frame(search_bar, bg="#ecf0f1")
        search_container.pack(side="left", padx=20, pady=15)
        
        tk.Label(search_container, text="🔍 Buscar:", font=("Arial", 11, "bold"), 
                bg="#ecf0f1", fg="#2c3e50").pack(side="left", padx=(0, 10))
        
        search_entry = tk.Entry(search_container, font=("Arial", 12), width=30, 
                               relief="solid", borderwidth=1)
        search_entry.pack(side="left")
        
        # Category Filter container
        category_container = tk.Frame(search_bar, bg="#ecf0f1")
        category_container.pack(side="left", padx=10, pady=15)
        
        tk.Label(category_container, text="📁 Categoría:", font=("Arial", 11, "bold"),
                bg="#ecf0f1", fg="#2c3e50").pack(side="left", padx=(0, 10))
        
        self.category_var = tk.StringVar()
        
        # Load categories from database
        db_categories = database.get_categories()
        categories = ["Todas"] + db_categories
        
        self.category_combo = ttk.Combobox(category_container, textvariable=self.category_var, 
                                          values=categories, state="readonly", font=("Arial", 11), width=15)
        self.category_combo.current(0)
        self.category_combo.pack(side="left")
        self.category_combo.bind("<<ComboboxSelected>>", self.filter_products)

        # Search Var Binding
        self.search_var = tk.StringVar()
        self.search_var.trace("w", self.filter_products)
        search_entry.config(textvariable=self.search_var)

        # Add Button
        add_btn = tk.Button(search_bar, text="➕ Agregar Producto", bg="#27ae60", fg="white", 
                           font=("Arial", 11, "bold"), command=self.open_add_modal, 
                           relief="flat", padx=20, pady=8, cursor="hand2")
        add_btn.pack(side="right", padx=20, pady=15)
        
        # Import Button
        import_btn = tk.Button(search_bar, text="📄 Importar JSON", bg="#3498db", fg="white", 
                              font=("Arial", 11, "bold"), command=self.import_products, 
                              relief="flat", padx=20, pady=8, cursor="hand2")
        import_btn.pack(side="right", padx=(0, 10), pady=15)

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
        
        self.card_references = [] 
        
        # Initialize Product Data from DB
        self.load_products()

    def load_products(self):
        self.products = database.get_products()
        self.filtered_products = list(self.products)
        self.render_grid()

    def filter_products(self, *args):
        search_query = self.search_var.get().lower()
        if search_query == "buscar producto...":
            search_query = ""
            
        category_query = self.category_var.get()
        
        self.filtered_products = []
        for p in self.products:
            # Search in code, name, and description
            match_search = (search_query in p.get("code", "").lower() or 
                          search_query in p["name"].lower() or 
                          search_query in p.get("description", "").lower())
            match_category = category_query == "Todas" or p["category"] == category_query
            
            if match_search and match_category:
                self.filtered_products.append(p)
                
        self.render_grid()

    def render_grid(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        cols = 4
        for i, prod in enumerate(self.filtered_products):
            self.create_product_card(prod, i, cols)

    def create_product_card(self, prod, index, cols):
        row = index // cols
        col = index % cols
        
        # Visual cue for inactive
        bg_color = "white" if prod["active"] else "#f8f9fa"
        fg_color = "black" if prod["active"] else "#888888"
        
        card = tk.Frame(self.scrollable_frame, relief="raised", borderwidth=1, bg=bg_color)
        card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
        self.scrollable_frame.grid_columnconfigure(col, weight=1)
        
        # Image Area
        img_frame = tk.Frame(card, height=150, bg="#e0e0e0")
        img_frame.pack(fill="x")
        img_frame.pack_propagate(False) 
        
        # Load Image if exists
        img_path = prod.get("image_path") # Matches DB column name
        if img_path and os.path.exists(img_path):
            try:
                pil_img = Image.open(img_path)
                pil_img.thumbnail((200, 150))
                tk_img = ImageTk.PhotoImage(pil_img)
                self.card_references.append(tk_img) # Keep ref
                tk.Label(img_frame, image=tk_img, bg="#e0e0e0").place(relx=0.5, rely=0.5, anchor="center")
            except Exception:
                tk.Label(img_frame, text="Error IMG", bg="#e0e0e0", fg="#888").place(relx=0.5, rely=0.5, anchor="center")
        else:
            tk.Label(img_frame, text="IMG", bg="#e0e0e0", fg="#888").place(relx=0.5, rely=0.5, anchor="center")
        
        if not prod["active"]:
            tk.Label(img_frame, text="INACTIVO", bg="#ff4444", fg="white", font=("Arial", 10, "bold"), padx=5).place(relx=1.0, rely=0.0, anchor="ne")

        # Info Area
        info_frame = tk.Frame(card, bg=bg_color, padx=10, pady=10)
        info_frame.pack(fill="both", expand=True)
        
        tk.Label(info_frame, text=prod["name"], font=("Arial", 12, "bold"), bg=bg_color, fg=fg_color, anchor="w").pack(fill="x")
        
        # Display product code
        code_label = tk.Label(info_frame, text=f"Código: {prod.get('code', 'N/A')}", font=("Arial", 9), fg="#666", bg=bg_color, anchor="w")
        code_label.pack(fill="x", pady=(2,0))
        
        price_color = "#28a745" if prod["active"] else "#888888"
        tk.Label(info_frame, text=f"${prod['price']:.2f}", font=("Arial", 11, "bold"), fg=price_color, bg=bg_color, anchor="w").pack(fill="x")
        
        desc = prod.get("description", "")
        tk.Label(info_frame, text=desc, font=("Arial", 10), fg="#666", bg=bg_color, wraplength=180, justify="left", anchor="w").pack(fill="x", pady=(5,0))
        
        # Edit Button
        tk.Button(info_frame, text="Editar", bg="#007bff", fg="white", font=("Arial", 9),
                  command=lambda p=prod: self.open_edit_modal(p)).pack(fill="x", pady=(10, 0))

    def on_window_resize(self, event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def open_add_modal(self):
        AddProductModal(self.root, on_save=self.on_save_product)

    def open_edit_modal(self, product):
        AddProductModal(self.root, product_data=product, on_save=self.on_save_product)

    def on_save_product(self, product_data, is_new):
        if is_new:
            success, error_msg = database.add_product(
                product_data["code"],
                product_data["name"],
                product_data["price"],
                product_data["desc"],
                product_data["category"],
                product_data["stock"],
                product_data["active"],
                product_data["img"]
            )
            if not success:
                messagebox.showerror("Error", error_msg)
                return
        else:
            success, error_msg = database.update_product(
                product_data["id"],
                product_data["code"],
                product_data["name"],
                product_data["price"],
                product_data["desc"],
                product_data["category"],
                product_data["stock"],
                product_data["active"],
                product_data["img"]
            )
            if not success:
                messagebox.showerror("Error", error_msg)
                return
        
        # Refresh grid
        self.load_products()
        
        # Refresh category filter to show new categories
        db_categories = database.get_categories()
        categories = ["Todas"] + db_categories
        self.category_combo['values'] = categories
        
        self.filter_products()
    
    def import_products(self):
        """Open file dialog and import products from JSON"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar archivo JSON",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not file_path:
            return  # User cancelled
        
        # Show confirmation
        if not messagebox.askyesno("Confirmar Importación", 
                                   "¿Desea importar productos desde este archivo?\n\n"
                                   "Los productos con códigos duplicados no se importarán."):
            return
        
        # Import products
        from json_import_helper import import_products_from_json
        success_count, error_count, errors = import_products_from_json(file_path)
        
        # Show results
        if error_count == 0:
            messagebox.showinfo("Importación Exitosa", 
                              f"Se importaron {success_count} productos correctamente.")
        else:
            error_msg = f"Importación completada:\n\n"
            error_msg += f"✅ Exitosos: {success_count}\n"
            error_msg += f"❌ Errores: {error_count}\n\n"
            
            if errors:
                error_msg += "Primeros errores:\n"
                for error in errors[:5]:  # Show first 5 errors
                    error_msg += f"• {error}\n"
                if len(errors) > 5:
                    error_msg += f"\n... y {len(errors) - 5} errores más"
            
            if success_count > 0:
                messagebox.showwarning("Importación Parcial", error_msg)
            else:
                messagebox.showerror("Error de Importación", error_msg)
        
        # Refresh view
        self.load_products()
        self.filter_products()


class AddProductModal:
    def __init__(self, parent, product_data=None, on_save=None):
        self.window = tk.Toplevel(parent)
        self.product_data = product_data
        self.on_save = on_save
        
        title = "Editar Producto" if product_data else "Agregar Producto"
        self.window.title(title)
        self.window.geometry("500x650")
        self.window.transient(parent)
        self.window.grab_set()
        
        # Center
        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_w = parent.winfo_width()
        parent_h = parent.winfo_height()
        self.window.geometry("+{}+{}".format(parent_x + int(parent_w/2 - 250), parent_y + int(parent_h/2 - 325)))

        self.create_form()

    def create_form(self):
        padding = 20
        
        # Code
        tk.Label(self.window, text="Código del Producto *").pack(anchor="w", padx=padding, pady=(20, 5))
        self.code_entry = tk.Entry(self.window, font=("Arial", 11))
        self.code_entry.pack(fill="x", padx=padding)
        
        # Name
        tk.Label(self.window, text="Nombre del Producto *").pack(anchor="w", padx=padding, pady=(15, 5))
        self.name_entry = tk.Entry(self.window, font=("Arial", 11))
        self.name_entry.pack(fill="x", padx=padding)

        # Description
        tk.Label(self.window, text="Descripción").pack(anchor="w", padx=padding, pady=(15, 5))
        self.desc_text = tk.Text(self.window, height=3, font=("Arial", 10))
        self.desc_text.pack(fill="x", padx=padding)

        # Price and Stock Row
        row1 = tk.Frame(self.window)
        row1.pack(fill="x", padx=padding, pady=15)
        
        tk.Label(row1, text="Precio *").pack(side="left")
        self.price_spin = tk.Spinbox(row1, from_=0.0, to=100000.0, increment=0.1, format="%.2f", width=10)
        self.price_spin.pack(side="left", padx=(5, 20))

        tk.Label(row1, text="Stock *").pack(side="left")
        self.stock_spin = tk.Spinbox(row1, from_=0, to=10000, width=10)
        self.stock_spin.pack(side="left", padx=5)

        # Category (Hybrid)
        tk.Label(self.window, text="Categoría").pack(anchor="w", padx=padding, pady=(0, 5))
        
        cat_frame = tk.Frame(self.window)
        cat_frame.pack(fill="x", padx=padding)
        
        # Load categories from database
        self.categories = database.get_categories()
        self.cat_combo = ttk.Combobox(cat_frame, values=self.categories, state="readonly")
        self.cat_combo.pack(side="left", fill="x", expand=True)
        # Default
        if not self.product_data:
            if self.categories:
                self.cat_combo.current(0)
        
        self.new_cat_btn = tk.Button(cat_frame, text="Nueva", command=self.toggle_new_category, font=("Arial", 9))
        self.new_cat_btn.pack(side="left", padx=5)
        
        self.cat_entry = tk.Entry(cat_frame) # Hidden initially
        self.is_new_cat = False

        # Image
        tk.Label(self.window, text="Imagen").pack(anchor="w", padx=padding, pady=(15, 5))
        img_btn = tk.Button(self.window, text="Seleccionar Archivo...", command=self.select_image)
        img_btn.pack(anchor="w", padx=padding)
        self.img_path_label = tk.Label(self.window, text="Ningún archivo seleccionado", fg="#666", font=("Arial", 9))
        self.img_path_label.pack(anchor="w", padx=padding)
        
        # Status (Active/Inactive)
        self.active_var = tk.BooleanVar(value=True)
        chk_active = tk.Checkbutton(self.window, text="Producto Activo", variable=self.active_var, font=("Arial", 11))
        chk_active.pack(anchor="w", padx=padding, pady=10)

        # Submit
        btn_text = "Actualizar Producto" if self.product_data else "Guardar Producto"
        submit_btn = tk.Button(self.window, text=btn_text, bg="#28a745", fg="white", 
                               font=("Arial", 12, "bold"), height=2, command=self.save_product)
        submit_btn.pack(fill="x", padx=padding, pady=20, side="bottom")

        # PRE-FILL DATA
        if self.product_data:
            self.code_entry.insert(0, self.product_data.get("code", ""))
            self.name_entry.insert(0, self.product_data["name"])
            self.desc_text.insert("1.0", self.product_data.get("description", "")) # Safe get
            
            self.price_spin.delete(0, "end")
            self.price_spin.insert(0, self.product_data["price"])
            
            self.stock_spin.delete(0, "end")
            self.stock_spin.insert(0, self.product_data["stock"])
            
            cat = self.product_data["category"]
            if cat in self.categories:
                self.cat_combo.set(cat)
            else:
                self.toggle_new_category()
                self.cat_entry.insert(0, cat)
                
            self.active_var.set(self.product_data["active"])
            
            img_path = self.product_data.get("image_path")
            if img_path:
                 self.img_path_label.config(text=os.path.basename(img_path))
                 self.selected_image_path = img_path

    def toggle_new_category(self):
        if not self.is_new_cat:
            self.cat_combo.pack_forget()
            self.cat_entry.pack(side="left", fill="x", expand=True)
            self.new_cat_btn.config(text="Cancelar")
            self.is_new_cat = True
            self.cat_entry.focus()  # Focus on entry for immediate typing
        else:
            self.cat_entry.delete(0, "end")  # Clear entry
            self.cat_entry.pack_forget()
            self.cat_combo.pack(side="left", fill="x", expand=True)
            self.new_cat_btn.config(text="Nueva")
            self.is_new_cat = False

    def select_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")])
        if file_path:
            self.img_path_label.config(text=os.path.basename(file_path))
            self.selected_image_path = file_path

    def save_product(self):
        # Gather data
        code = self.code_entry.get().strip()
        name = self.name_entry.get().strip()
        desc = self.desc_text.get("1.0", "end-1c").strip()
        try:
            price = float(self.price_spin.get())
            stock = int(self.stock_spin.get())
        except ValueError:
            messagebox.showerror("Error", "Precio y Stock deben ser números válidos")
            return

        # Validations
        if not code:
            messagebox.showerror("Error", "El código del producto es obligatorio")
            return
            
        if not name:
            messagebox.showerror("Error", "El nombre es obligatorio")
            return
            
        category = self.cat_entry.get().strip() if self.is_new_cat else self.cat_combo.get()
        if not category:
             messagebox.showerror("Error", "La categoría es obligatoria")
             return
        
        # If it's a new category, save it to database
        if self.is_new_cat:
            success, error_msg = database.add_category(category)
            if not success:
                messagebox.showerror("Error", error_msg)
                return

        active = self.active_var.get()
        
        # Get image path
        img = getattr(self, 'selected_image_path', None)
        # Keep old image if editing and no new one selected
        if self.product_data and not img:
            img = self.product_data.get("image_path")

        # New data object
        new_data = {
            "code": code,
            "name": name,
            "price": price,
            "desc": desc,
            "category": category,
            "stock": stock,
            "active": active,
            "img": img 
        }
        
        is_new = self.product_data is None
        if not is_new:
            new_data["id"] = self.product_data["id"]

        if self.on_save:
            self.on_save(new_data, is_new)
            
        self.window.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = InventoryWindow(root)
    root.mainloop()
