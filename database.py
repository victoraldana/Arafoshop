import sqlite3
import os
import requests

DB_NAME = "app_data.db"

def get_db_connection():
    """Establishes a connection to the SQLite database."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def initialize_db():
    """Creates the users table and seeds default data if it doesn't exist."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create table users
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')

    # Create table products
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            description TEXT,
            category TEXT NOT NULL,
            stock INTEGER NOT NULL,
            active INTEGER DEFAULT 1,
            image_path TEXT
        )
    ''')

    # Create table clients
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            phone TEXT,
            address TEXT
        )
    ''')
    
    # Create table expenses
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            concept TEXT NOT NULL,
            date TEXT NOT NULL
        )
    ''')

    # Create table sales
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            date TEXT NOT NULL,
            total REAL NOT NULL,
            payment_method TEXT NOT NULL DEFAULT 'Efectivo',
            FOREIGN KEY (client_id) REFERENCES clients (id)
        )
    ''')
    
    # Check if payment_method column exists (migration)
    cursor.execute("PRAGMA table_info(sales)")
    columns = [info[1] for info in cursor.fetchall()]
    if 'payment_method' not in columns:
        cursor.execute("ALTER TABLE sales ADD COLUMN payment_method TEXT NOT NULL DEFAULT 'Efectivo'")
    
    # Check if code column exists in products table (migration)
    cursor.execute("PRAGMA table_info(products)")
    columns = [info[1] for info in cursor.fetchall()]
    if 'code' not in columns:
        # Add code column (nullable initially for migration)
        cursor.execute("ALTER TABLE products ADD COLUMN code TEXT")
        # Generate codes for existing products
        cursor.execute("SELECT id FROM products")
        existing_products = cursor.fetchall()
        for prod in existing_products:
            cursor.execute("UPDATE products SET code = ? WHERE id = ?", (f"PROD-{prod[0]:04d}", prod[0]))
        conn.commit()
    
    # Create table receivables
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS receivables (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER NOT NULL,
            sale_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            paid_amount REAL DEFAULT 0,
            date TEXT NOT NULL,
            status TEXT DEFAULT 'PENDING',
            FOREIGN KEY (client_id) REFERENCES clients (id),
            FOREIGN KEY (sale_id) REFERENCES sales (id)
        )
    ''')
    
    # Check if paid_amount column exists (migration)
    cursor.execute("PRAGMA table_info(receivables)")
    columns = [info[1] for info in cursor.fetchall()]
    if 'paid_amount' not in columns:
        cursor.execute("ALTER TABLE receivables ADD COLUMN paid_amount REAL DEFAULT 0")

    # Create table payments
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            receivable_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            date TEXT NOT NULL,
            FOREIGN KEY (receivable_id) REFERENCES receivables (id)
        )
    ''')

    # Create table sale_items
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sale_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sale_id INTEGER NOT NULL,
            product_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            subtotal REAL NOT NULL,
            FOREIGN KEY (sale_id) REFERENCES sales (id),
            FOREIGN KEY (product_id) REFERENCES products (id)
        )
    ''')
    
    # Create table settings
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    
    # Create table categories
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    ''')
    
    # Seed default categories if table is empty
    cursor.execute('SELECT count(*) FROM categories')
    cat_count = cursor.fetchone()[0]
    if cat_count == 0:
        default_categories = [('Electrónica',), ('Ropa',), ('Hogar',)]
        cursor.executemany('INSERT INTO categories (name) VALUES (?)', default_categories)
        conn.commit()
    
    
    # Seed default users if table is empty
    cursor.execute('SELECT count(*) FROM users')
    count = cursor.fetchone()[0]
    
    if count == 0:
        users = [
            ('admin', 'admin123', 'admin'),
            ('cajero', 'cajero123', 'cajero')
        ]
        cursor.executemany('INSERT INTO users (username, password, role) VALUES (?, ?, ?)', users)
        conn.commit()
        print("Database initialized with default users.")
    else:
        print("Database already initialized.")
    
    conn.close()

