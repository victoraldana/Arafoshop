import tkinter as tk
from tkinter import ttk, messagebox
import database
from datetime import datetime, date
from tkcalendar import DateEntry

class ExpensesWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Gestión de Gastos")
        self.root.geometry("900x650") # Slightly wider for dates
        self.root.state('zoomed')  # Start maximized
        
        # --- HEADER ---
        header = tk.Frame(self.root, bg="#e67e22", height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="📊 Gestión de Gastos", 
                font=("Arial", 18, "bold"), bg="#e67e22", fg="white").pack(pady=10, anchor="w", padx=20)
        tk.Label(header, text="Registra y controla los gastos del negocio", 
                font=("Arial", 10), bg="#e67e22", fg="#fdebd0").pack(anchor="w", padx=20)
        
        # --- FILTERS BAR ---
        top_bar = tk.Frame(self.root, bg="#ecf0f1", height=70)
        top_bar.pack(fill="x", side="top", pady=(0, 10))
        top_bar.pack_propagate(False)
        
        # Filter Frame
        filter_frame = tk.Frame(top_bar, bg="#ecf0f1")
        filter_frame.pack(side="left", padx=20, pady=15)
        
        # Enabled Checkbox (to allow showing ALL or filtered)
        self.filter_enabled = tk.BooleanVar(value=True)
        tk.Checkbutton(filter_frame, text="📅 Filtrar por Fecha:", variable=self.filter_enabled, bg="#ecf0f1", 
                       font=("Arial", 10, "bold"), fg="#2c3e50", command=self.toggle_filters).pack(side="left", padx=5)

        tk.Label(filter_frame, text="Desde:", bg="#ecf0f1", font=("Arial", 9)).pack(side="left", padx=5)
        self.date_from = DateEntry(filter_frame, width=12, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.date_from.pack(side="left")
        
        tk.Label(filter_frame, text="Hasta:", bg="#ecf0f1", font=("Arial", 9)).pack(side="left", padx=5)
        self.date_to = DateEntry(filter_frame, width=12, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.date_to.pack(side="left")
        
        # Set default dates: 1st of month to Today
        today = date.today()
        first = today.replace(day=1)
        self.date_from.set_date(first)
        self.date_to.set_date(today)
        
        filter_btn = tk.Button(filter_frame, text="Aplicar", command=self.load_expenses, bg="#3498db", fg="white", 
                              font=("Arial", 9), relief="flat", padx=15, cursor="hand2")
        filter_btn.pack(side="left", padx=10)
        
        # --- TOTAL CARD (IN SAME ROW) ---
        total_container = tk.Frame(top_bar, bg="#ecf0f1")
        total_container.pack(side="left", padx=20, pady=15)
        
        card = tk.Frame(total_container, bg="white", relief="solid", borderwidth=2)
        card.pack()
        
        card_inner = tk.Frame(card, bg="white", padx=20, pady=10)
        card_inner.pack()
        
        tk.Label(card_inner, text="💰 Total Mostrado:", font=("Arial", 12, "bold"), 
                bg="white", fg="#555").grid(row=0, column=0, sticky="e", padx=(0, 10))
        
        self.total_label = tk.Label(card_inner, text="$0.00", font=("Arial", 18, "bold"), 
                                    bg="white", fg="#e74c3c")
        self.total_label.grid(row=0, column=1, sticky="w")

        # Add Button
        add_btn = tk.Button(top_bar, text="➕ Nuevo Gasto", bg="#27ae60", fg="white", 
                            font=("Arial", 11, "bold"), command=self.open_add_modal, 
                            relief="flat", padx=20, pady=8, cursor="hand2")
        add_btn.pack(side="right", padx=20, pady=15)

        # --- MAIN CONTENT (TREEVIEW) ---
        tree_frame = tk.Frame(self.root)
        tree_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side="right", fill="y")
        
        # Treeview
        columns = ("id", "date", "concept", "amount")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", yscrollcommand=scrollbar.set)
        
        # Headers
        self.tree.heading("id", text="ID")
        self.tree.heading("date", text="Fecha")
        self.tree.heading("concept", text="Concepto")
        self.tree.heading("amount", text="Monto")
        
        # Columns config
        self.tree.column("id", width=50, anchor="center")
        self.tree.column("date", width=120, anchor="center")
        self.tree.column("concept", width=400, anchor="w")
        self.tree.column("amount", width=120, anchor="e")
        
        self.tree.pack(fill="both", expand=True)
        scrollbar.config(command=self.tree.yview)
        
        # Bind double click to edit
        self.tree.bind("<Double-1>", self.on_double_click)

        # Apply initial state
        self.toggle_filters()
        
        # Load Data
        self.load_expenses()
    
    def toggle_filters(self):
        state = "normal" if self.filter_enabled.get() else "disabled"
        self.date_from.configure(state=state)
        self.date_to.configure(state=state)
        # Reload to apply change immediately? Optional. Let's wait for "Aplicar" or do it now.
        # User might want to toggle and then click filter.
        # Let's auto-refresh for better UX.
        self.load_expenses()

    def load_expenses(self):
        # Clear existing
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        all_expenses = database.get_expenses()
        filtered_expenses = []
        
        # Get dates as strings YYYY-MM-DD
        d_from = self.date_from.get_date() # This returns a date object
        d_to = self.date_to.get_date()
        
        use_filter = self.filter_enabled.get()
        
        total_amount = 0.0
        
        for e in all_expenses:
            # e["date"] is a string 'YYYY-MM-DD'
            # Convert to date obj for accurate comparison
            # Or just compare strings if format matches? 'YYYY-MM-DD' compares correctly as string.
            # But let's be safe. database date should be YYYY-MM-DD.
            
            exp_date_str = e["date"]
            
            include = True
            
            if use_filter:
                # Compare strings or objects. 
                # e['date'] is string. d_from is date object.
                # Convert d_from/d_to to string
                str_from = d_from.strftime("%Y-%m-%d")
                str_to = d_to.strftime("%Y-%m-%d")
                
                if exp_date_str < str_from:
                    include = False
                if exp_date_str > str_to:
                    include = False
                
            if include:
                filtered_expenses.append(e)
                total_amount += e["amount"]
                
        # Update Tree
        for e in filtered_expenses:
            self.tree.insert("", "end", values=(e["id"], e["date"], e["concept"], f"${e['amount']:.2f}"))
            
        # Update Total
        self.total_label.config(text=f"${total_amount:.2f}")

    def on_double_click(self, event):
        item = self.tree.selection()
        if not item:
            return
        
        values = self.tree.item(item, "values")
        amount_val = values[3].replace("$", "")
        
        expense_data = {
            "id": values[0],
            "date": values[1],
            "concept": values[2],
            "amount": amount_val
        }
        
        AddExpenseModal(self.root, expense_data=expense_data, on_save=self.on_save_expense)

    def open_add_modal(self):
        AddExpenseModal(self.root, on_save=self.on_save_expense)

    def on_save_expense(self, expense_data):
        if "id" in expense_data:
            # Handle delete flag hack (if I used it, but I implemented deletion inside modal direct db call)
            # Actually, the modal calls delete_expense then calls self.on_delete... 
            # I need to handle that. 
            pass 
        
        # Since logic is: Modal calls db.add/update/delete then calls this callback?
        # In my modal code below, I call db directly. 
        # So I just need to refresh here.
        # But wait, in previous version I passed data back and called db HERE.
        # In this version I will follow that pattern: Modal acts as form, Parent acts as Controller.
        # EXCEPT for delete which I did directly in modal last time.
        # I'll enable DB calls here to be consistent. 
        
        # Check if it has a 'deleted' flag (I'll add this to modal logic)
        if expense_data.get("deleted"):
            database.delete_expense(expense_data["id"])
        elif "id" in expense_data:
             database.update_expense(
                expense_data["id"],
                float(expense_data["amount"]),
                expense_data["concept"],
                expense_data["date"]
            )
        else:
            database.add_expense(
                float(expense_data["amount"]),
                expense_data["concept"],
                expense_data["date"]
            )
        
        self.load_expenses()

class AddExpenseModal:
    def __init__(self, parent, expense_data=None, on_save=None):
        self.window = tk.Toplevel(parent)
        self.expense_data = expense_data
        self.on_save = on_save
        
        title = "Editar Gasto" if expense_data else "Registrar Gasto"
        self.window.title(title)
        self.window.geometry("400x350")
        self.window.transient(parent)
        self.window.grab_set()
        
        # Center
        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_w = parent.winfo_width()
        parent_h = parent.winfo_height()
        self.window.geometry("+{}+{}".format(parent_x + int(parent_w/2 - 200), parent_y + int(parent_h/2 - 175)))

        self.create_form()

    def create_form(self):
        padding = 20
        
        # Date
        tk.Label(self.window, text="Fecha *").pack(anchor="w", padx=padding, pady=(20, 5))
        # Use DateEntry
        self.date_entry = DateEntry(self.window, width=12, background='darkblue', foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.date_entry.pack(fill="x", padx=padding)
        
        # Default/Pre-fill
        if self.expense_data:
            # Parse string YYYY-MM-DD to date obj
            try:
                dt_obj = datetime.strptime(self.expense_data["date"], "%Y-%m-%d").date()
                self.date_entry.set_date(dt_obj)
            except:
                pass # Fallback to today
        else:
            self.date_entry.set_date(date.today())

        # Concept
        tk.Label(self.window, text="Concepto *").pack(anchor="w", padx=padding, pady=(15, 5))
        self.concept_entry = tk.Entry(self.window, font=("Arial", 11))
        self.concept_entry.pack(fill="x", padx=padding)

        # Amount
        tk.Label(self.window, text="Monto *").pack(anchor="w", padx=padding, pady=(15, 5))
        self.amount_entry = tk.Entry(self.window, font=("Arial", 11))
        self.amount_entry.pack(fill="x", padx=padding)

        # Buttons
        if self.expense_data:
            btn_frame = tk.Frame(self.window)
            btn_frame.pack(fill="x", padx=padding, pady=10, side="bottom")
            
            del_btn = tk.Button(btn_frame, text="Eliminar", bg="#ff4444", fg="white", 
                                font=("Arial", 10), command=self.delete_expense)
            del_btn.pack(side="left")
            
            save_btn = tk.Button(btn_frame, text="Actualizar", bg="#28a745", fg="white", 
                                 font=("Arial", 11, "bold"), command=self.save_expense)
            save_btn.pack(side="right", fill="x", expand=True, padx=(10, 0))
        else:
            save_btn = tk.Button(self.window, text="Guardar Gasto", bg="#28a745", fg="white", 
                                font=("Arial", 12, "bold"), command=self.save_expense)
            save_btn.pack(fill="x", padx=padding, pady=30, side="bottom")

        # PRE-FILL Text Fields
        if self.expense_data:
            self.concept_entry.insert(0, self.expense_data["concept"])
            self.amount_entry.insert(0, self.expense_data["amount"])

    def delete_expense(self):
        if messagebox.askyesno("Confirmar", "¿Estás seguro de eliminar este gasto?"):
            # Return with deleted flag
            if self.on_save:
                self.on_save({"id": self.expense_data["id"], "deleted": True})
            self.window.destroy()
            
    def save_expense(self):
        # get_date() returns date object, we need string YYYY-MM-DD
        date_val = self.date_entry.get_date()
        date_str = date_val.strftime("%Y-%m-%d")
        
        concept = self.concept_entry.get().strip()
        amount_str = self.amount_entry.get().strip()
        
        if not concept or not amount_str:
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
            
        try:
            amount = float(amount_str)
        except ValueError:
            messagebox.showerror("Error", "El monto debe ser un número válido")
            return
            
        data = {
            "date": date_str,
            "concept": concept,
            "amount": amount
        }
        
        if self.expense_data:
            data["id"] = self.expense_data["id"]
            
        if self.on_save:
            self.on_save(data)
            
        self.window.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpensesWindow(root)
    root.mainloop()
