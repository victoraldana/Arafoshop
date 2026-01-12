"""
Admin Dashboard Screen for ARAFOSHOP
Provides access to all system modules
"""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.widget import Widget
from kivy.uix.image import Image
from kivy.metrics import dp
from kivy.graphics import Color, Rectangle
import os
from resource_path import resource_path


class AdminScreen(Screen):
    """Admin dashboard with access to all modules"""
    
    def __init__(self, **kwargs):
        super(AdminScreen, self).__init__(**kwargs)
        
        # Main layout
        main_layout = BoxLayout(orientation='vertical')
        
        # Header
        header = BoxLayout(
            orientation='vertical',
            size_hint=(1, None),
            height=dp(100),
            padding=dp(20)
        )
        
        # Header background (dark blue #2c3e50)
        with header.canvas.before:
            Color(0.172, 0.243, 0.314, 1)
            self.header_rect = Rectangle(size=header.size, pos=header.pos)
        
        header.bind(size=self._update_header_rect, pos=self._update_header_rect)
        
        # Title
        title = Label(
            text='👑 Panel de Administrador',
            font_size='26sp',
            bold=True,
            color=(1, 1, 1, 1),
            size_hint=(1, 0.6)
        )
        subtitle = Label(
            text='Acceso completo a todos los módulos del sistema',
            font_size='13sp',
            color=(0.741, 0.765, 0.780, 1),  # #bdc3c7
            size_hint=(1, 0.4)
        )
        
        header.add_widget(title)
        header.add_widget(subtitle)
        
        # Content area
        content = BoxLayout(
            orientation='vertical',
            padding=dp(50),
            spacing=dp(20)
        )
        
        # Content background (light gray #ecf0f1)
        with content.canvas.before:
            Color(0.925, 0.941, 0.945, 1)
            self.content_rect = Rectangle(size=content.size, pos=content.pos)
        
        content.bind(size=self._update_content_rect, pos=self._update_content_rect)
        
        # Grid for module buttons (3 columns)
        modules_grid = GridLayout(
            cols=3,
            spacing=dp(20),
            size_hint=(1, 1)
        )
        
        # Modules configuration
        modules = [
            {"text": "Caja", "icon": "icon_pos.png", "screen": "pos"},
            {"text": "Reportes", "icon": "icon_reports.png", "screen": "reports"},
            {"text": "Inventario", "icon": "icon_inventory.png", "screen": "inventory"},
            {"text": "Cuentas por Cobrar", "icon": "icon_receivables.png", "screen": "receivables"},
            {"text": "Gastos", "icon": "icon_expenses.png", "screen": "expenses"},
            {"text": "Clientes", "icon": "icon_clients.png", "screen": "clients"},
            {"text": "Configuración", "icon": "icon_settings.png", "screen": "settings"},
        ]
        
        # Create module buttons
        for mod in modules:
            btn = self.create_module_button(mod["text"], mod["icon"], mod["screen"])
            modules_grid.add_widget(btn)
        
        content.add_widget(modules_grid)
        
        # Logout button
        logout_btn = Button(
            text='🚪 Cerrar Sesión',
            size_hint=(None, None),
            size=(dp(200), dp(50)),
            pos_hint={'center_x': 0.5},
            font_size='15sp',
            bold=True,
            background_color=(0.906, 0.298, 0.235, 1),  # #e74c3c
            color=(1, 1, 1, 1),
            background_normal=''
        )
        logout_btn.bind(on_press=self.logout)
        
        # Add widgets to main layout
        main_layout.add_widget(header)
        main_layout.add_widget(content)
        main_layout.add_widget(logout_btn)
        main_layout.add_widget(Widget(size_hint=(1, None), height=dp(20)))
        
        self.add_widget(main_layout)
    
    def _update_header_rect(self, instance, value):
        """Update header background rectangle"""
        self.header_rect.size = instance.size
        self.header_rect.pos = instance.pos
    
    def _update_content_rect(self, instance, value):
        """Update content background rectangle"""
        self.content_rect.size = instance.size
        self.content_rect.pos = instance.pos
    
    def create_module_button(self, text, icon_name, screen_name):
        """Create a module button with icon and text"""
        btn_layout = BoxLayout(orientation='vertical', padding=dp(10), spacing=dp(10))
        
        # Button background (white)
        with btn_layout.canvas.before:
            Color(1, 1, 1, 1)
            self.btn_rect = Rectangle(size=btn_layout.size, pos=btn_layout.pos)
        
        btn_layout.bind(size=lambda instance, value: setattr(
            self.btn_rect, 'size', instance.size
        ))
        btn_layout.bind(pos=lambda instance, value: setattr(
            self.btn_rect, 'pos', instance.pos
        ))
        
        # Try to load icon
        try:
            img_path = resource_path(os.path.join("assets", icon_name))
            if os.path.exists(img_path):
                icon = Image(
                    source=img_path,
                    size_hint=(1, 0.7),
                    allow_stretch=True,
                    keep_ratio=True
                )
            else:
                # Fallback: emoji
                icon = Label(
                    text='📦',
                    font_size='48sp',
                    size_hint=(1, 0.7)
                )
        except Exception as e:
            print(f"Error loading icon {icon_name}: {e}")
            icon = Label(
                text='📦',
                font_size='48sp',
                size_hint=(1, 0.7)
            )
        
        btn_layout.add_widget(icon)
        
        # Text label
        label = Label(
            text=text,
            font_size='16sp',
            bold=True,
            color=(0, 0, 0, 1),
            size_hint=(1, 0.3)
        )
        btn_layout.add_widget(label)
        
        # Make it clickable
        btn = Button(
            background_color=(0, 0, 0, 0),
            background_normal='',
            size_hint=(None, None),
            size=(dp(200), dp(200))
        )
        btn.bind(on_press=lambda x: self.open_module(screen_name))
        
        # Wrapper to overlay button on layout
        wrapper = BoxLayout()
        wrapper.add_widget(btn_layout)
        wrapper.add_widget(btn)
        
        return wrapper
    
    def open_module(self, screen_name):
        """Navigate to a specific module screen"""
        self.manager.current = screen_name
    
    def logout(self, instance):
        """Return to login screen"""
        self.manager.current = 'login'