def check_credentials(username, password):
    # ... (existing check_credentials code)
    """
    Verifies user credentials.
    Returns the role if valid, None otherwise.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT role FROM users WHERE username = ? AND password = ?', (username, password))
    user = cursor.fetchone()
    
    conn.close()
    
    if user:
        return user['role']
    return None

# --- SETTINGS CRUD ---
def get_setting(key, default=None):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT value FROM settings WHERE key = ?', (key,))
    row = cursor.fetchone()
    conn.close()
    return row['value'] if row else default

def update_setting(key, value):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)', (key, value))
    conn.commit()
    conn.close()

def update_user_password(username, new_password):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE users SET password = ? WHERE username = ?', (new_password, username))
    conn.commit()
    conn.close()

def send_telegram_message(message):
    """
    Sends a message to Telegram using configured bot and chat.
    Returns (success: bool, error_message: str or None)
    """
    try:
        bot_token = get_setting("telegram_bot_token")
        chat_id = get_setting("telegram_chat_id")
        
        if not bot_token or not chat_id:
            return False, "Telegram no está configurado. Accede a Configuración para establecer el Bot Token y Chat ID."
        
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": message,
            "parse_mode": "Markdown"
        }
        
        response = requests.post(url, json=payload, timeout=10)
        
        if response.status_code == 200:
            return True, None
        else:
            error_data = response.json()
            return False, f"Error de Telegram: {error_data.get('description', 'Error desconocido')}"
            
    except requests.exceptions.Timeout:
        return False, "Tiempo de espera agotado. Verifica tu conexión a internet."
    except requests.exceptions.ConnectionError:
        return False, "Error de conexión. Verifica tu conexión a internet."
    except Exception as e:
        return False, f"Error al enviar mensaje: {str(e)}"

# --- PRODUCT CRUD ---
def get_products(active_only=False):
    conn = get_db_connection()
    cursor = conn.cursor()
    if active_only:
        cursor.execute('SELECT * FROM products WHERE active = 1')
    else:
        cursor.execute('SELECT * FROM products')
    rows = cursor.fetchall()
    conn.close()
    
    products = []
    for row in rows:
        prod = dict(row)
        prod['active'] = bool(prod['active']) # Convert 1/0 to True/False
        products.append(prod)
    return products

def add_product(code, name, price, desc, category, stock, active, img_path):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO products (code, name, price, description, category, stock, active, image_path)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (code, name, price, desc, category, stock, 1 if active else 0, img_path))
        conn.commit()
        return True, None
    except sqlite3.IntegrityError as e:
        if "UNIQUE constraint failed: products.code" in str(e):
            return False, "El código de producto ya existe. Por favor use un código único."
        return False, f"Error de integridad: {str(e)}"
    except Exception as e:
        return False, f"Error al agregar producto: {str(e)}"
    finally:
        conn.close()

def update_product(prod_id, code, name, price, desc, category, stock, active, img_path):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            UPDATE products 
            SET code=?, name=?, price=?, description=?, category=?, stock=?, active=?, image_path=?
            WHERE id=?
        ''', (code, name, price, desc, category, stock, 1 if active else 0, img_path, prod_id))
        conn.commit()
        return True, None
    except sqlite3.IntegrityError as e:
        if "UNIQUE constraint failed: products.code" in str(e):
            return False, "El código de producto ya existe. Por favor use un código único."
        return False, f"Error de integridad: {str(e)}"
    except Exception as e:
        return False, f"Error al actualizar producto: {str(e)}"
    finally:
        conn.close()

def get_product_by_code(code):
    """Get product by its unique code"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products WHERE code = ?', (code,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        prod = dict(row)
        prod['active'] = bool(prod['active'])
        return prod
    return None

