"""
Customer management widget.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QLabel,
                            QDialog, QFormLayout, QMessageBox, QHeaderView,
                            QFrame, QTextEdit)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class CustomerDialog(QDialog):
    """Dialog for adding/editing customers."""
    def __init__(self, parent=None, customer_data=None):
        super().__init__(parent)
        self.customer_data = customer_data
        self.init_ui()
    
    def init_ui(self):
        """Initialize dialog UI."""
        self.setWindowTitle("Add Customer" if not self.customer_data else "Edit Customer")
        self.setModal(True)
        self.resize(500, 500)
        self.setStyleSheet("""
            QDialog {
                background-color: white;
            }
            QLabel {
                color: #2c3e50;
            }
            QLineEdit, QTextEdit, QComboBox {
                background-color: white;
                color: #2c3e50;
                border: 1px solid #ddd;
                padding: 8px;
                border-radius: 4px;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        
        layout = QVBoxLayout(self)
        
        form = QFormLayout()
        form.setSpacing(15)
        
        # Name
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Customer name")
        form.addRow("Name *:", self.name_input)
        
        # Email
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("email@example.com")
        form.addRow("Email:", self.email_input)
        
        # Phone
        self.phone_input = QLineEdit()
        self.phone_input.setPlaceholderText("Phone number")
        form.addRow("Phone:", self.phone_input)
        
        # Address
        self.address_input = QTextEdit()
        self.address_input.setMaximumHeight(60)
        form.addRow("Address:", self.address_input)
        
        # City
        self.city_input = QLineEdit()
        form.addRow("City:", self.city_input)
        
        # State
        self.state_input = QLineEdit()
        form.addRow("State:", self.state_input)
        
        # ZIP Code
        self.zip_input = QLineEdit()
        form.addRow("ZIP Code:", self.zip_input)
        
        # GSTIN
        self.gstin_input = QLineEdit()
        self.gstin_input.setPlaceholderText("GSTIN/Tax ID")
        form.addRow("GSTIN:", self.gstin_input)
        
        layout.addLayout(form)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        # Load existing data if editing
        if self.customer_data:
            self.load_data()
    
    def load_data(self):
        """Load customer data into form."""
        self.name_input.setText(self.customer_data.get('name', ''))
        self.email_input.setText(self.customer_data.get('email', ''))
        self.phone_input.setText(self.customer_data.get('phone', ''))
        self.address_input.setPlainText(self.customer_data.get('address', ''))
        self.city_input.setText(self.customer_data.get('city', ''))
        self.state_input.setText(self.customer_data.get('state', ''))
        self.zip_input.setText(self.customer_data.get('zip_code', ''))
        self.gstin_input.setText(self.customer_data.get('gstin', ''))
    
    def get_data(self):
        """Get form data."""
        return {
            'name': self.name_input.text().strip(),
            'email': self.email_input.text().strip() or None,
            'phone': self.phone_input.text().strip() or None,
            'address': self.address_input.toPlainText().strip() or None,
            'city': self.city_input.text().strip() or None,
            'state': self.state_input.text().strip() or None,
            'zip_code': self.zip_input.text().strip() or None,
            'gstin': self.gstin_input.text().strip() or None
        }


class CustomersWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
        self.load_customers()
    
    def init_ui(self):
        """Initialize UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Customer Management")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Search bar
        search_layout = QHBoxLayout()
        search_label = QLabel("Search:")
        search_label.setStyleSheet("color: #2c3e50;")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by name, email, or phone...")
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.on_search_changed)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        search_layout.addStretch()
        
        # Buttons
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("➕ Add Customer")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        add_btn.clicked.connect(self.add_customer)
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #95a5a6;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7f8c8d;
            }
        """)
        refresh_btn.clicked.connect(self.load_customers)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(refresh_btn)
        btn_layout.addStretch()
        
        header_layout.addLayout(search_layout)
        layout.addLayout(header_layout)
        layout.addLayout(btn_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Email", "Phone", "Address", "City", "State", "Actions"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                gridline-color: #e0e0e0;
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 5px;
                color: #2c3e50;
            }
            QTableWidget::item {
                padding: 8px;
                color: #2c3e50;
            }
            QTableWidget::item:selected {
                background-color: #3498db;
                color: white;
            }
            QHeaderView::section {
                background-color: #34495e;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)
        layout.addWidget(self.table)
        
        # Stats
        self.stats_label = QLabel()
        self.stats_label.setStyleSheet("color: #7f8c8d; font-size: 12px;")
        layout.addWidget(self.stats_label)
    
    def load_customers(self, search=None):
        """Load customers into table."""
        customers = self.db.get_all_customers(search=search)
        self.table.setRowCount(len(customers))
        
        for row, customer in enumerate(customers):
            self.table.setItem(row, 0, QTableWidgetItem(str(customer['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(customer['name']))
            self.table.setItem(row, 2, QTableWidgetItem(customer['email'] or ''))
            self.table.setItem(row, 3, QTableWidgetItem(customer['phone'] or ''))
            self.table.setItem(row, 4, QTableWidgetItem(customer['address'] or ''))
            self.table.setItem(row, 5, QTableWidgetItem(customer['city'] or ''))
            self.table.setItem(row, 6, QTableWidgetItem(customer['state'] or ''))
            
            # Actions
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(5, 5, 5, 5)
            
            edit_btn = QPushButton("✏️")
            edit_btn.setFixedSize(30, 30)
            edit_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
            """)
            edit_btn.clicked.connect(lambda checked, c=customer: self.edit_customer(c))
            
            actions_layout.addWidget(edit_btn)
            actions_layout.addStretch()
            
            self.table.setCellWidget(row, 7, actions_widget)
        
        # Resize columns
        self.table.resizeColumnsToContents()
        
        # Update stats
        self.stats_label.setText(f"Total Customers: {len(customers)}")
    
    def on_search_changed(self):
        """Handle search input change."""
        search_text = self.search_input.text().strip()
        self.load_customers(search=search_text if search_text else None)
    
    def add_customer(self):
        """Add new customer."""
        dialog = CustomerDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            if not data['name']:
                QMessageBox.warning(self, "Error", "Customer name is required!")
                return
            
            try:
                self.db.add_customer(**data)
                self.load_customers()
                QMessageBox.information(self, "Success", "Customer added successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add customer: {str(e)}")
    
    def edit_customer(self, customer):
        """Edit existing customer."""
        dialog = CustomerDialog(self, customer_data=customer)
        if dialog.exec():
            data = dialog.get_data()
            if not data['name']:
                QMessageBox.warning(self, "Error", "Customer name is required!")
                return
            
            try:
                self.db.update_customer(customer['id'], **data)
                self.load_customers()
                QMessageBox.information(self, "Success", "Customer updated successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to update customer: {str(e)}")

