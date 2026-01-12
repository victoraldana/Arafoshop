"""
Placeholder screens for modules
Will be fully implemented in later phases
"""
from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.metrics import dp
from kivy.graphics import Color, Rectangle


class PlaceholderScreen(Screen):
    """Generic placeholder screen"""
    
    def __init__(self, title, **kwargs):
        super(PlaceholderScreen, self).__init__(**kwargs)
        self.title_text = title
        
        layout = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(20))
        
        # Background
        with layout.canvas.before:
            Color(1, 1, 1, 1)
            self.rect = Rectangle(size=layout.size, pos=layout.pos)
        layout.bind(size=self._update_rect, pos=self._update_rect)
        
        # Title
        title_label = Label(
            text=self.title_text,
            font_size='28sp',
            bold=True,
            color=(0.172, 0.243, 0.314, 1),
            size_hint=(1, None),
            height=dp(60)
        )
        layout.add_widget(title_label)
        
        # Placeholder message
        msg = Label(
            text='Módulo en desarrollo\nSerá implementado en la siguiente fase',
            font_size='18sp',
            color=(0.5, 0.5, 0.5, 1)
        )
        layout.add_widget(msg)
        
        # Back button
        back_btn = Button(
            text='← Volver',
            size_hint=(None, None),
            size=(dp(150), dp(50)),
            pos_hint={'center_x': 0.5},
            font_size='16sp',
            background_color=(0.204, 0.286, 0.369, 1),
            color=(1, 1, 1, 1),
            background_normal=''
        )
        back_btn.bind(on_press=self.go_back)
        layout.add_widget(back_btn)
        
        self.add_widget(layout)
    
    def _update_rect(self, instance, value):
        self.rect.size = instance.size
        self.rect.pos = instance.pos
    
    def go_back(self, instance):
        """Return to previous screen"""
        self.manager.transition.direction = 'right'
        self.manager.current = 'admin'


class InventoryScreen(PlaceholderScreen):
    def __init__(self, **kwargs):
        super().__init__('📦 Inventario', **kwargs)


class ClientsScreen(PlaceholderScreen):
    def __init__(self, **kwargs):
        super().__init__('👥 Clientes', **kwargs)


class ReceivablesScreen(PlaceholderScreen):
    def __init__(self, **kwargs):
        super().__init__('💰 Cuentas por Cobrar', **kwargs)


class ExpensesScreen(PlaceholderScreen):
    def __init__(self, **kwargs):
        super().__init__('📊 Gastos', **kwargs)


class ReportsScreen(PlaceholderScreen):
    def __init__(self, **kwargs):
        super().__init__('📈 Reportes', **kwargs)


class SettingsScreen(PlaceholderScreen):
    def __init__(self, **kwargs):
        super().__init__('⚙️ Configuración', **kwargs)
