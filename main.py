import tkinter as tk
from tkinter import messagebox
import database
from admin_window import AdminWindow
from cashier_window import CashierWindow

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Login Sistema")
        self.root.geometry("400x500")
        
        # Center the window
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x_cordinate = int((screen_width/2) - (200))
        y_cordinate = int((screen_height/2) - (250))
        self.root.geometry(f"400x500+{x_cordinate}+{y_cordinate}")
        self.root.configure(bg="#ecf0f1")

        # --- HEADER ---
        header = tk.Frame(root, bg="#34495e", height=120)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="🏪 ARAFOSHOP", font=("Arial", 24, "bold"), 
                bg="#34495e", fg="white").pack(pady=(30, 5))
        tk.Label(header, text="Sistema de Gestión", font=("Arial", 11), 
                bg="#34495e", fg="#bdc3c7").pack()
        
        # --- LOGIN FORM ---
        form_frame = tk.Frame(root, bg="#ecf0f1")
        form_frame.pack(expand=True, fill="both", padx=50, pady=40)
        
        tk.Label(form_frame, text="Iniciar Sesión", font=("Arial", 18, "bold"), 
                bg="#ecf0f1", fg="#2c3e50").pack(pady=(0, 30))
        
        # Usuario
        tk.Label(form_frame, text="👤 Usuario", font=("Arial", 11, "bold"), 
                bg="#ecf0f1", fg="#2c3e50", anchor="w").pack(fill="x", pady=(0, 5))
        self.username_entry = tk.Entry(form_frame, font=("Arial", 12), relief="solid", 
                                      borderwidth=1, bg="white")
        self.username_entry.pack(fill="x", ipady=8, pady=(0, 20))
        self.username_entry.focus()

        # Contraseña
        tk.Label(form_frame, text="🔒 Contraseña", font=("Arial", 11, "bold"), 
                bg="#ecf0f1", fg="#2c3e50", anchor="w").pack(fill="x", pady=(0, 5))
        self.password_entry = tk.Entry(form_frame, show="●", font=("Arial", 12), 
                                      relief="solid", borderwidth=1, bg="white")
        self.password_entry.pack(fill="x", ipady=8, pady=(0, 30))
        self.password_entry.bind("<Return>", lambda e: self.verify_login())
        
        # Login Button
        tk.Button(form_frame, text="Ingresar", command=self.verify_login, 
                 font=("Arial", 13, "bold"), bg="#27ae60", fg="white", 
                 relief="flat", cursor="hand2", height=2).pack(fill="x")

    def verify_login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showwarning("Advertencia", "Por favor ingrese usuario y contraseña")
            return

        role = database.check_credentials(username, password)
        
        if role:
            self.open_dashboard(role)
        else:
            messagebox.showerror("Error", "Usuario o contraseña incorrectos")

    def open_dashboard(self, role):
        self.root.withdraw() # Hide login window
        
        new_window = tk.Toplevel(self.root)
        
        if role == 'admin':
            AdminWindow(new_window)
        elif role == 'cajero':
            CashierWindow(new_window)
        else:
            messagebox.showerror("Error", "Rol desconocido")
            self.root.deiconify()
            return

        self.root.wait_window(new_window)
        self.root.deiconify()

if __name__ == "__main__":
    database.initialize_db()
    root = tk.Tk()
    app = LoginWindow(root)
    root.mainloop()
