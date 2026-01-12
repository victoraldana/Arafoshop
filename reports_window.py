import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import database
from datetime import datetime, date

class ReportsWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Reportes")
        self.root.geometry("900x700")
        
        # Center
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = int((screen_width/2) - (900/2))
        y = int((screen_height/2) - (700/2))
        self.root.geometry(f"900x700+{x}+{y}")
        self.root.state('zoomed')  # Start maximized
        
        # Top Panel: Filters
        filter_frame = tk.LabelFrame(self.root, text="Filtros", padx=10, pady=10, bg="#f8f9fa")
        filter_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(filter_frame, text="Desde:", bg="#f8f9fa").pack(side="left", padx=5)
        self.start_date = DateEntry(filter_frame, width=12, background='darkblue',
                                    foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.start_date.pack(side="left", padx=5)
        
        tk.Label(filter_frame, text="Hasta:", bg="#f8f9fa").pack(side="left", padx=5)
        self.end_date = DateEntry(filter_frame, width=12, background='darkblue',
                                  foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd')
        self.end_date.pack(side="left", padx=5)
        
        tk.Button(filter_frame, text="Generar Reporte", command=self.generate_report, 
                  bg="#007bff", fg="white").pack(side="left", padx=20)
                  
        # Tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Tab 1: Cash Report (Caja)
        self.tab_cash = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.tab_cash, text="Reporte de Caja")
        
        # Tab 2: Inventory Sales
        self.tab_inventory = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.tab_inventory, text="Reporte de Inventario")
        
        # Tab 3: Detailed Sales
        self.tab_detailed = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.tab_detailed, text="Ventas Detalladas")
        
        # Tab 4: Inventory Existence
        self.tab_existence = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.tab_existence, text="Existencia Inventario")
        
        # Tab 5: Detailed Expenses
        self.tab_expenses = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.tab_expenses, text="Gastos Detallados")
        
        # Tab 6: Receivables Report
        self.tab_receivables = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.tab_receivables, text="Ventas por Cobrar")
        
        self.setup_cash_tab()
        self.setup_inventory_tab()
        self.setup_detailed_tab()
        self.setup_existence_tab()
        self.setup_expenses_tab()
        self.setup_receivables_tab()
        
        # Initial Load for Existence (Snapshot)
        self.refresh_existence()
        
    def setup_cash_tab(self):
        # Summary Card (Balance)
        self.balance_card = tk.Frame(self.tab_cash, bg="#f8f9fa", relief="ridge", borderwidth=1, padx=20, pady=10)
        self.balance_card.pack(pady=20, fill="x", padx=20)
        
        tk.Label(self.balance_card, text="Flujo de Caja Neto (Ingresos Reales - Gastos)", 
                 font=("Arial", 14), bg="#f8f9fa").pack()
        self.lbl_balance = tk.Label(self.balance_card, text="$0.00", font=("Arial", 24, "bold"), fg="#28a745", bg="#f8f9fa")
        self.lbl_balance.pack()
        
        # Details Grid
        details_frame = tk.Frame(self.tab_cash, bg="#ffffff")
        details_frame.pack(fill="both", expand=True, padx=20)
        
        # Income Column
        income_frame = tk.LabelFrame(details_frame, text="Ingresos (Ventas + Abonos)", padx=10, pady=10, bg="#ffffff")
        income_frame.grid(row=0, column=0, sticky="nsew", padx=10)
        
        self.lbl_cash_sales = tk.Label(income_frame, text="Ventas Efectivo: $0.00", font=("Arial", 11), bg="#ffffff")
        self.lbl_cash_sales.pack(anchor="w")
        
        self.lbl_card_sales = tk.Label(income_frame, text="Ventas Tarjeta: $0.00", font=("Arial", 11), bg="#ffffff")
        self.lbl_card_sales.pack(anchor="w")

        self.lbl_transfer_sales = tk.Label(income_frame, text="Ventas Transferencia: $0.00", font=("Arial", 11), bg="#ffffff")
        self.lbl_transfer_sales.pack(anchor="w")
        
        self.lbl_abonos = tk.Label(income_frame, text="Abonos Cuentas por Cobrar: $0.00", font=("Arial", 11), bg="#ffffff", fg="blue")
        self.lbl_abonos.pack(anchor="w", pady=5)
        
        tk.Frame(income_frame, height=2, bg="#ccc").pack(fill="x", pady=5)
        
        self.lbl_total_income = tk.Label(income_frame, text="Total Ingresos Reales: $0.00", font=("Arial", 12, "bold"), bg="#ffffff")
        self.lbl_total_income.pack(anchor="w")
        
        # Expense Column
        expense_frame = tk.LabelFrame(details_frame, text="Egresos y Otros", padx=10, pady=10, bg="#ffffff")
        expense_frame.grid(row=0, column=1, sticky="nsew", padx=10)
        
        self.lbl_expenses = tk.Label(expense_frame, text="Gastos Operativos: $0.00", font=("Arial", 11), bg="#ffffff", fg="red")
        self.lbl_expenses.pack(anchor="w")
        
        tk.Label(expense_frame, text="---", bg="#ffffff").pack(anchor="w")
        
        self.lbl_credit_sales = tk.Label(expense_frame, text="Ventas a Crédito (Por Cobrar): $0.00", font=("Arial", 11), bg="#ffffff", fg="#ffc107")
        self.lbl_credit_sales.pack(anchor="w")
        
        details_frame.grid_columnconfigure(0, weight=1)
        details_frame.grid_columnconfigure(1, weight=1)
        
        # Telegram Button
        tk.Button(self.tab_cash, text="📤 Enviar a Telegram", command=self.send_cash_report_telegram,
                  bg="#0088cc", fg="white", font=("Arial", 11, "bold")).pack(pady=10)
        
    def setup_inventory_tab(self):
        columns = ("product", "quantity", "revenue")
        self.tree_inv = ttk.Treeview(self.tab_inventory, columns=columns, show="headings")
        self.tree_inv.heading("product", text="Producto")
        self.tree_inv.heading("quantity", text="Cantidad Vendida")
        self.tree_inv.heading("revenue", text="Ingresos Generados")
        
        self.tree_inv.column("product", width=300)
        self.tree_inv.column("quantity", width=100, anchor="center")
        self.tree_inv.column("revenue", width=150, anchor="e")
        
        self.tree_inv.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Telegram Button
        tk.Button(self.tab_inventory, text="📤 Enviar a Telegram", command=self.send_inventory_report_telegram,
                  bg="#0088cc", fg="white", font=("Arial", 11, "bold")).pack(pady=10)
        
    def setup_detailed_tab(self):
        # Treeview
        columns = ("id", "date", "client", "method", "total")
        self.tree_sales = ttk.Treeview(self.tab_detailed, columns=columns, show="headings")
        self.tree_sales.heading("id", text="ID")
        self.tree_sales.heading("date", text="Fecha")
        self.tree_sales.heading("client", text="Cliente")
        self.tree_sales.heading("method", text="Método")
        self.tree_sales.heading("total", text="Total")
        
        self.tree_sales.column("id", width=50, anchor="center")
        self.tree_sales.column("date", width=150, anchor="center")
        self.tree_sales.column("client", width=200)
        self.tree_sales.column("method", width=100, anchor="center")
        self.tree_sales.column("total", width=100, anchor="e")
        
        self.tree_sales.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Details Button
        button_frame = tk.Frame(self.tab_detailed, bg="#ffffff")
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Ver Detalles de Venta", command=self.show_sale_details,
                  bg="#17a2b8", fg="white").pack(side="left", padx=5)
        
        tk.Button(button_frame, text="📤 Enviar a Telegram", command=self.send_sales_report_telegram,
                  bg="#0088cc", fg="white", font=("Arial", 11, "bold")).pack(side="left", padx=5)

    def setup_existence_tab(self):
        # Summary Card (Total Value)
        self.existence_card = tk.Frame(self.tab_existence, bg="#f8f9fa", relief="ridge", borderwidth=1, padx=20, pady=10)
        self.existence_card.pack(pady=20, fill="x", padx=20)
        
        tk.Label(self.existence_card, text="Valor Total del Inventario", 
                 font=("Arial", 14), bg="#f8f9fa").pack()
        self.lbl_inventory_value = tk.Label(self.existence_card, text="$0.00", font=("Arial", 24, "bold"), fg="#28a745", bg="#f8f9fa")
        self.lbl_inventory_value.pack()
        self.lbl_total_items = tk.Label(self.existence_card, text="0 Productos en Total", font=("Arial", 11), bg="#f8f9fa")
        self.lbl_total_items.pack()

        # Treeview
        columns = ("name", "category", "stock", "price", "total_val")
        self.tree_existence = ttk.Treeview(self.tab_existence, columns=columns, show="headings")
        self.tree_existence.heading("name", text="Producto")
        self.tree_existence.heading("category", text="Categoría")
        self.tree_existence.heading("stock", text="Stock")
        self.tree_existence.heading("price", text="Precio Unit.")
        self.tree_existence.heading("total_val", text="Valor Total")
        
        self.tree_existence.column("name", width=250)
        self.tree_existence.column("category", width=100)
        self.tree_existence.column("stock", width=80, anchor="center")
        self.tree_existence.column("price", width=80, anchor="e")
        self.tree_existence.column("total_val", width=100, anchor="e")
        
        self.tree_existence.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Telegram Button
        tk.Button(self.tab_existence, text="📤 Enviar a Telegram", command=self.send_existence_report_telegram,
                  bg="#0088cc", fg="white", font=("Arial", 11, "bold")).pack(pady=10)

    def setup_expenses_tab(self):
        # Treeview
        columns = ("id", "date", "concept", "amount")
        self.tree_expenses = ttk.Treeview(self.tab_expenses, columns=columns, show="headings")
        self.tree_expenses.heading("id", text="ID")
        self.tree_expenses.heading("date", text="Fecha")
        self.tree_expenses.heading("concept", text="Concepto")
        self.tree_expenses.heading("amount", text="Monto")
        
        self.tree_expenses.column("id", width=50, anchor="center")
        self.tree_expenses.column("date", width=150, anchor="center")
        self.tree_expenses.column("concept", width=400)
        self.tree_expenses.column("amount", width=100, anchor="e")
        
        self.tree_expenses.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Telegram Button
        tk.Button(self.tab_expenses, text="📤 Enviar a Telegram", command=self.send_expenses_report_telegram,
                  bg="#0088cc", fg="white", font=("Arial", 11, "bold")).pack(pady=10)

    def setup_receivables_tab(self):
        # Treeview - grouped by client
        columns = ("client", "num_sales", "total", "paid", "remaining", "first_date")
        self.tree_receivables = ttk.Treeview(self.tab_receivables, columns=columns, show="headings")
        self.tree_receivables.heading("client", text="Cliente")
        self.tree_receivables.heading("num_sales", text="# Ventas")
        self.tree_receivables.heading("total", text="Total Deuda")
        self.tree_receivables.heading("paid", text="Abonado")
        self.tree_receivables.heading("remaining", text="Restante")
        self.tree_receivables.heading("first_date", text="Primera Venta")
        
        self.tree_receivables.column("client", width=250)
        self.tree_receivables.column("num_sales", width=80, anchor="center")
        self.tree_receivables.column("total", width=100, anchor="e")
        self.tree_receivables.column("paid", width=100, anchor="e")
        self.tree_receivables.column("remaining", width=100, anchor="e")
        self.tree_receivables.column("first_date", width=120, anchor="center")
        
        self.tree_receivables.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Telegram Button
        tk.Button(self.tab_receivables, text="📤 Enviar a Telegram", command=self.send_receivables_report_telegram,
                  bg="#0088cc", fg="white", font=("Arial", 11, "bold")).pack(pady=10)

    def refresh_existence(self):
        data = database.get_inventory_stats()
        
        # Update Card
        self.lbl_inventory_value.config(text=f"${data['total_value']:.2f}")
        self.lbl_total_items.config(text=f"{data['total_items']} Unidades en Stock")
        
        # Update Tree
        for item in self.tree_existence.get_children():
            self.tree_existence.delete(item)
            
        for p in data["products"]:
            self.tree_existence.insert("", "end", values=(
                p["name"],
                p["category"],
                p["stock"],
                f"${p['price']:.2f}",
                f"${p['total_value']:.2f}"
            ))

    def generate_report(self):
        start = self.start_date.get_date()
        end = self.end_date.get_date()
        
        # Financial Report
        fin_data = database.get_financial_report(str(start), str(end))
        self.update_financial_ui(fin_data)
        
        # Inventory Report
        inv_data = database.get_product_sales_report(str(start), str(end))
        self.update_inventory_ui(inv_data)
        
        # Detailed Sales Report
        sales_data = database.get_sales_list(str(start), str(end))
        self.update_detailed_ui(sales_data)
        
        # Detailed Expenses Report
        expenses_data = database.get_expenses_report(str(start), str(end))
        self.update_expenses_ui(expenses_data)
        
        # Receivables Report
        receivables_data = database.get_receivables_report(str(start), str(end))
        self.update_receivables_ui(receivables_data)
        
        # Existence Report (Always refresh)
        self.refresh_existence()
        
    def update_detailed_ui(self, data):
        for item in self.tree_sales.get_children():
            self.tree_sales.delete(item)
            
        for row in data:
            client = row["client_name"] if row["client_name"] else "Consumidor Final"
            self.tree_sales.insert("", "end", values=(
                row["id"],
                row["date"],
                client,
                row["payment_method"],
                f"${row['total']:.2f}"
            ))

    def update_expenses_ui(self, data):
        for item in self.tree_expenses.get_children():
            self.tree_expenses.delete(item)
            
        for row in data:
            self.tree_expenses.insert("", "end", values=(
                row["id"],
                row["date"],
                row["concept"],
                f"${row['amount']:.2f}"
            ))

    def update_receivables_ui(self, data):
        for item in self.tree_receivables.get_children():
            self.tree_receivables.delete(item)
            
        for row in data:
            self.tree_receivables.insert("", "end", values=(
                row["client_name"],
                row["num_sales"],
                f"${row['total_amount']:.2f}",
                f"${row['total_paid']:.2f}",
                f"${row['total_remaining']:.2f}",
                row["first_sale_date"][:10]
            ))

    def show_sale_details(self):
        selected = self.tree_sales.selection()
        if not selected:
            messagebox.showwarning("Selección", "Seleccione una venta para ver detalles.")
            return
            
        item = self.tree_sales.item(selected[0])
        sale_id = item["values"][0]
        date_val = item["values"][1]
        client_val = item["values"][2]
        method_val = item["values"][3]
        total_val = item["values"][4]
        
        # Create Modal
        modal = tk.Toplevel(self.root)
        modal.title(f"Detalles de Venta #{sale_id}")
        modal.geometry("600x400")
        
        # Header
        header = tk.Frame(modal, padx=20, pady=10)
        header.pack(fill="x")
        tk.Label(header, text=f"Venta #{sale_id}", font=("Arial", 16, "bold")).pack(anchor="w")
        tk.Label(header, text=f"Fecha: {date_val}").pack(anchor="w")
        tk.Label(header, text=f"Cliente: {client_val}").pack(anchor="w")
        tk.Label(header, text=f"Método de Pago: {method_val}").pack(anchor="w")
        
        # Items Table
        columns = ("product", "qty", "price", "subtotal")
        tree = ttk.Treeview(modal, columns=columns, show="headings", height=10)
        tree.heading("product", text="Producto")
        tree.heading("qty", text="Cant.")
        tree.heading("price", text="Precio")
        tree.heading("subtotal", text="Subtotal")
        
        tree.column("product", width=250)
        tree.column("qty", width=50, anchor="center")
        tree.column("price", width=80, anchor="e")
        tree.column("subtotal", width=80, anchor="e")
        
        tree.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Load Details
        details = database.get_sale_details(sale_id)
        for d in details:
            tree.insert("", "end", values=(
                d["name"],
                d["quantity"],
                f"${d['price']:.2f}",
                f"${d['subtotal']:.2f}"
            ))
            
        # Total Footer
        tk.Label(modal, text=f"TOTAL: {total_val}", font=("Arial", 14, "bold"), fg="#28a745").pack(pady=10)
        
    def update_financial_ui(self, data):
        sales = data["sales_by_method"]
        total_abonos = data["total_abonos"]
        total_expenses = data["total_expenses"]
        
        # Process Sales
        cash = 0.0
        card = 0.0
        transfer = 0.0
        credit = 0.0
        
        for s in sales:
            method = s["payment_method"]
            amount = s["total"]
            if method == "Efectivo": cash = amount
            elif method == "Tarjeta": card = amount
            elif method == "Transferencia": transfer = amount
            elif method == "Credito": credit = amount
            
        real_income = cash + card + transfer + total_abonos
        net_flow = real_income - total_expenses
        
        # Balance
        self.lbl_balance.config(text=f"${net_flow:.2f}")
        if net_flow >= 0:
            self.lbl_balance.config(fg="#28a745")
        else:
            self.lbl_balance.config(fg="#dc3545")
            
        # Income Details
        self.lbl_cash_sales.config(text=f"Ventas Efectivo: ${cash:.2f}")
        self.lbl_card_sales.config(text=f"Ventas Tarjeta: ${card:.2f}")
        self.lbl_transfer_sales.config(text=f"Ventas Transferencia: ${transfer:.2f}")
        self.lbl_abonos.config(text=f"Abonos Cuentas por Cobrar: ${total_abonos:.2f}")
        self.lbl_total_income.config(text=f"Total Ingresos Reales: ${real_income:.2f}")
        
        # Expenses Details
        self.lbl_expenses.config(text=f"Gastos Operativos: ${total_expenses:.2f}")
        self.lbl_credit_sales.config(text=f"Ventas a Crédito (Por Cobrar): ${credit:.2f}")
        
    def update_inventory_ui(self, data):
        for item in self.tree_inv.get_children():
            self.tree_inv.delete(item)
            
        for row in data:
            self.tree_inv.insert("", "end", values=(
                row["name"],
                row["quantity"],
                f"${row['revenue']:.2f}"
            ))
    
    # Telegram Reporting Functions
    def send_cash_report_telegram(self):
        start = self.start_date.get_date()
        end = self.end_date.get_date()
        
        # Get current data from labels
        cash = self.lbl_cash_sales.cget("text").split("$")[1]
        card = self.lbl_card_sales.cget("text").split("$")[1]
        transfer = self.lbl_transfer_sales.cget("text").split("$")[1]
        abonos = self.lbl_abonos.cget("text").split("$")[1]
        total_income = self.lbl_total_income.cget("text").split("$")[1]
        expenses = self.lbl_expenses.cget("text").split("$")[1]
        credit = self.lbl_credit_sales.cget("text").split("$")[1]
        balance = self.lbl_balance.cget("text").replace("$", "")
        
        message = f"""📊 *REPORTE DE CAJA*
📅 Período: {start} - {end}

💰 *INGRESOS REALES*
💵 Efectivo: ${cash}
💳 Tarjeta: ${card}
🔄 Transferencia: ${transfer}
📥 Abonos: ${abonos}
━━━━━━━━━━━━
✅ *Total Ingresos: ${total_income}*

📤 *EGRESOS*
🔴 Gastos: ${expenses}

⚠️ *OTROS*
🟡 Ventas a Crédito: ${credit}

━━━━━━━━━━━━
🏦 *BALANCE NETO: ${balance}*"""
        
        success, error = database.send_telegram_message(message)
        if success:
            messagebox.showinfo("Éxito", "Reporte enviado a Telegram correctamente")
        else:
            messagebox.showerror("Error", error)
    
    def send_inventory_report_telegram(self):
        start = self.start_date.get_date()
        end = self.end_date.get_date()
        
        # Get data from tree
        products = []
        for item in self.tree_inv.get_children():
            values = self.tree_inv.item(item)["values"]
            products.append({
                "name": values[0],
                "quantity": values[1],
                "revenue": values[2]
            })
        
        if not products:
            messagebox.showwarning("Advertencia", "No hay datos para enviar")
            return
        
        message = f"""📊 *REPORTE DE VENTAS POR PRODUCTO*
📅 Período: {start} - {end}

"""
        
        total_revenue = 0
        for i, p in enumerate(products[:15], 1):  # Limit to top 15
            message += f"{i}. {p['name']}\n   📦 Vendidos: {p['quantity']} | 💵 {p['revenue']}\n\n"
            # Extract number from revenue string
            rev_num = float(p['revenue'].replace('$', '').replace(',', ''))
            total_revenue += rev_num
        
        if len(products) > 15:
            message += f"_(Mostrando top 15 de {len(products)} productos)_\n\n"
        
        message += f"━━━━━━━━━━━━\n💰 *Total Ingresos: ${total_revenue:.2f}*"
        
        success, error = database.send_telegram_message(message)
        if success:
            messagebox.showinfo("Éxito", "Reporte enviado a Telegram correctamente")
        else:
            messagebox.showerror("Error", error)
    
    def send_sales_report_telegram(self):
        start = self.start_date.get_date()
        end = self.end_date.get_date()
        
        # Get data from tree
        sales = []
        total = 0
        for item in self.tree_sales.get_children():
            values = self.tree_sales.item(item)["values"]
            sales.append({
                "id": values[0],
                "date": values[1],
                "client": values[2],
                "method": values[3],
                "total": values[4]
            })
            # Extract number
            sale_total = float(values[4].replace('$', '').replace(',', ''))
            total += sale_total
        
        if not sales:
            messagebox.showwarning("Advertencia", "No hay datos para enviar")
            return
        
        message = f"""📊 *REPORTE DE VENTAS DETALLADAS*
📅 Período: {start} - {end}
📋 Total Ventas: {len(sales)}

"""
        
        # Show last 10 sales
        for sale in sales[:10]:
            message += f"#{sale['id']} | {sale['date'][:10]}\n"
            message += f"👤 {sale['client']} | {sale['method']}\n"
            message += f"💵 {sale['total']}\n\n"
        
        if len(sales) > 10:
            message += f"_(Mostrando últimas 10 de {len(sales)} ventas)_\n\n"
        
        message += f"━━━━━━━━━━━━\n💰 *TOTAL: ${total:.2f}*"
        
        success, error = database.send_telegram_message(message)
        if success:
            messagebox.showinfo("Éxito", "Reporte enviado a Telegram correctamente")
        else:
            messagebox.showerror("Error", error)
    
    def send_existence_report_telegram(self):
        data = database.get_inventory_stats()
        
        if not data["products"]:
            messagebox.showwarning("Advertencia", "No hay datos para enviar")
            return
        
        message = f"""📊 *REPORTE DE EXISTENCIA DE INVENTARIO*
📅 Fecha: {date.today()}

💰 *Valor Total: ${data['total_value']:.2f}*
📦 *Total Unidades: {data['total_items']}*

━━━━━━━━━━━━\n*TOP PRODUCTOS POR VALOR*\n\n"""
        
        # Sort by value and show top 15
        sorted_products = sorted(data["products"], key=lambda x: x['total_value'], reverse=True)
        
        for i, p in enumerate(sorted_products[:15], 1):
            message += f"{i}. {p['name']}\n"
            message += f"   📦 Stock: {p['stock']} | 💵 ${p['price']:.2f}\n"
            message += f"   💰 Valor: ${p['total_value']:.2f}\n\n"
        
        if len(sorted_products) > 15:
            message += f"_(Mostrando top 15 de {len(sorted_products)} productos)_"
        
        success, error = database.send_telegram_message(message)
        if success:
            messagebox.showinfo("Éxito", "Reporte enviado a Telegram correctamente")
        else:
            messagebox.showerror("Error", error)
    
    def send_expenses_report_telegram(self):
        start = self.start_date.get_date()
        end = self.end_date.get_date()
        
        # Get data from tree
        expenses = []
        total = 0
        for item in self.tree_expenses.get_children():
            values = self.tree_expenses.item(item)["values"]
            expenses.append({
                "id": values[0],
                "date": values[1],
                "concept": values[2],
                "amount": values[3]
            })
            # Extract number
            expense_amount = float(values[3].replace('$', '').replace(',', ''))
            total += expense_amount
        
        if not expenses:
            messagebox.showwarning("Advertencia", "No hay datos para enviar")
            return
        
        message = f"""📊 *REPORTE DE GASTOS DETALLADOS*
📅 Período: {start} - {end}
📋 Total Gastos: {len(expenses)}

"""
        
        # Show last 15 expenses
        for expense in expenses[:15]:
            message += f"#{expense['id']} | {expense['date'][:10]}\n"
            message += f"📝 {expense['concept']}\n"
            message += f"💵 {expense['amount']}\n\n"
        
        if len(expenses) > 15:
            message += f"_(Mostrando últimos 15 de {len(expenses)} gastos)_\n\n"
        
        message += f"━━━━━━━━━━━━\n🔴 *TOTAL GASTOS: ${total:.2f}*"
        
        success, error = database.send_telegram_message(message)
        if success:
            messagebox.showinfo("Éxito", "Reporte enviado a Telegram correctamente")
        else:
            messagebox.showerror("Error", error)
    
    def send_receivables_report_telegram(self):
        start = self.start_date.get_date()
        end = self.end_date.get_date()
        
        # Get data from tree (now grouped by client)
        receivables = []
        total_debt = 0
        total_paid = 0
        total_remaining = 0
        
        for item in self.tree_receivables.get_children():
            values = self.tree_receivables.item(item)["values"]
            receivables.append({
                "client": values[0],
                "num_sales": values[1],
                "total": values[2],
                "paid": values[3],
                "remaining": values[4],
                "first_date": values[5]
            })
            # Extract numbers
            total_debt += float(values[2].replace('$', '').replace(',', ''))
            total_paid += float(values[3].replace('$', '').replace(',', ''))
            total_remaining += float(values[4].replace('$', '').replace(',', ''))
        
        if not receivables:
            messagebox.showwarning("Advertencia", "No hay datos para enviar")
            return
        
        message = f"""📊 *REPORTE DE CUENTAS POR COBRAR*
📅 Agrupado por Cliente

📋 Total Clientes: {len(receivables)}

💰 *RESUMEN FINANCIERO*
Total Créditos: ${total_debt:.2f}
Abonado: ${total_paid:.2f}
Por Cobrar: ${total_remaining:.2f}

━━━━━━━━━━━━
*DETALLE POR CLIENTE (Top 15)*

"""
        
        # Show first 15 clients
        for i, rec in enumerate(receivables[:15], 1):
            message += f"{i}. {rec['client']}\n"
            message += f"   📋 {rec['num_sales']} ventas | 💵 {rec['remaining']}\n\n"
        
        if len(receivables) > 15:
            message += f"_(Mostrando 15 de {len(receivables)} clientes)_\n\n"
        
        message += f"━━━━━━━━━━━━\n🟡 *TOTAL POR COBRAR: ${total_remaining:.2f}*"
        
        success, error = database.send_telegram_message(message)
        if success:
            messagebox.showinfo("Éxito", "Reporte enviado a Telegram correctamente")
        else:
            messagebox.showerror("Error", error)


