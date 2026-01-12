"""
Login Screen for ARAFOSHOP
Handles user authentication and role-based navigation
"""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.widget import Widget
from kivy.metrics import dp
from kivy.graphics import Color, Rectangle
from kivy.core.window import Window
import database


class LoginScreen(Screen):
    """Login screen with username and password fields"""
    
    def __init__(self, **kwargs):
        super(LoginScreen, self).__init__(**kwargs)
        
        # Main layout
        main_layout = BoxLayout(orientation='vertical')
        
        # Header
        header = BoxLayout(
            orientation='vertical',
            size_hint=(1, 0.25),
            padding=dp(20)
        )
        
        # Header background (dark blue #34495e)
        with header.canvas.before:
            Color(0.204, 0.286, 0.369, 1)
            self.header_rect = Rectangle(size=header.size, pos=header.pos)
        
        header.bind(size=self._update_header_rect, pos=self._update_header_rect)
        
        # Title
        title = Label(
            text='🏪 ARAFOSHOP',
            font_size='28sp',
            bold=True,
            color=(1, 1, 1, 1),
            size_hint=(1, 0.6)
        )
        subtitle = Label(
            text='Sistema de Gestión',
            font_size='14sp',
            color=(0.741, 0.765, 0.780, 1),  # #bdc3c7
            size_hint=(1, 0.4)
        )
        
        header.add_widget(title)
        header.add_widget(subtitle)
        
        # Form section
        form_section = BoxLayout(
            orientation='vertical',
            size_hint=(1, 0.75),
            padding=dp(50),
            spacing=dp(20)
        )
        
        # Form background (light gray #ecf0f1)
        with form_section.canvas.before:
            Color(0.925, 0.941, 0.945, 1)
            self.form_rect = Rectangle(size=form_section.size, pos=form_section.pos)
        
        form_section.bind(size=self._update_form_rect, pos=self._update_form_rect)
        
        # Login title
        form_title = Label(
            text='Iniciar Sesión',
            font_size='22sp',
            bold=True,
            color=(0.172, 0.243, 0.314, 1),  # #2c3e50
            size_hint=(1, None),
            height=dp(50)
        )
        form_section.add_widget(form_title)
        
        # Spacer
        form_section.add_widget(Widget(size_hint=(1, 0.2)))
        
        # Username label
        username_label = Label(
            text='👤 Usuario',
            font_size='14sp',
            bold=True,
            color=(0.172, 0.243, 0.314, 1),
            size_hint=(1, None),
            height=dp(25),
            halign='left',
            valign='middle'
        )
        username_label.bind(size=username_label.setter('text_size'))
        form_section.add_widget(username_label)
        
        # Username input
        self.username_input = TextInput(
            multiline=False,
            size_hint=(1, None),
            height=dp(45),
            font_size='16sp',
            background_color=(1, 1, 1, 1),
            foreground_color=(0, 0, 0, 1),
            cursor_color=(0, 0, 0, 1),
            padding=[dp(10), dp(10)]
        )
        form_section.add_widget(self.username_input)
        
        # Spacer
        form_section.add_widget(Widget(size_hint=(1, None), height=dp(10)))
        
        # Password label
        password_label = Label(
            text='🔒 Contraseña',
            font_size='14sp',
            bold=True,
            color=(0.172, 0.243, 0.314, 1),
            size_hint=(1, None),
            height=dp(25),
            halign='left',
            valign='middle'
        )
        password_label.bind(size=password_label.setter('text_size'))
        form_section.add_widget(password_label)
        
        # Password input
        self.password_input = TextInput(
            multiline=False,
            password=True,
            size_hint=(1, None),
            height=dp(45),
            font_size='16sp',
            background_color=(1, 1, 1, 1),
            foreground_color=(0, 0, 0, 1),
            cursor_color=(0, 0, 0, 1),
            padding=[dp(10), dp(10)]
        )
        # Bind Enter key to login
        self.password_input.bind(on_text_validate=self.verify_login)
        form_section.add_widget(self.password_input)
        
        # Spacer
        form_section.add_widget(Widget(size_hint=(1, None), height=dp(20)))
        
        # Login button
        login_btn = Button(
            text='Ingresar',
            size_hint=(1, None),
            height=dp(60),
            font_size='16sp',
            bold=True,
            background_color=(0.153, 0.682, 0.376, 1),  # #27ae60
            color=(1, 1, 1, 1),
            background_normal=''
        )
        login_btn.bind(on_press=self.verify_login)
        form_section.add_widget(login_btn)
        
        # Spacer to push content up
        form_section.add_widget(Widget(size_hint=(1, 1)))
        
        # Add sections to main layout
        main_layout.add_widget(header)
        main_layout.add_widget(form_section)
        
        self.add_widget(main_layout)
    
    def _update_header_rect(self, instance, value):
        """Update header background rectangle"""
        self.header_rect.size = instance.size
        self.header_rect.pos = instance.pos
    
    def _update_form_rect(self, instance, value):
        """Update form background rectangle"""
        self.form_rect.size = instance.size
        self.form_rect.pos = instance.pos
    
    def verify_login(self, instance):
        """Verify login credentials and navigate to appropriate dashboard"""
        username = self.username_input.text.strip()
        password = self.password_input.text.strip()
        
        if not username or not password:
            # TODO: Show warning popup
            print("Por favor ingrese usuario y contraseña")
            return
        
        role = database.check_credentials(username, password)
        
        if role:
            self.open_dashboard(role)
        else:
            # TODO: Show error popup
            print("Usuario o contraseña incorrectos")
            # Clear password field
            self.password_input.text = ''
    
    def open_dashboard(self, role):
        """Navigate to the appropriate dashboard based on user role"""
        if role == 'admin':
            self.manager.current = 'admin'
        elif role == 'cajero':
            self.manager.current = 'cashier'
        else:
            print(f"Rol desconocido: {role}")
        
        # Clear input fields
        self.username_input.text = ''
        self.password_input.text = ''
