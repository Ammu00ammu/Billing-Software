"""
Main application window with navigation and modern UI.
"""
from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                            QPushButton, QStackedWidget, QLabel, QFrame)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QIcon, QPalette, QColor
from ui.inventory_widget import InventoryWidget
from ui.sales_widget import SalesWidget
from ui.invoice_widget import InvoiceWidget
from ui.analysis_widget import AnalysisWidget
from ui.customers_widget import CustomersWidget
from database import Database


class MainWindow(QMainWindow):
    def __init__(self):
        """Initialize main window."""
        super().__init__()
        self.db = Database()
        self.init_ui()
        self.apply_styles()
    
    def init_ui(self):
        """Initialize user interface."""
        self.setWindowTitle("Professional Billing Software")
        self.setGeometry(100, 100, 1400, 900)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Content area
        self.content_stack = QStackedWidget()
        main_layout.addWidget(self.content_stack, stretch=1)
        
        # Create widgets
        self.inventory_widget = InventoryWidget(self.db)
        self.sales_widget = SalesWidget(self.db)
        self.invoice_widget = InvoiceWidget(self.db)
        self.analysis_widget = AnalysisWidget(self.db)
        self.customers_widget = CustomersWidget(self.db)
        
        # Store reference to invoice widget in sales widget for refresh
        self.sales_widget.invoice_widget = self.invoice_widget
        self.sales_widget.analysis_widget = self.analysis_widget
        
        # Add widgets to stack
        self.content_stack.addWidget(self.inventory_widget)
        self.content_stack.addWidget(self.sales_widget)
        self.content_stack.addWidget(self.invoice_widget)
        self.content_stack.addWidget(self.analysis_widget)
        self.content_stack.addWidget(self.customers_widget)
        
        # Set default page
        self.content_stack.setCurrentIndex(0)
    
    def create_sidebar(self):
        """Create sidebar navigation."""
        sidebar = QFrame()
        sidebar.setFixedWidth(250)
        sidebar.setObjectName("sidebar")
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(20, 30, 20, 30)
        layout.setSpacing(15)
        
        # Logo/Title
        title = QLabel("Billing Software")
        title_font = QFont()
        title_font.setPointSize(18)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        layout.addSpacing(20)
        
        # Navigation buttons
        nav_buttons = [
            ("📦 Inventory", 0),
            ("🛒 Sales", 1),
            ("🧾 Invoices", 2),
            ("📊 Analysis", 3),
            ("👥 Customers", 4),
        ]
        
        self.nav_buttons = []
        for text, index in nav_buttons:
            btn = QPushButton(text)
            btn.setObjectName("navButton")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, idx=index: self.navigate_to(idx))
            layout.addWidget(btn)
            self.nav_buttons.append(btn)
        
        # Set first button as checked
        if self.nav_buttons:
            self.nav_buttons[0].setChecked(True)
        
        layout.addStretch()
        
        # Footer info
        footer = QLabel("v1.0.0")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("color: #7f8c8d; font-size: 10px;")
        layout.addWidget(footer)
        
        return sidebar
    
    def navigate_to(self, index: int):
        """Navigate to different page."""
        self.content_stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
    
    def apply_styles(self):
        """Apply modern styling."""
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f5f6fa;
            }
            
            QFrame#sidebar {
                background-color: #2c3e50;
                border: none;
            }
            
            QFrame#sidebar QLabel {
                color: #ecf0f1;
            }
            
            QPushButton#navButton {
                background-color: transparent;
                color: #ecf0f1;
                border: none;
                padding: 15px;
                text-align: left;
                font-size: 14px;
                border-radius: 8px;
            }
            
            QPushButton#navButton:hover {
                background-color: #34495e;
            }
            
            QPushButton#navButton:checked {
                background-color: #3498db;
                color: white;
            }
            
            QStackedWidget {
                background-color: #ffffff;
                border-radius: 10px;
            }
            
            QStackedWidget QLabel {
                color: #2c3e50;
            }
            
            QStackedWidget QPushButton {
                background-color: #3498db;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            
            QStackedWidget QPushButton:hover {
                background-color: #2980b9;
            }
            
            QStackedWidget QLineEdit {
                background-color: white;
                color: #2c3e50;
                border: 1px solid #ddd;
                padding: 8px;
                border-radius: 4px;
            }
            
            QStackedWidget QComboBox {
                background-color: white;
                color: #2c3e50;
                border: 1px solid #ddd;
                padding: 8px;
                border-radius: 4px;
            }
        """)
    
    def closeEvent(self, event):
        """Handle window close event."""
        self.db.close()
        event.accept()

