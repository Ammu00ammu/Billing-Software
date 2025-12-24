"""
Inventory management widget.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QLabel,
                            QDialog, QFormLayout, QDoubleSpinBox, QSpinBox,
                            QComboBox, QMessageBox, QHeaderView, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from barcode_scanner import BarcodeScanner
import threading


class ProductDialog(QDialog):
    """Dialog for adding/editing products."""
    def __init__(self, parent=None, product_data=None):
        super().__init__(parent)
        self.product_data = product_data
        self.init_ui()
    
    def init_ui(self):
        """Initialize dialog UI."""
        self.setWindowTitle("Add Product" if not self.product_data else "Edit Product")
        self.setModal(True)
        self.resize(500, 600)
        self.setStyleSheet("""
            QDialog {
                background-color: white;
            }
            QLabel {
                color: #2c3e50;
            }
            QLineEdit, QTextEdit, QComboBox, QDoubleSpinBox, QSpinBox {
                background-color: black;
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
        self.name_input.setPlaceholderText("Product name")
        form.addRow("Name *:", self.name_input)
        
        # Barcode
        barcode_layout = QHBoxLayout()
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("Barcode")
        scan_btn = QPushButton("📷 Scan")
        scan_btn.setFixedWidth(80)
        scan_btn.clicked.connect(self.scan_barcode)
        barcode_layout.addWidget(self.barcode_input)
        barcode_layout.addWidget(scan_btn)
        form.addRow("Barcode:", barcode_layout)
        
        # SKU
        self.sku_input = QLineEdit()
        self.sku_input.setPlaceholderText("SKU")
        form.addRow("SKU:", self.sku_input)
        
        # Category
        self.category_input = QComboBox()
        self.category_input.setEditable(True)
        self.category_input.addItems(["Electronics", "Clothing", "Food", "Books", "Other"])
        form.addRow("Category:", self.category_input)
        
        # Description
        from PyQt6.QtWidgets import QTextEdit
        self.description_input = QTextEdit()
        self.description_input.setMaximumHeight(80)
        form.addRow("Description:", self.description_input)
        
        # Price
        self.price_input = QDoubleSpinBox()
        self.price_input.setMaximum(999999.99)
        self.price_input.setDecimals(2)
        self.price_input.setPrefix("₹ ")
        form.addRow("Price *:", self.price_input)
        
        # Cost
        self.cost_input = QDoubleSpinBox()
        self.cost_input.setMaximum(999999.99)
        self.cost_input.setDecimals(2)
        self.cost_input.setPrefix("₹ ")
        form.addRow("Cost:", self.cost_input)
        
        # Stock Quantity
        self.stock_input = QSpinBox()
        self.stock_input.setMaximum(999999)
        form.addRow("Stock Quantity:", self.stock_input)
        
        # Min Stock Level
        self.min_stock_input = QSpinBox()
        self.min_stock_input.setMaximum(999999)
        form.addRow("Min Stock Level:", self.min_stock_input)
        
        # Unit
        self.unit_input = QComboBox()
        self.unit_input.setEditable(True)
        self.unit_input.addItems(["pcs", "kg", "g", "L", "mL", "m", "cm"])
        form.addRow("Unit:", self.unit_input)
        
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
        if self.product_data:
            self.load_data()
    
    def load_data(self):
        """Load product data into form."""
        self.name_input.setText(self.product_data.get('name', ''))
        self.barcode_input.setText(self.product_data.get('barcode', ''))
        self.sku_input.setText(self.product_data.get('sku', ''))
        self.category_input.setCurrentText(self.product_data.get('category', ''))
        self.description_input.setPlainText(self.product_data.get('description', ''))
        self.price_input.setValue(self.product_data.get('price', 0))
        self.cost_input.setValue(self.product_data.get('cost', 0))
        self.stock_input.setValue(self.product_data.get('stock_quantity', 0))
        self.min_stock_input.setValue(self.product_data.get('min_stock_level', 0))
        self.unit_input.setCurrentText(self.product_data.get('unit', 'pcs'))
    
    def scan_barcode(self):
        """Open barcode scanner."""
        from barcode_scanner import BarcodeScanner
        scanner = BarcodeScanner()
        
        # If camera scanning is available, use dialog
        if scanner.is_available():
            from ui.barcode_scanner_dialog import BarcodeScannerDialog
            dialog = BarcodeScannerDialog(self)
            if dialog.exec():
                barcode = dialog.get_barcode()
                if barcode:
                    self.barcode_input.setText(barcode)
        else:
            # Camera scanning not available, but scanner guns work!
            QMessageBox.information(
                self, "Barcode Scanner",
                "Camera barcode scanning is not available.\n\n"
                "✅ Barcode Scanner Guns Work Automatically!\n"
                "Just scan with your barcode gun - it will type the barcode automatically.\n\n"
                "📷 To enable camera scanning:\n"
                "1. Download ZBar DLLs from: https://github.com/mchehab/zbar/releases\n"
                "2. Extract libzbar-64.dll and libiconv.dll\n"
                "3. Place them in your Python Scripts folder\n\n"
                "💡 Tip: Focus on the barcode field and scan with your barcode gun!"
            )
            # Focus the barcode input field so scanner gun input goes there
            self.barcode_input.setFocus()
    
    def get_data(self):
        """Get form data."""
        return {
            'name': self.name_input.text().strip(),
            'barcode': self.barcode_input.text().strip() or None,
            'sku': self.sku_input.text().strip() or None,
            'category': self.category_input.currentText().strip() or None,
            'description': self.description_input.toPlainText().strip() or None,
            'price': self.price_input.value(),
            'cost': self.cost_input.value() or None,
            'stock_quantity': self.stock_input.value(),
            'min_stock_level': self.min_stock_input.value(),
            'unit': self.unit_input.currentText().strip() or 'pcs'
        }


class InventoryWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
        self.load_products()
    
    def init_ui(self):
        """Initialize UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Inventory Management")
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
        self.search_input.setPlaceholderText("Search by name, barcode, or SKU...")
        self.search_input.setMinimumWidth(300)
        self.search_input.textChanged.connect(self.on_search_changed)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_input)
        search_layout.addStretch()
        
        # Buttons
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("➕ Add Product")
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
        add_btn.clicked.connect(self.add_product)
        scan_btn = QPushButton("📷 Scan Barcode")
        scan_btn.setStyleSheet("""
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
        scan_btn.clicked.connect(self.scan_and_add)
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
        refresh_btn.clicked.connect(self.load_products)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(scan_btn)
        btn_layout.addWidget(refresh_btn)
        btn_layout.addStretch()
        
        header_layout.addLayout(search_layout)
        layout.addLayout(header_layout)
        layout.addLayout(btn_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Barcode", "SKU", "Category", 
            "Price", "Stock", "Unit", "Actions"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        
        # Style table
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
    
    def load_products(self, search=None):
        """Load products into table."""
        products = self.db.get_all_products(search=search)
        self.table.setRowCount(len(products))
        
        for row, product in enumerate(products):
            self.table.setItem(row, 0, QTableWidgetItem(str(product['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(product['name']))
            self.table.setItem(row, 2, QTableWidgetItem(product['barcode'] or ''))
            self.table.setItem(row, 3, QTableWidgetItem(product['sku'] or ''))
            self.table.setItem(row, 4, QTableWidgetItem(product['category'] or ''))
            self.table.setItem(row, 5, QTableWidgetItem(f"₹{product['price']:.2f}"))
            self.table.setItem(row, 6, QTableWidgetItem(str(product['stock_quantity'])))
            self.table.setItem(row, 7, QTableWidgetItem(product['unit']))
            
            # Actions
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(5, 5, 5, 5)
            
            edit_btn = QPushButton("✏️ Edit")
            edit_btn.setFixedSize(70, 35)
            edit_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border: 2px solid #2980b9;
                    border-radius: 5px;
                    font-weight: bold;
                    font-size: 11px;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                    border-color: #1f6391;
                }
            """)
            edit_btn.clicked.connect(lambda checked, p=product: self.edit_product(p))
            
            delete_btn = QPushButton("🗑️ Delete")
            delete_btn.setFixedSize(75, 35)
            delete_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e74c3c;
                    color: white;
                    border: 2px solid #c0392b;
                    border-radius: 5px;
                    font-weight: bold;
                    font-size: 11px;
                    padding: 5px;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                    border-color: #a93226;
                }
            """)
            delete_btn.clicked.connect(lambda checked, p=product: self.delete_product(p))
            
            actions_layout.addWidget(edit_btn)
            actions_layout.addWidget(delete_btn)
            actions_layout.addStretch()
            
            self.table.setCellWidget(row, 8, actions_widget)
        
        # Resize columns
        self.table.resizeColumnsToContents()
        
        # Update stats
        total_value = sum(p['price'] * p['stock_quantity'] for p in products)
        low_stock = sum(1 for p in products if p['stock_quantity'] <= p['min_stock_level'])
        self.stats_label.setText(
            f"Total Products: {len(products)} | "
            f"Total Inventory Value: ₹{total_value:,.2f} | "
            f"Low Stock Items: {low_stock}"
        )
    
    def on_search_changed(self):
        """Handle search input change."""
        search_text = self.search_input.text().strip()
        self.load_products(search=search_text if search_text else None)
    
    def add_product(self):
        """Add new product."""
        dialog = ProductDialog(self)
        if dialog.exec():
            data = dialog.get_data()
            if not data['name']:
                QMessageBox.warning(self, "Error", "Product name is required!")
                return
            
            try:
                self.db.add_product(**data)
                self.load_products()
                QMessageBox.information(self, "Success", "Product added successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to add product: {str(e)}")
    
    def edit_product(self, product):
        """Edit existing product."""
        dialog = ProductDialog(self, product_data=product)
        if dialog.exec():
            data = dialog.get_data()
            if not data['name']:
                QMessageBox.warning(self, "Error", "Product name is required!")
                return
            
            try:
                self.db.update_product(product['id'], **data)
                self.load_products()
                QMessageBox.information(self, "Success", "Product updated successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to update product: {str(e)}")
    
    def delete_product(self, product):
        """Delete product."""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete '{product['name']}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.db.delete_product(product['id'])
                self.load_products()
                QMessageBox.information(self, "Success", "Product deleted successfully!")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete product: {str(e)}")
    
    def scan_and_add(self):
        """Scan barcode and add product."""
        from barcode_scanner import BarcodeScanner
        scanner = BarcodeScanner()
        if not scanner.is_available():
            QMessageBox.information(
                self, "Barcode Scanning Unavailable",
                "Barcode scanning is not currently available.\n\n"
                "You can still add products manually using the 'Add Product' button.\n\n"
                "To enable barcode scanning, install ZBar DLLs:\n"
                "1. Download from: https://github.com/mchehab/zbar/releases\n"
                "2. Extract libzbar-64.dll and libiconv.dll\n"
                "3. Place them in your Python Scripts folder"
            )
            return
        
        from ui.barcode_scanner_dialog import BarcodeScannerDialog
        dialog = BarcodeScannerDialog(self)
        if dialog.exec():
            barcode = dialog.get_barcode()
            if barcode:
                # Check if product exists
                product = self.db.get_product_by_barcode(barcode)
                if product:
                    QMessageBox.information(
                        self, "Product Found",
                        f"Product '{product['name']}' already exists with this barcode."
                    )
                else:
                    # Open add dialog with barcode pre-filled
                    add_dialog = ProductDialog(self)
                    add_dialog.barcode_input.setText(barcode)
                    if add_dialog.exec():
                        data = add_dialog.get_data()
                        if not data['name']:
                            QMessageBox.warning(self, "Error", "Product name is required!")
                            return
                        
                        try:
                            self.db.add_product(**data)
                            self.load_products()
                            QMessageBox.information(self, "Success", "Product added successfully!")
                        except Exception as e:
                            QMessageBox.critical(self, "Error", f"Failed to add product: {str(e)}")

