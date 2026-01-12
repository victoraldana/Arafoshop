"""
POS (Point of Sale) Screen for ARAFOSHOP - Full Implementation
Handles product search, cart management, and sales processing
"""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.uix.widget import Widget
from kivy.uix.image import Image as KivyImage
from kivy.metrics import dp
from kivy.graphics import Color, Rectangle, Line
from kivy.properties import ListProperty, NumericProperty, StringProperty
from kivy.clock import Clock
import database
from datetime import datetime
import os


class POSScreen(Screen):
    """Point of Sale screen with full functionality"""
    
    def __init__(self, **kwargs):
        super(POSScreen, self).__init__(**kwargs)
        
        self.cart = []  # List of cart items
        self.products = []
        self.clients = []
        self.filtered_products = []
        
        # Main horizontal layout
        main_layout = BoxLayout(orientation='horizontal', spacing=dp(10), padding=dp(10))
        
        # LEFT PANEL - Products (60% width)
        left_panel = BoxLayout(orientation='vertical', size_hint=(0.6, 1), spacing=dp(5))
        
        # Products header
        products_header = BoxLayout(
            orientation='vertical',
            size_hint=(1, None),
            height=dp(60),
            padding=[dp(15), dp(5)]
        )
        
        # Header background
        with products_header.canvas.before:
            Color(0.204, 0.286, 0.369, 1)  # #34495e
            self.header_rect = Rectangle(size=products_header.size, pos=products_header.pos)
        
        products_header.bind(size=self._update_header_rect, pos=self._update_header_rect)
        
        header_title = Label(
            text='🛒 Catálogo de Productos',
            font_size='18sp',
            bold=True,
            color=(1, 1, 1, 1),
            size_hint=(1, 0.6),
            halign='left',
            valign='middle'
        )
        header_title.bind(size=header_title.setter('text_size'))
        
        header_subtitle = Label(
            text='Selecciona productos para agregar al carrito',
            font_size='11sp',
            color=(0.741, 0.765, 0.780, 1),  # #bdc3c7
            size_hint=(1, 0.4),
            halign='left',
            valign='middle'
        )
        header_subtitle.bind(size=header_subtitle.setter('text_size'))
        
        products_header.add_widget(header_title)
        products_header.add_widget(header_subtitle)
        
        # Search bar
        search_box = BoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height=dp(50),
            padding=dp(10),
            spacing=dp(10)
        )
        
        search_label = Label(
            text='🔍 Buscar:',
            font_size='13sp',
            bold=True,
            size_hint=(None, 1),
            width=dp(90),
            color=(0.172, 0.243, 0.314, 1)
        )
        
        self.search_input = TextInput(
            multiline=False,
            font_size='14sp',
            size_hint=(1, 1),
            background_color=(1, 1, 1, 1),
            foreground_color=(0, 0, 0, 1),
            padding=[dp(10), dp(10)]
        )
        self.search_input.bind(text=self.on_search_change)
        
        search_box.add_widget(search_label)
        search_box.add_widget(self.search_input)
        
        # Products grid with scroll
        self.products_scroll = ScrollView(size_hint=(1, 1))
        self.products_grid = GridLayout(
            cols=4,
            spacing=dp(10),
            size_hint_y=None,
            padding=dp(10)
        )
        self.products_grid.bind(minimum_height=self.products_grid.setter('height'))
        self.products_scroll.add_widget(self.products_grid)
        
        left_panel.add_widget(products_header)
        left_panel.add_widget(search_box)
        left_panel.add_widget(self.products_scroll)
        
        # RIGHT PANEL - Cart (40% width)
        right_panel = BoxLayout(orientation='vertical', size_hint=(0.4, 1), spacing=dp(10))
        
        # Right panel background
        with right_panel.canvas.before:
            Color(0.973, 0.976, 0.980, 1)  # #f8f9fa
            self.right_rect = Rectangle(size=right_panel.size, pos=right_panel.pos)
        
        right_panel.bind(size=self._update_right_rect, pos=self._update_right_rect)
        
        # Client selector
        client_label = Label(
            text='Cliente:',
            font_size='13sp',
            bold=True,
            size_hint=(1, None),
            height=dp(30),
            color=(0, 0, 0, 1)
        )
        
        client_box = BoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height=dp(40),
            spacing=dp(5)
        )
        
        self.client_spinner = Spinner(
            text='Seleccione Cliente',
            values=[],
            size_hint=(1, 1),
            background_color=(1, 1, 1, 1),
            color=(0, 0, 0, 1)
        )
        
        add_client_btn = Button(
            text='+',
            size_hint=(None, 1),
            width=dp(40),
            background_color=(0, 0.482, 1, 1),  # #007bff
            color=(1, 1, 1, 1),
            background_normal=''
        )
        add_client_btn.bind(on_press=self.open_add_client)
        
        client_box.add_widget(self.client_spinner)
        client_box.add_widget(add_client_btn)
        
        # Payment method
        payment_label = Label(
            text='Método de Pago:',
            font_size='13sp',
            bold=True,
            size_hint=(1, None),
            height=dp(30),
            color=(0, 0, 0, 1)
        )
        
        self.payment_spinner = Spinner(
            text='Efectivo',
            values=['Efectivo', 'Tarjeta', 'Transferencia', 'Credito'],
            size_hint=(1, None),
            height=dp(40),
            background_color=(1, 1, 1, 1),
            color=(0, 0, 0, 1)
        )
        
        # Cart title
        cart_title = Label(
            text='Carrito de Compras',
            font_size='15sp',
            bold=True,
            size_hint=(1, None),
            height=dp(35),
            color=(0, 0, 0, 1)
        )
        
        # Cart scroll view
        cart_scroll = ScrollView(size_hint=(1, 1))
        self.cart_layout = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=dp(2)
        )
        self.cart_layout.bind(minimum_height=self.cart_layout.setter('height'))
        cart_scroll.add_widget(self.cart_layout)
        
        # Remove item button
        remove_btn = Button(
            text='Eliminar Ítem',
            size_hint=(1, None),
            height=dp(40),
            background_color=(0.863, 0.235, 0.271, 1),  # #dc3545
            color=(1, 1, 1, 1),
            background_normal=''
        )
        remove_btn.bind(on_press=self.remove_from_cart)
        
        # Total label
        self.total_label = Label(
            text='Total: $0.00',
            font_size='24sp',
            bold=True,
            size_hint=(1, None),
            height=dp(60),
            color=(0.157, 0.655, 0.286, 1)  # #28a745
        )
        
        # Process sale button
        process_btn = Button(
            text='PROCESAR VENTA',
            size_hint=(1, None),
            height=dp(60),
            font_size='18sp',
            bold=True,
            background_color=(0, 0.482, 1, 1),  # #007bff
            color=(1, 1, 1, 1),
            background_normal=''
        )
        process_btn.bind(on_press=self.process_sale)
        
        # Back button
        back_btn = Button(
            text='← Volver',
            size_hint=(1, None),
            height=dp(40),
            background_color=(0.5, 0.5, 0.5, 1),
            color=(1, 1, 1, 1),
            background_normal=''
        )
        back_btn.bind(on_press=self.go_back)
        
        # Add widgets to right panel
        right_panel.add_widget(Widget(size_hint=(1, None), height=dp(10)))
        right_panel.add_widget(client_label)
        right_panel.add_widget(client_box)
        right_panel.add_widget(Widget(size_hint=(1, None), height=dp(5)))
        right_panel.add_widget(payment_label)
        right_panel.add_widget(self.payment_spinner)
        right_panel.add_widget(Widget(size_hint=(1, None), height=dp(10)))
        right_panel.add_widget(cart_title)
        right_panel.add_widget(cart_scroll)
        right_panel.add_widget(remove_btn)
        right_panel.add_widget(Widget(size_hint=(1, None), height=dp(10)))
        right_panel.add_widget(self.total_label)
        right_panel.add_widget(process_btn)
        right_panel.add_widget(back_btn)
        right_panel.add_widget(Widget(size_hint=(1, None), height=dp(10)))
        
        # Add panels to main layout
        main_layout.add_widget(left_panel)
        main_layout.add_widget(right_panel)
        
        self.add_widget(main_layout)
        
        # Selected cart item index
        self.selected_cart_index = None
        
    def on_enter(self):
        """Called when screen is displayed"""
        self.load_data()
    
    def _update_header_rect(self, instance, value):
        self.header_rect.size = instance.size
        self.header_rect.pos = instance.pos
    
    def _update_right_rect(self, instance, value):
        self.right_rect.size = instance.size
        self.right_rect.pos = instance.pos
    
    def load_data(self):
        """Load clients and products from database"""
        # Load clients
        self.clients = database.get_clients()
        client_values = [f"{c['name']} (ID: {c['id']})" for c in self.clients]
        self.client_spinner.values = client_values
        if client_values:
            self.client_spinner.text = client_values[0]
        
        # Load products
        self.products = database.get_products(active_only=True)
        self.filtered_products = self.products
        self.display_products()
    
    def on_search_change(self, instance, value):
        """Filter products based on search query"""
        query = value.lower().strip()
        
        if not query:
            self.filtered_products = self.products
        else:
            self.filtered_products = [
                p for p in self.products
                if (query in p.get("code", "").lower() or
                    query in p["name"].lower() or
                    query in p.get("description", "").lower())
            ]
        
        self.display_products()
    
    def display_products(self):
        """Display filtered products in grid"""
        self.products_grid.clear_widgets()
        
        if not self.filtered_products:
            no_products = Label(
                text='No hay productos',
                font_size='16sp',
                size_hint_y=None,
                height=dp(100)
            )
            self.products_grid.add_widget(no_products)
            return
        
        for product in self.filtered_products:
            card = self.create_product_card(product)
            self.products_grid.add_widget(card)
    
    def create_product_card(self, product):
        """Create a product card widget"""
        card = BoxLayout(
            orientation='vertical',
            size_hint=(None, None),
            size=(dp(160), dp(220)),
            padding=dp(5),
            spacing=dp(3)
        )
        
        # Card background
        with card.canvas.before:
            Color(1, 1, 1, 1)
            self.card_rect = Rectangle(size=card.size, pos=card.pos)
        
        card.bind(size=lambda instance, value: setattr(
            self.card_rect, 'size', instance.size
        ))
        card.bind(pos=lambda instance, value: setattr(
            self.card_rect, 'pos', instance.pos
        ))
        
        # Product image placeholder (using emoji for now)
        img_label = Label(
            text='📦',
            font_size='40sp',
            size_hint=(1, 0.35)
        )
        card.add_widget(img_label)
        
        Product info
        name = product["name"] if len(product["name"]) < 18 else product["name"][:15] + "..."
        name_label = Label(
            text=name,
            font_size='12sp',
            bold=True,
            size_hint=(1, None),
            height=dp(30),
            color=(0, 0, 0, 1)
        )
        card.add_widget(name_label)
        
        code_label = Label(
            text=f"Cód: {product.get('code', 'N/A')}",
            font_size='10sp',
            size_hint=(1, None),
            height=dp(18),
            color=(0.4, 0.4, 0.4, 1)
        )
        card.add_widget(code_label)
        
        price_label = Label(
            text=f"${product['price']:.2f}",
            font_size='14sp',
            bold=True,
            size_hint=(1, None),
            height=dp(25),
            color=(0, 0.5, 0, 1)
        )
        card.add_widget(price_label)
        
        stock_label = Label(
            text=f"Stock: {product['stock']}",
            font_size='10sp',
            size_hint=(1, None),
            height=dp(18),
            color=(0, 0, 0, 1)
        )
        card.add_widget(stock_label)
        
        # Add button
        add_btn = Button(
            text='Agregar',
            size_hint=(1, None),
            height=dp(35),
            font_size='12sp',
            bold=True,
            background_color=(0, 0.482, 1, 1),  # #007bff
            color=(1, 1, 1, 1),
            background_normal=''
        )
        add_btn.bind(on_press=lambda x: self.add_to_cart(product))
        card.add_widget(add_btn)
        
        return card
    
    def add_to_cart(self, product):
        """Add product to cart"""
        if product["stock"] <= 0:
            self.show_popup("Stock", "Producto sin stock disponible.")
            return
        
        # Check if already in cart
        found = False
        for item in self.cart:
            if item["product"]["id"] == product["id"]:
                current_qty = item["quantity"]
                if current_qty + 1 > product["stock"]:
                    self.show_popup("Stock", "No hay suficiente stock.")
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
    
    def update_cart_ui(self):
        """Update cart display"""
        self.cart_layout.clear_widgets()
        
        total = 0.0
        for i, item in enumerate(self.cart):
            cart_item = self.create_cart_item(item, i)
            self.cart_layout.add_widget(cart_item)
            total += item["subtotal"]
        
        self.total_label.text = f"Total: ${total:.2f}"
    
    def create_cart_item(self, item, index):
        """Create a cart item widget"""
        item_box = BoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height=dp(50),
            padding=dp(5),
            spacing=dp(5)
        )
        
        # Background
        with item_box.canvas.before:
            Color(1, 1, 1, 1)
            self.item_rect = Rectangle(size=item_box.size, pos=item_box.pos)
        
        item_box.bind(size=lambda instance, value: setattr(
            self.item_rect, 'size', instance.size
        ))
        item_box.bind(pos=lambda instance, value: setattr(
            self.item_rect, 'pos', instance.pos
        ))
        
        # Make clickable for selection
        btn = Button(
            text='',
            size_hint=(1, 1),
            background_color=(0, 0, 0, 0),
            background_normal=''
        )
        btn.bind(on_press=lambda x: self.select_cart_item(index))
        
        # Info labels
        info_layout = BoxLayout(orientation='vertical', size_hint=(0.7, 1))
        
        name_qty = Label(
            text=f"{item['quantity']}x {item['product']['name'][:15]}",
            font_size='12sp',
            bold=True,
            color=(0, 0, 0, 1),
            halign='left',
            valign='middle',
            size_hint=(1, 0.6)
        )
        name_qty.bind(size=name_qty.setter('text_size'))
        
        price_info = Label(
            text=f"${item['price']:.2f} c/u",
            font_size='10sp',
            color=(0.4, 0.4, 0.4, 1),
            halign='left',
            valign='middle',
            size_hint=(1, 0.4)
        )
        price_info.bind(size=price_info.setter('text_size'))
        
        info_layout.add_widget(name_qty)
        info_layout.add_widget(price_info)
        
        # Subtotal
        subtotal_label = Label(
            text=f"${item['subtotal']:.2f}",
            font_size='14sp',
            bold=True,
            color=(0, 0.5, 0, 1),
            size_hint=(0.3, 1)
        )
        
        wrapped = BoxLayout()
        wrapped.add_widget(info_layout)
        wrapped.add_widget(subtotal_label)
        wrapped.add_widget(btn)
        
        item_box.add_widget(wrapped)
        
        # Highlight if selected
        if self.selected_cart_index == index:
            with item_box.canvas.before:
                Color(0.9, 0.95, 1, 1)
        
        return item_box
    
    def select_cart_item(self, index):
        """Select a cart item for removal"""
        self.selected_cart_index = index
        self.update_cart_ui()
    
    def remove_from_cart(self, instance):
        """Remove selected item from cart"""
        if self.selected_cart_index is not None and self.selected_cart_index < len(self.cart):
            del self.cart[self.selected_cart_index]
            self.selected_cart_index = None
            self.update_cart_ui()
    
    def process_sale(self, instance):
        """Process the sale"""
        if not self.cart:
            self.show_popup("Carrito Vacío", "Agregue productos para procesar la venta.")
            return
        
        # Get client ID
        client_id = None
        client_str = self.client_spinner.text
        if client_str and client_str != 'Seleccione Cliente':
            try:
                client_id = int(client_str.split("ID: ")[1].replace(")", ""))
            except:
                pass
        
        payment_method = self.payment_spinner.text
        
        if payment_method == "Credito" and not client_id:
            self.show_popup("Venta a Crédito", "Debe seleccionar un cliente para ventas a crédito.")
            return
        
        # Prepare sale data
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
        
        # Save to database
        date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sale_id = database.create_sale(client_id, total, items, date_str, payment_method)
        
        if sale_id:
            self.show_popup("Éxito", "Venta procesada correctamente.")
            
            # Check auto-print (will implement printer utility later)
            # For now, just clear cart
            
            self.cart = []
            self.selected_cart_index = None
            self.update_cart_ui()
            self.load_data()  # Refresh stock
        else:
            self.show_popup("Error", "Ocurrió un error al guardar la venta.")
    
    def open_add_client(self, instance):
        """Open add client dialog (placeholder)"""
        self.show_popup("Agregar Cliente", "Función en desarrollo")
    
    def show_popup(self, title, message):
        """Show a popup message"""
        content = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        
        msg_label = Label(
            text=message,
            font_size='14sp'
        )
        
        close_btn = Button(
            text='Cerrar',
            size_hint=(1, None),
            height=dp(40),
            background_color=(0.204, 0.286, 0.369, 1),
            color=(1, 1, 1, 1),
            background_normal=''
        )
        
        content.add_widget(msg_label)
        content.add_widget(close_btn)
        
        popup = Popup(
            title=title,
            content=content,
            size_hint=(None, None),
            size=(dp(400), dp(200))
        )
        
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
    
    def go_back(self, instance):
        """Return to previous screen"""
        self.manager.transition.direction = 'right'
        # Try to determine which dashboard to return to
        # For now, default to admin
        self.manager.current = 'admin'
