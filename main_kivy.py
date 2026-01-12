"""
ARAFOSHOP v4 - Kivy Version
Main Application Entry Point
"""
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
import database

# Import all screens
from screens.login_screen import LoginScreen
from screens.admin_screen import AdminScreen
from screens.cashier_screen import CashierScreen
from screens.pos_screen import POSScreen
from screens.placeholder_screens import (
    InventoryScreen,
    ClientsScreen,
    ReceivablesScreen,
    ExpensesScreen,
    ReportsScreen,
    SettingsScreen
)


class ArafoshopApp(App):
    """Main application class for ARAFOSHOP"""
    
    def build(self):
        """Build and return the root widget"""
        # Set window size and title
        Window.size = (1024, 768)
        Window.clearcolor = (0.925, 0.941, 0.945, 1)  # #ecf0f1
        
        # Create screen manager
        sm = ScreenManager()
        
        # Add all screens
        sm.add_widget(LoginScreen(name='login'))
        sm.add_widget(AdminScreen(name='admin'))
        sm.add_widget(CashierScreen(name='cashier'))
        sm.add_widget(POSScreen(name='pos'))
        sm.add_widget(InventoryScreen(name='inventory'))
        sm.add_widget(ClientsScreen(name='clients'))
        sm.add_widget(ReceivablesScreen(name='receivables'))
        sm.add_widget(ExpensesScreen(name='expenses'))
        sm.add_widget(ReportsScreen(name='reports'))
        sm.add_widget(SettingsScreen(name='settings'))
        
        return sm


if __name__ == '__main__':
    # Initialize database
    database.initialize_db()
    
    # Run the app
    ArafoshopApp().run()