# --- CATEGORY CRUD ---
def get_categories():
    """Get all product categories"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT name FROM categories ORDER BY name')
    rows = cursor.fetchall()
    conn.close()
    return [row['name'] for row in rows]

def add_category(name):
    """Add a new category"""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute('INSERT INTO categories (name) VALUES (?)', (name,))
        conn.commit()
        return True, None
    except sqlite3.IntegrityError:
        return False, "La categoría ya existe."
    except Exception as e:
        return False, f"Error al agregar categoría: {str(e)}"
    finally:
        conn.close()

# --- CLIENT CRUD ---
def get_clients():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM clients')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def add_client(name, phone, address):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO clients (name, phone, address) VALUES (?, ?, ?)', (name, phone, address))
    conn.commit()
    conn.close()

def update_client(client_id, name, phone, address):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE clients SET name=?, phone=?, address=? WHERE id=?', (name, phone, address, client_id))
    conn.commit()
    conn.close()

# --- EXPENSES CRUD ---
def get_expenses():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM expenses ORDER BY date DESC')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_expenses_report(start_date, end_date):
    """Get expenses within a date range for reporting"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, date, concept, amount 
        FROM expenses 
        WHERE date BETWEEN ? AND ?
        ORDER BY date DESC
    ''', (start_date, end_date))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def add_expense(amount, concept, date):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO expenses (amount, concept, date) VALUES (?, ?, ?)', (amount, concept, date))
    conn.commit()
    conn.close()

def update_expense(expense_id, amount, concept, date):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE expenses SET amount=?, concept=?, date=? WHERE id=?', (amount, concept, date, expense_id))
    conn.commit()
    conn.close()

def delete_expense(expense_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM expenses WHERE id=?', (expense_id,))
    conn.commit()
    conn.close()

# --- RECEIVABLES CRUD ---
def get_receivables():
    conn = get_db_connection()
    cursor = conn.cursor()
    # Join with clients to get names
    cursor.execute('''
        SELECT r.*, c.name as client_name 
        FROM receivables r
        JOIN clients c ON r.client_id = c.id
        WHERE r.status = 'PENDING'
        ORDER BY r.date DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_receivables_by_client():
    """Get receivables grouped and summed by client"""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT 
            c.id as client_id,
            c.name as client_name,
            SUM(r.amount) as total_amount,
            SUM(r.paid_amount) as total_paid,
            SUM(r.amount - r.paid_amount) as total_remaining,
            COUNT(r.id) as num_sales,
            MIN(r.date) as first_sale_date
        FROM receivables r
        JOIN clients c ON r.client_id = c.id
        WHERE r.status = 'PENDING'
        GROUP BY c.id, c.name
        HAVING total_remaining > 0
        ORDER BY total_remaining DESC
    ''')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_receivables_report(start_date, end_date):
    """Get receivables report grouped by client - shows ALL receivables regardless of date range"""
    # Simply use the existing get_receivables_by_client function
    return get_receivables_by_client()




def update_receivable_status(receivable_id, status):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE receivables SET status = ? WHERE id = ?', (status, receivable_id))
    conn.commit()
    conn.close()

def add_payment(receivable_id, amount, date_str):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Add Payment
        cursor.execute('INSERT INTO payments (receivable_id, amount, date) VALUES (?, ?, ?)', 
                       (receivable_id, amount, date_str))
        
        # Update Receivable
        cursor.execute('UPDATE receivables SET paid_amount = paid_amount + ? WHERE id = ?', 
                       (amount, receivable_id))
        
        # Check if fully paid
        cursor.execute('SELECT amount, paid_amount FROM receivables WHERE id = ?', (receivable_id,))
        row = cursor.fetchone()
        if row and row['paid_amount'] >= row['amount']:
             cursor.execute('UPDATE receivables SET status = "PAID" WHERE id = ?', (receivable_id,))
             
        conn.commit()
        return True
    except Exception as e:
        print(f"Error adding payment: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def get_client_history(client_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get Sales (Credits)
    cursor.execute('''
        SELECT 'Venta Credito' as type, amount, date, id 
        FROM receivables 
        WHERE client_id = ?
    ''', (client_id,))
    sales = [dict(row) for row in cursor.fetchall()]
    
    # Get Payments
    cursor.execute('''
        SELECT 'Abono' as type, p.amount, p.date, p.id
        FROM payments p
        JOIN receivables r ON p.receivable_id = r.id
        WHERE r.client_id = ?
    ''', (client_id,))
    payments = [dict(row) for row in cursor.fetchall()]
    
    conn.close()
    
    # Combine and Sort
    history = sales + payments
    history.sort(key=lambda x: x['date'], reverse=True)
    return history

# --- REPORTS ---
def get_financial_report(start_date, end_date):
    """
    Returns aggregated financial data for a date range.
    start_date, end_date: strings "YYYY-MM-DD"
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Range should cover entire days (00:00:00 to 23:59:59)
    start_ts = f"{start_date} 00:00:00"
    end_ts = f"{end_date} 23:59:59"
    
    # 1. Sales by Method (excluding Credit which is receivables)
    cursor.execute('''
        SELECT payment_method, SUM(total) as total
        FROM sales
        WHERE date BETWEEN ? AND ?
        GROUP BY payment_method
    ''', (start_ts, end_ts))
    sales_by_method = [dict(row) for row in cursor.fetchall()]
    
    # 2. Total Abonos (Payments)
    cursor.execute('''
        SELECT SUM(amount) as total
        FROM payments
        WHERE date BETWEEN ? AND ?
    ''', (start_ts, end_ts))
    res = cursor.fetchone()
    total_abonos = res['total'] if res['total'] else 0.0
    
    # 3. Total Expenses
    cursor.execute('''
        SELECT SUM(amount) as total
        FROM expenses
        WHERE date BETWEEN ? AND ?
    ''', (start_date, end_date)) # Expenses table uses YYYY-MM-DD usually, checking schema
    # Note: Expenses date is date only or datetime? 
    # In add_expense we just pass 'date', let's assume YYYY-MM-DD or comparable string.
    # To be safe comparing strings.
    res = cursor.fetchone()
    total_expenses = res['total'] if res['total'] else 0.0
    
    conn.close()
    
    return {
        "sales_by_method": sales_by_method,
        "total_abonos": total_abonos,
        "total_expenses": total_expenses
    }

def get_product_sales_report(start_date, end_date):
    """
    Returns top selling products in range.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    start_ts = f"{start_date} 00:00:00"
    end_ts = f"{end_date} 23:59:59"
    
    cursor.execute('''
        SELECT p.name, SUM(si.quantity) as quantity, SUM(si.subtotal) as revenue
        FROM sale_items si
        JOIN sales s ON si.sale_id = s.id
        JOIN products p ON si.product_id = p.id
        WHERE s.date BETWEEN ? AND ?
        GROUP BY p.id
        ORDER BY revenue DESC
    ''', (start_ts, end_ts))
    
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_sales_list(start_date, end_date):
    """
    Returns list of sales for a range.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    start_ts = f"{start_date} 00:00:00"
    end_ts = f"{end_date} 23:59:59"
    
    cursor.execute('''
        SELECT s.id, s.date, s.total, s.payment_method, c.name as client_name
        FROM sales s
        LEFT JOIN clients c ON s.client_id = c.id
        WHERE s.date BETWEEN ? AND ?
        ORDER BY s.date DESC
    ''', (start_ts, end_ts))
    
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_sale_details(sale_id):
    """
    Returns details (items) for a specific sale.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT p.name, si.quantity, si.price, si.subtotal
        FROM sale_items si
        JOIN products p ON si.product_id = p.id
        WHERE si.sale_id = ?
    ''', (sale_id,))
    
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_inventory_stats():
    """
    Returns inventory statistics.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT name, category, stock, price, (stock * price) as total_value
        FROM products
        WHERE active = 1
        ORDER BY stock ASC
    ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    products = [dict(row) for row in rows]
    
    total_items = sum(p['stock'] for p in products)
    total_value = sum(p['total_value'] for p in products)
    
    return {
        "products": products,
        "total_items": total_items,
        "total_value": total_value
    }

# --- POS / SALES ---
def create_sale(client_id, total, items, date_str, payment_method):
    """
    items: list of dicts {'product_id': int, 'quantity': int, 'price': float, 'subtotal': float}
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Create Sale
        cursor.execute('INSERT INTO sales (client_id, date, total, payment_method) VALUES (?, ?, ?, ?)', 
                       (client_id, date_str, total, payment_method))
        sale_id = cursor.lastrowid
        
        # If Credit, create Receivable record
        if payment_method == "Credito":
             if not client_id:
                 raise ValueError("Client ID is required for Credit sales.")
             cursor.execute('''
                INSERT INTO receivables (client_id, sale_id, amount, date, status)
                VALUES (?, ?, ?, ?, ?)
             ''', (client_id, sale_id, total, date_str, 'PENDING'))
        
        # Insert Items and Update Stock
        for item in items:
            cursor.execute('''
                INSERT INTO sale_items (sale_id, product_id, quantity, price, subtotal)
                VALUES (?, ?, ?, ?, ?)
            ''', (sale_id, item['product_id'], item['quantity'], item['price'], item['subtotal']))
            
            # Deduct Stock
            cursor.execute('UPDATE products SET stock = stock - ? WHERE id = ?', (item['quantity'], item['product_id']))
            
        conn.commit()
        return sale_id  # Return sale_id instead of True
    except Exception as e:
        print(f"Error creating sale: {e}")
        conn.rollback()
        return None  # Return None instead of False
    finally:
        conn.close()

if __name__ == "__main__":
    initialize_db()
