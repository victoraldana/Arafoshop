import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import database
from datetime import datetime
import win32print

class ReceivablesWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Cuentas por Cobrar")
        self.root.geometry("900x700")
        self.root.state('zoomed')  # Start maximized
        
        # Center
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = int((screen_width/2) - (900/2))
        y = int((screen_height/2) - (700/2))
        self.root.geometry(f"900x700+{x}+{y}")
        
        # --- HEADER ---
        header = tk.Frame(self.root, bg="#8e44ad", height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="💰 Gestión de Cuentas por Cobrar", 
                font=("Arial", 18, "bold"), bg="#8e44ad", fg="white").pack(pady=10, anchor="w", padx=20)
        tk.Label(header, text="Administra créditos y pagos de clientes", 
                font=("Arial", 10), bg="#8e44ad", fg="#e8daef").pack(anchor="w", padx=20)
        
        # Total Card
        self.total_card = tk.Frame(self.root, bg="#f8f9fa", relief="ridge", borderwidth=1, padx=20, pady=10)
        self.total_card.pack(pady=10)
        tk.Label(self.total_card, text="Total por Cobrar", font=("Arial", 12), bg="#f8f9fa").pack()
        self.total_label = tk.Label(self.total_card, text="$0.00", font=("Arial", 24, "bold"), fg="#dc3545", bg="#f8f9fa")
        self.total_label.pack()
        
        # Treeview
        columns = ("client", "num_sales", "total", "paid", "remaining", "first_date")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=15)
        self.tree.heading("client", text="Cliente")
        self.tree.heading("num_sales", text="# Ventas")
        self.tree.heading("total", text="Total Deuda")
        self.tree.heading("paid", text="Abonado")
        self.tree.heading("remaining", text="Restante")
        self.tree.heading("first_date", text="Primera Venta")
        
        self.tree.column("client", width=250, anchor="w")
        self.tree.column("num_sales", width=80, anchor="center")
        self.tree.column("total", width=100, anchor="e")
        self.tree.column("paid", width=100, anchor="e")
        self.tree.column("remaining", width=100, anchor="e")
        self.tree.column("first_date", width=150, anchor="center")
        
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Button(btn_frame, text="Ver Historial Cliente", command=self.show_history, 
                  bg="#17a2b8", fg="white", font=("Arial", 12)).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="📤 Enviar Historial a Telegram", command=self.send_history_telegram, 
                  bg="#0088cc", fg="white", font=("Arial", 12)).pack(side="left", padx=5)
                  
        tk.Button(btn_frame, text="Realizar Abono", command=self.make_payment, 
                  bg="#28a745", fg="white", font=("Arial", 12)).pack(side="right")
        
        # Load Data
        self.load_data()
        
    def load_data(self):
        # Clear
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        receivables = database.get_receivables_by_client()
        total_remaining = 0.0
        
        for r in receivables:
            self.tree.insert("", "end", values=(
                r["client_name"],
                r["num_sales"],
                f"${r['total_amount']:.2f}",
                f"${r['total_paid']:.2f}",
                f"${r['total_remaining']:.2f}",
                r["first_sale_date"][:10]
            ), tags=(str(r['client_id']),))  # Tag with client_id
            total_remaining += r['total_remaining']
            
        self.total_label.config(text=f"${total_remaining:.2f}")
            
    def make_payment(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selección", "Seleccione un cliente para abonar.")
            return
            
        item = self.tree.item(selected[0])
        client_name = item["values"][0]
        remaining_str = item["values"][4].replace("$", "")
        max_amount = float(remaining_str)
        client_id = int(self.tree.item(selected[0], "tags")[0])
        
        amount_str = simpledialog.askstring("Abonar", 
            f"Cliente: {client_name}\\nDeuda Total: ${max_amount:.2f}\\n\\nMonto a abonar:")
        if not amount_str:
            return
            
        try:
            amount = float(amount_str)
            if amount <= 0:
                 messagebox.showerror("Error", "El monto debe ser mayor a 0.")
                 return
            if amount > max_amount:
                 messagebox.showerror("Error", "El monto no puede ser mayor al total adeudado.")
                 return
                 
            # Get all pending receivables for this client
            all_receivables = database.get_receivables()
            client_receivables = [r for r in all_receivables if r['client_id'] == client_id]
            
            # Sort by date (oldest first) to pay in FIFO order
            client_receivables.sort(key=lambda x: x['date'])
            
            # Distribute payment across receivables
            remaining_payment = amount
            date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            for receivable in client_receivables:
                if remaining_payment <= 0:
                    break
                    
                paid = receivable.get("paid_amount", 0.0)
                owed = receivable["amount"] - paid
                
                if owed > 0:
                    payment_for_this = min(remaining_payment, owed)
                    database.add_payment(receivable["id"], payment_for_this, date_str)
                    remaining_payment -= payment_for_this
            
            messagebox.showinfo("Éxito", f"Abono de ${amount:.2f} registrado correctamente.")
            
            # Print payment receipt if auto-print is enabled
            auto_print = database.get_setting("auto_print_receipt", "0")
            if auto_print == "1":
                self.print_payment_receipt(client_name, amount, max_amount - amount, date_str)
            
            self.load_data()
                
        except ValueError:
            messagebox.showerror("Error", "Ingrese un monto válido.")
    
    def print_payment_receipt(self, client_name, payment_amount, remaining_debt, date_str):
        """Print payment receipt to configured printer"""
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
            
            # Line separator for 48mm
            LINE = '--------------------------------'
            
            # Build receipt
            receipt_lines = []
            
            # Header
            receipt_lines.append(CENTER + BOLD_ON + "ARAFOSHOP" + BOLD_OFF)
            receipt_lines.append(CENTER + "COMPROBANTE DE ABONO")
            receipt_lines.append(CENTER + date_str)
            receipt_lines.append(LEFT + LINE)
            
            # Client info
            receipt_lines.append(LEFT + f"Cliente: {client_name[:20]}")
            receipt_lines.append(LEFT + LINE)
            
            # Payment details
            receipt_lines.append(LEFT + BOLD_ON + f"ABONO: ${payment_amount:.2f}" + BOLD_OFF)
            receipt_lines.append(LEFT + f"Saldo Restante: ${remaining_debt:.2f}")
            receipt_lines.append(LEFT + LINE)
            
            # Footer
            receipt_lines.append(CENTER + "Gracias por su pago")
            receipt_lines.append(CENTER + "")
            receipt_lines.append("")  # Feed
            receipt_lines.append(CUT)  # Cut paper
            
            # Join all lines
            receipt_text = "\n".join(receipt_lines)
            
            # Send to printer using raw printing
            hprinter = win32print.OpenPrinter(printer_name)
            try:
                job = win32print.StartDocPrinter(hprinter, 1, ("Comprobante de Abono", None, "RAW"))
                win32print.StartPagePrinter(hprinter)
                win32print.WritePrinter(hprinter, receipt_text.encode('cp437', errors='replace'))
                win32print.EndPagePrinter(hprinter)
                win32print.EndDocPrinter(hprinter)
            finally:
                win32print.ClosePrinter(hprinter)
                
        except Exception as e:
            # Don't show error to user, just log it
            print(f"Error al imprimir comprobante: {e}")

    def show_history(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selección", "Seleccione una cuenta para ver el historial del cliente.")
            return
            
        # Get Client ID from tag
        client_id = int(self.tree.item(selected[0], "tags")[0])
        
        history = database.get_client_history(client_id)
        
        # Show Modal
        hist_window = tk.Toplevel(self.root)
        hist_window.title("Historial de Cliente")
        hist_window.geometry("600x400")
        
        columns = ("type", "amount", "date", "id")
        tree = ttk.Treeview(hist_window, columns=columns, show="headings")
        tree.heading("type", text="Movimiento")
        tree.heading("amount", text="Monto")
        tree.heading("date", text="Fecha")
        tree.heading("id", text="Ref ID")
        
        tree.column("type", width=150)
        tree.column("amount", width=100, anchor="e")
        tree.column("date", width=150, anchor="center")
        tree.column("id", width=50, anchor="center")
        
        tree.pack(fill="both", expand=True, padx=10, pady=10)
        
        for h in history:
            # Color code
            tag = "credit" if h['type'] == 'Venta Credito' else "payment"
            tree.insert("", "end", values=(
                h['type'],
                f"${h['amount']:.2f}",
                h['date'],
                h['id']
            ), tags=(tag,))
            
        tree.tag_configure("credit", foreground="red")
        tree.tag_configure("payment", foreground="green")
    
    def send_history_telegram(self):
        """Send client payment history to Telegram"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Selección", "Seleccione un cliente para enviar su historial.")
            return
        
        # Get client info
        item = self.tree.item(selected[0])
        client_name = item["values"][0]
        num_sales = item["values"][1]
        total_debt = item["values"][2]
        total_paid = item["values"][3]
        remaining = item["values"][4]
        client_id = int(self.tree.item(selected[0], "tags")[0])
        
        # Get history
        history = database.get_client_history(client_id)
        
        if not history:
            messagebox.showwarning("Sin Historial", "Este cliente no tiene historial de movimientos.")
            return
        
        # Build message using Markdown
        message = f"""📊 *HISTORIAL DE CLIENTE*

👤 Cliente: {client_name}

💰 *RESUMEN*
📋 Ventas a Crédito: {num_sales}
💵 Total Deuda: {total_debt}
✅ Total Abonado: {total_paid}
🟡 Saldo Restante: {remaining}

━━━━━━━━━━━━
*MOVIMIENTOS*

"""
        
        # Add movements
        for i, h in enumerate(history[:20], 1):  # Limit to last 20 movements
            emoji = "🔴" if h['type'] == 'Venta Credito' else "🟢"
            message += f"{emoji} {h['type']}\n"
            message += f"   💵 ${h['amount']:.2f}\n"
            message += f"   📅 {h['date'][:16]}\n"
            message += f"   ID: {h['id']}\n\n"
        
        if len(history) > 20:
            message += f"_(Mostrando últimos 20 de {len(history)} movimientos)_\n\n"
        
        message += f"━━━━━━━━━━━━\n*SALDO ACTUAL: {remaining}*"
        
        # Send to Telegram
        success, error = database.send_telegram_message(message)
        if success:
            messagebox.showinfo("Éxito", f"Historial de {client_name} enviado a Telegram correctamente")
        else:
            messagebox.showerror("Error", error)
