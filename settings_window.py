import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import database
import win32print
import json
import sqlite3
import os
from datetime import datetime

class SettingsWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Configuración")
        self.root.geometry("700x550")
        
        # Center
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = int((screen_width/2) - (700/2))
        y = int((screen_height/2) - (550/2))
        self.root.geometry(f"700x550+{x}+{y}")
        
        # Title
        tk.Label(self.root, text="Configuración del Sistema", font=("Arial", 18, "bold")).pack(pady=20)
        
        # Tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Tab 1: Security
        self.tab_security = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.tab_security, text="Seguridad")
        
        # Tab 2: Printer
        self.tab_printer = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.tab_printer, text="Impresión")
        
        # Tab 3: Telegram
        self.tab_telegram = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.tab_telegram, text="Telegram")
        
        # Tab 4: Backup
        self.tab_backup = tk.Frame(self.notebook, bg="#ffffff")
        self.notebook.add(self.tab_backup, text="Respaldo")
        
        self.setup_security_tab()
        self.setup_printer_tab()
        self.setup_telegram_tab()
        self.setup_backup_tab()
        
    def setup_security_tab(self):
        # Admin Password Section
        admin_frame = tk.LabelFrame(self.tab_security, text="Cambiar Contraseña de Administrador", 
                                    padx=20, pady=20, bg="#ffffff")
        admin_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Label(admin_frame, text="Contraseña Actual:", bg="#ffffff").grid(row=0, column=0, sticky="w", pady=5)
        self.admin_current_pwd = tk.Entry(admin_frame, show="*", font=("Arial", 11))
        self.admin_current_pwd.grid(row=0, column=1, sticky="ew", pady=5)
        
        tk.Label(admin_frame, text="Nueva Contraseña:", bg="#ffffff").grid(row=1, column=0, sticky="w", pady=5)
        self.admin_new_pwd = tk.Entry(admin_frame, show="*", font=("Arial", 11))
        self.admin_new_pwd.grid(row=1, column=1, sticky="ew", pady=5)
        
        tk.Label(admin_frame, text="Confirmar Contraseña:", bg="#ffffff").grid(row=2, column=0, sticky="w", pady=5)
        self.admin_confirm_pwd = tk.Entry(admin_frame, show="*", font=("Arial", 11))
        self.admin_confirm_pwd.grid(row=2, column=1, sticky="ew", pady=5)
        
        tk.Button(admin_frame, text="Actualizar Contraseña Admin", command=lambda: self.change_password("admin"),
                  bg="#007bff", fg="white", font=("Arial", 11)).grid(row=3, column=0, columnspan=2, pady=10)
        
        admin_frame.columnconfigure(1, weight=1)
        
        # Cashier Password Section
        cashier_frame = tk.LabelFrame(self.tab_security, text="Cambiar Contraseña de Cajero", 
                                      padx=20, pady=20, bg="#ffffff")
        cashier_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Label(cashier_frame, text="Contraseña Actual:", bg="#ffffff").grid(row=0, column=0, sticky="w", pady=5)
        self.cashier_current_pwd = tk.Entry(cashier_frame, show="*", font=("Arial", 11))
        self.cashier_current_pwd.grid(row=0, column=1, sticky="ew", pady=5)
        
        tk.Label(cashier_frame, text="Nueva Contraseña:", bg="#ffffff").grid(row=1, column=0, sticky="w", pady=5)
        self.cashier_new_pwd = tk.Entry(cashier_frame, show="*", font=("Arial", 11))
        self.cashier_new_pwd.grid(row=1, column=1, sticky="ew", pady=5)
        
        tk.Label(cashier_frame, text="Confirmar Contraseña:", bg="#ffffff").grid(row=2, column=0, sticky="w", pady=5)
        self.cashier_confirm_pwd = tk.Entry(cashier_frame, show="*", font=("Arial", 11))
        self.cashier_confirm_pwd.grid(row=2, column=1, sticky="ew", pady=5)
        
        tk.Button(cashier_frame, text="Actualizar Contraseña Cajero", command=lambda: self.change_password("cajero"),
                  bg="#007bff", fg="white", font=("Arial", 11)).grid(row=3, column=0, columnspan=2, pady=10)
        
        cashier_frame.columnconfigure(1, weight=1)
        
    def setup_printer_tab(self):
        info_frame = tk.Frame(self.tab_printer, bg="#ffffff", padx=20, pady=20)
        info_frame.pack(fill="both", expand=True)
        
        tk.Label(info_frame, text="Seleccionar Impresora para Recibos de Venta", 
                 font=("Arial", 14, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 20))
        
        tk.Label(info_frame, text="Impresora:", bg="#ffffff", font=("Arial", 11)).pack(anchor="w", pady=5)
        
        # Get system printers
        try:
            printers = [printer[2] for printer in win32print.EnumPrinters(2)]
            self.printer_combo = ttk.Combobox(info_frame, values=printers, state="readonly", font=("Arial", 11))
            
            # Set current selection
            current_printer = database.get_setting("printer_name")
            if current_printer and current_printer in printers:
                self.printer_combo.set(current_printer)
            elif printers:
                # Default to system default printer
                try:
                    default_printer = win32print.GetDefaultPrinter()
                    self.printer_combo.set(default_printer)
                except:
                    self.printer_combo.current(0)
        except Exception as e:
            printers = []
            self.printer_combo = ttk.Combobox(info_frame, values=["Sin impresoras disponibles"], state="readonly")
            self.printer_combo.current(0)
            
        self.printer_combo.pack(fill="x", pady=5)
        
        # Auto-print checkbox
        self.auto_print_var = tk.BooleanVar()
        auto_print_enabled = database.get_setting("auto_print_receipt", "0")
        self.auto_print_var.set(auto_print_enabled == "1")
        
        tk.Checkbutton(info_frame, text="Imprimir recibo automáticamente al procesar venta",
                      variable=self.auto_print_var, bg="#ffffff", font=("Arial", 11)).pack(anchor="w", pady=15)
        
        tk.Button(info_frame, text="Guardar Configuración", command=self.save_printer,
                  bg="#28a745", fg="white", font=("Arial", 12, "bold"), height=2).pack(pady=20)
        
    def setup_telegram_tab(self):
        info_frame = tk.Frame(self.tab_telegram, bg="#ffffff", padx=20, pady=20)
        info_frame.pack(fill="both", expand=True)
        
        tk.Label(info_frame, text="Configuración de Telegram", 
                 font=("Arial", 14, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 20))
        
        tk.Label(info_frame, text="Bot Token:", bg="#ffffff", font=("Arial", 11)).pack(anchor="w", pady=5)
        self.telegram_token = tk.Entry(info_frame, font=("Arial", 11))
        self.telegram_token.pack(fill="x", pady=5)
        
        # Load current value
        current_token = database.get_setting("telegram_bot_token", "")
        self.telegram_token.insert(0, current_token)
        
        tk.Label(info_frame, text="Chat ID / Channel ID:", bg="#ffffff", font=("Arial", 11)).pack(anchor="w", pady=(15, 5))
        self.telegram_chat_id = tk.Entry(info_frame, font=("Arial", 11))
        self.telegram_chat_id.pack(fill="x", pady=5)
        
        # Load current value
        current_chat = database.get_setting("telegram_chat_id", "")
        self.telegram_chat_id.insert(0, current_chat)
        
        tk.Label(info_frame, text="Los reportes se enviarán automáticamente a este canal/chat.", 
                 font=("Arial", 9), fg="#666", bg="#ffffff").pack(anchor="w", pady=(5, 20))
        
        tk.Button(info_frame, text="Guardar Configuración", command=self.save_telegram,
                  bg="#28a745", fg="white", font=("Arial", 12, "bold"), height=2).pack(pady=10)
        
    def change_password(self, role):
        if role == "admin":
            current = self.admin_current_pwd.get()
            new = self.admin_new_pwd.get()
            confirm = self.admin_confirm_pwd.get()
            username = "admin"
        else:
            current = self.cashier_current_pwd.get()
            new = self.cashier_new_pwd.get()
            confirm = self.cashier_confirm_pwd.get()
            username = "cajero"
            
        if not current or not new or not confirm:
            messagebox.showerror("Error", "Complete todos los campos")
            return
            
        # Verify current password
        if database.check_credentials(username, current) is None:
            messagebox.showerror("Error", "La contraseña actual es incorrecta")
            return
            
        # Verify new password match
        if new != confirm:
            messagebox.showerror("Error", "Las contraseñas nuevas no coinciden")
            return
            
        if len(new) < 4:
            messagebox.showerror("Error", "La contraseña debe tener al menos 4 caracteres")
            return
            
        # Update password
        database.update_user_password(username, new)
        messagebox.showinfo("Éxito", f"Contraseña de {username} actualizada correctamente")
        
        # Clear fields
        if role == "admin":
            self.admin_current_pwd.delete(0, "end")
            self.admin_new_pwd.delete(0, "end")
            self.admin_confirm_pwd.delete(0, "end")
        else:
            self.cashier_current_pwd.delete(0, "end")
            self.cashier_new_pwd.delete(0, "end")
            self.cashier_confirm_pwd.delete(0, "end")
            
    def save_printer(self):
        printer_name = self.printer_combo.get()
        if printer_name and printer_name != "Sin impresoras disponibles":
            database.update_setting("printer_name", printer_name)
            # Save auto-print setting
            auto_print = "1" if self.auto_print_var.get() else "0"
            database.update_setting("auto_print_receipt", auto_print)
            messagebox.showinfo("Éxito", "Configuración de impresión guardada correctamente")
        else:
            messagebox.showwarning("Advertencia", "Seleccione una impresora válida")
            
    def save_telegram(self):
        token = self.telegram_token.get().strip()
        chat_id = self.telegram_chat_id.get().strip()
        
        database.update_setting("telegram_bot_token", token)
        database.update_setting("telegram_chat_id", chat_id)
        
        messagebox.showinfo("Éxito", "Configuración de Telegram guardada correctamente")
    
    def setup_backup_tab(self):
        info_frame = tk.Frame(self.tab_backup, bg="#ffffff", padx=20, pady=20)
        info_frame.pack(fill="both", expand=True)
        
        tk.Label(info_frame, text="Respaldo de Base de Datos", 
                 font=("Arial", 14, "bold"), bg="#ffffff").pack(anchor="w", pady=(0, 20))
        
        tk.Label(info_frame, text="Exporta una copia de seguridad de toda la base de datos.", 
                 font=("Arial", 10), bg="#ffffff", fg="#666").pack(anchor="w", pady=(0, 20))
        
        # SQL Backup
        sql_frame = tk.LabelFrame(info_frame, text="Respaldo SQL", padx=15, pady=15, bg="#ffffff")
        sql_frame.pack(fill="x", pady=10)
        
        tk.Label(sql_frame, text="Formato compatible con SQLite", 
                 font=("Arial", 9), bg="#ffffff", fg="#666").pack(anchor="w")
        tk.Button(sql_frame, text="💾 Exportar a SQL", command=self.backup_sql,
                  bg="#007bff", fg="white", font=("Arial", 11, "bold"), height=2).pack(fill="x", pady=10)
        
        # JSON Backup
        json_frame = tk.LabelFrame(info_frame, text="Respaldo JSON", padx=15, pady=15, bg="#ffffff")
        json_frame.pack(fill="x", pady=10)
        
        tk.Label(json_frame, text="Formato legible y portable", 
                 font=("Arial", 9), bg="#ffffff", fg="#666").pack(anchor="w")
        tk.Button(json_frame, text="💾 Exportar a JSON", command=self.backup_json,
                  bg="#28a745", fg="white", font=("Arial", 11, "bold"), height=2).pack(fill="x", pady=10)
    
    def backup_sql(self):
        """Export database to SQL format"""
        try:
            # Ask for save location
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = filedialog.asksaveasfilename(
                defaultextension=".sql",
                filetypes=[("SQL files", "*.sql"), ("All files", "*.*")],
                initialfile=f"arafoshop_backup_{timestamp}.sql"
            )
            
            if not filename:
                return
            
            # Connect to database
            conn = sqlite3.connect(database.DB_NAME)
            
            # Export to SQL
            with open(filename, 'w', encoding='utf-8') as f:
                for line in conn.iterdump():
                    f.write(f'{line}\n')
            
            conn.close()
            
            messagebox.showinfo("Éxito", f"Respaldo SQL creado correctamente:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear respaldo SQL:\n{str(e)}")
    
    def backup_json(self):
        """Export database to JSON format"""
        try:
            # Ask for save location
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                initialfile=f"arafoshop_backup_{timestamp}.json"
            )
            
            if not filename:
                return
            
            # Connect to database
            conn = sqlite3.connect(database.DB_NAME)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            # Get all tables
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
            tables = [row[0] for row in cursor.fetchall()]
            
            # Export data
            backup_data = {}
            for table in tables:
                cursor.execute(f"SELECT * FROM {table}")
                rows = cursor.fetchall()
                backup_data[table] = [dict(row) for row in rows]
            
            conn.close()
            
            # Write to JSON file
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)
            
            messagebox.showinfo("Éxito", f"Respaldo JSON creado correctamente:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear respaldo JSON:\n{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SettingsWindow(root)
    root.mainloop()
