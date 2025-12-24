"""
Sales/POS widget for creating bills.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QTableWidget, QTableWidgetItem, QLineEdit, QLabel,
                            QDoubleSpinBox, QSpinBox, QComboBox, QMessageBox,
                            QHeaderView, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from datetime import datetime
import random
import string


class SalesWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.cart_items = []
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI."""
        layout = QHBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Left side - Product search and cart
        left_layout = QVBoxLayout()
        left_layout.setSpacing(15)
        
        # Product search
        search_frame = QFrame()
        search_layout = QVBoxLayout(search_frame)
        search_layout.setSpacing(10)
        
        search_label = QLabel("Add Product to Cart")
        search_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        search_label.setStyleSheet("color: #2c3e50;")
        search_layout.addWidget(search_label)
        
        search_input_layout = QHBoxLayout()
        self.product_search = QLineEdit()
        self.product_search.setPlaceholderText("Enter product name or barcode, then press Enter or click Add")
        self.product_search.setStyleSheet("""
            QLineEdit {
                background-color: white;
                color: #2c3e50;
                border: 1px solid #ddd;
                padding: 8px;
                border-radius: 4px;
            }
        """)
        self.product_search.returnPressed.connect(self.add_product_to_cart)
        add_btn = QPushButton("➕ Add")
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 8px 20px;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        add_btn.clicked.connect(self.add_product_to_cart)
        scan_btn = QPushButton("📷 Scan")
        scan_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 8px 15px;
                border: none;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        scan_btn.clicked.connect(self.scan_barcode)
        search_input_layout.addWidget(self.product_search)
        search_input_layout.addWidget(add_btn)
        search_input_layout.addWidget(scan_btn)
        search_layout.addLayout(search_input_layout)
        
        left_layout.addWidget(search_frame)
        
        # Cart table
        cart_label = QLabel("Shopping Cart")
        cart_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        cart_label.setStyleSheet("color: #2c3e50;")
        left_layout.addWidget(cart_label)
        
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(5)
        self.cart_table.setHorizontalHeaderLabels(["Product", "Price", "Qty", "Total", "Actions"])
        self.cart_table.horizontalHeader().setStretchLastSection(True)
        self.cart_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.cart_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.cart_table.setAlternatingRowColors(True)
        self.cart_table.setStyleSheet("""
            QTableWidget {
                gridline-color: #e0e0e0;
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 5px;
                color: #2c3e50;
            }
            QTableWidget::item {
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
        left_layout.addWidget(self.cart_table)
        
        layout.addLayout(left_layout, stretch=2)
        
        # Right side - Totals and checkout
        right_layout = QVBoxLayout()
        right_layout.setSpacing(12)
        
        totals_frame = QFrame()
        totals_frame.setFixedWidth(350)
        totals_frame.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border: 2px solid #34495e;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        totals_layout = QVBoxLayout(totals_frame)
        totals_layout.setSpacing(12)
        
        totals_title = QLabel("Order Summary")
        totals_title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        totals_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        totals_title.setStyleSheet("color: #2c3e50;")
        totals_layout.addWidget(totals_title)
        
        # Customer selection
        customer_layout = QHBoxLayout()
        customer_label = QLabel("Customer:")
        customer_label.setStyleSheet("color: #2c3e50;")
        self.customer_combo = QComboBox()
        self.customer_combo.setStyleSheet("""
            QComboBox {
                background-color: white;
                color: #2c3e50;
                border: 1px solid #ddd;
                padding: 8px;
                border-radius: 4px;
            }
        """)
        self.customer_combo.setEditable(True)
        self.customer_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.load_customers()
        customer_layout.addWidget(customer_label)
        customer_layout.addWidget(self.customer_combo)
        totals_layout.addLayout(customer_layout)
        
        # Totals
        self.subtotal_label = QLabel("Subtotal: ₹0.00")
        self.subtotal_label.setFont(QFont("Arial", 12))
        self.subtotal_label.setStyleSheet("color: #2c3e50;")
        totals_layout.addWidget(self.subtotal_label)
        
        tax_layout = QHBoxLayout()
        tax_label = QLabel("Tax (%):")
        tax_label.setStyleSheet("color: #2c3e50;")
        self.tax_input = QDoubleSpinBox()
        self.tax_input.setStyleSheet("""
            QDoubleSpinBox {
                background-color: white;
                color: #2c3e50;
                border: 1px solid #ddd;
                padding: 8px;
                border-radius: 4px;
            }
        """)
        self.tax_input.setMaximum(100)
        self.tax_input.setValue(0)
        self.tax_input.setSuffix("%")
        self.tax_input.valueChanged.connect(self.update_totals)
        tax_layout.addWidget(tax_label)
        tax_layout.addWidget(self.tax_input)
        totals_layout.addLayout(tax_layout)
        
        self.tax_amount_label = QLabel("Tax Amount: ₹0.00")
        self.tax_amount_label.setFont(QFont("Arial", 12))
        self.tax_amount_label.setStyleSheet("color: #2c3e50;")
        totals_layout.addWidget(self.tax_amount_label)
        
        discount_layout = QHBoxLayout()
        discount_label = QLabel("Discount:")
        discount_label.setStyleSheet("color: #2c3e50;")
        self.discount_input = QDoubleSpinBox()
        self.discount_input.setStyleSheet("""
            QDoubleSpinBox {
                background-color: white;
                color: #2c3e50;
                border: 1px solid #ddd;
                padding: 8px;
                border-radius: 4px;
            }
        """)
        self.discount_input.setMaximum(99999)
        self.discount_input.setPrefix("₹ ")
        self.discount_input.setValue(0)
        self.discount_input.valueChanged.connect(self.update_totals)
        discount_layout.addWidget(discount_label)
        discount_layout.addWidget(self.discount_input)
        totals_layout.addLayout(discount_layout)
        
        self.total_label = QLabel("TOTAL: ₹0.00")
        self.total_label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.total_label.setStyleSheet("color: #27ae60;")
        totals_layout.addWidget(self.total_label)
        
        totals_layout.addStretch()
        
        # Payment method
        payment_layout = QHBoxLayout()
        payment_label = QLabel("Payment:")
        payment_label.setStyleSheet("color: #2c3e50;")
        self.payment_combo = QComboBox()
        self.payment_combo.setStyleSheet("""
            QComboBox {
                background-color: white;
                color: #2c3e50;
                border: 1px solid #ddd;
                padding: 8px;
                border-radius: 4px;
            }
        """)
        self.payment_combo.addItems(["Cash", "Card", "UPI", "Bank Transfer"])
        payment_layout.addWidget(payment_label)
        payment_layout.addWidget(self.payment_combo)
        totals_layout.addLayout(payment_layout)
        
        # Buttons
        checkout_btn = QPushButton("💳 Checkout & Generate Invoice")
        checkout_btn.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 15px;
                font-size: 14px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        checkout_btn.clicked.connect(self.checkout)
        totals_layout.addWidget(checkout_btn)
        
        clear_btn = QPushButton("🗑️ Clear Cart")
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        clear_btn.clicked.connect(self.clear_cart)
        totals_layout.addWidget(clear_btn)
        
        right_layout.addWidget(totals_frame)
        layout.addLayout(right_layout, stretch=1)
    
    def load_customers(self):
        """Load customers into combo box."""
        customers = self.db.get_all_customers()
        self.customer_combo.clear()
        self.customer_combo.addItem("Walk-in Customer", None)
        for customer in customers:
            self.customer_combo.addItem(customer['name'], customer['id'])
    
    def scan_barcode(self):
        """Scan barcode and add to cart."""
        from barcode_scanner import BarcodeScanner
        scanner = BarcodeScanner()
        
        # If camera scanning is available, use dialog
        if scanner.is_available():
            from ui.barcode_scanner_dialog import BarcodeScannerDialog
            dialog = BarcodeScannerDialog(self)
            if dialog.exec():
                barcode = dialog.get_barcode()
                if barcode:
                    self.product_search.setText(barcode)
                    self.add_product_to_cart()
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
                "💡 Tip: Focus on the search field and scan with your barcode gun!"
            )
            # Focus the search field so scanner gun input goes there
            self.product_search.setFocus()
    
    def add_product_to_cart(self):
        """Add product to cart."""
        try:
            search_text = self.product_search.text().strip()
            if not search_text:
                QMessageBox.warning(self, "Empty Search", "Please enter a product name or barcode!")
                return
            
            # Try to find product by barcode first
            product = self.db.get_product_by_barcode(search_text)
            
            # If not found, search by name
            if not product:
                products = self.db.get_all_products(search=search_text)
                if len(products) == 1:
                    product = products[0]
                elif len(products) > 1:
                    # Show selection dialog
                    from PyQt6.QtWidgets import QDialog, QListWidget, QVBoxLayout as QVBoxLayout2
                    dialog = QDialog(self)
                    dialog.setWindowTitle("Select Product")
                    dialog.resize(400, 300)
                    layout = QVBoxLayout2(dialog)
                    list_widget = QListWidget()
                    for p in products:
                        list_widget.addItem(f"{p['name']} - ₹{p['price']:.2f} (Stock: {p['stock_quantity']})")
                    if products:
                        list_widget.setCurrentRow(0)
                    layout.addWidget(list_widget)
                    btn_layout = QHBoxLayout()
                    ok_btn = QPushButton("OK")
                    ok_btn.clicked.connect(dialog.accept)
                    cancel_btn = QPushButton("Cancel")
                    cancel_btn.clicked.connect(dialog.reject)
                    btn_layout.addWidget(ok_btn)
                    btn_layout.addWidget(cancel_btn)
                    layout.addLayout(btn_layout)
                    
                    if dialog.exec() and list_widget.currentRow() >= 0:
                        product = products[list_widget.currentRow()]
                    else:
                        return
                else:
                    QMessageBox.warning(self, "Not Found", f"Product '{search_text}' not found!\n\nPlease check:\n- Product name spelling\n- Barcode number\n- Make sure product exists in inventory")
                    return
            
            if not product:
                QMessageBox.warning(self, "Error", "Could not retrieve product information!")
                return
            
            # Check stock
            if product['stock_quantity'] <= 0:
                QMessageBox.warning(self, "Out of Stock", f"{product['name']} is out of stock!")
                return
            
            # Add to cart
            cart_item = {
                'product_id': product['id'],
                'product_name': product['name'],
                'unit_price': product['price'],
                'quantity': 1,
                'total_price': product['price']
            }
            
            # Check if already in cart
            for item in self.cart_items:
                if item['product_id'] == product['id']:
                    # Check if adding more would exceed stock
                    if item['quantity'] + 1 > product['stock_quantity']:
                        QMessageBox.warning(self, "Stock Limit", f"Cannot add more. Only {product['stock_quantity']} items available in stock!")
                        return
                    item['quantity'] += 1
                    item['total_price'] = item['quantity'] * item['unit_price']
                    self.update_cart_table()
                    self.product_search.clear()
                    return
            
            self.cart_items.append(cart_item)
            self.update_cart_table()
            self.product_search.clear()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add product to cart:\n{str(e)}")
            import traceback
            traceback.print_exc()
    
    def update_cart_table(self):
        """Update cart table display."""
        self.cart_table.setRowCount(len(self.cart_items))
        
        for row, item in enumerate(self.cart_items):
            self.cart_table.setItem(row, 0, QTableWidgetItem(item['product_name']))
            self.cart_table.setItem(row, 1, QTableWidgetItem(f"₹{item['unit_price']:.2f}"))
            self.cart_table.setItem(row, 2, QTableWidgetItem(str(item['quantity'])))
            self.cart_table.setItem(row, 3, QTableWidgetItem(f"₹{item['total_price']:.2f}"))
            
            # Actions
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(5, 5, 5, 5)
            
            qty_layout = QHBoxLayout()
            dec_btn = QPushButton("-")
            dec_btn.setFixedSize(25, 25)
            dec_btn.setStyleSheet("""
                QPushButton {
                    background-color: #95a5a6;
                    color: white;
                    border: none;
                    border-radius: 3px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #7f8c8d;
                }
            """)
            dec_btn.clicked.connect(lambda checked, r=row: self.decrease_quantity(r))
            
            inc_btn = QPushButton("+")
            inc_btn.setFixedSize(25, 25)
            inc_btn.setStyleSheet("""
                QPushButton {
                    background-color: #27ae60;
                    color: white;
                    border: none;
                    border-radius: 3px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #229954;
                }
            """)
            inc_btn.clicked.connect(lambda checked, r=row: self.increase_quantity(r))
            
            remove_btn = QPushButton("🗑️")
            remove_btn.setFixedSize(30, 30)
            remove_btn.setStyleSheet("""
                QPushButton {
                    background-color: #e74c3c;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #c0392b;
                }
            """)
            remove_btn.clicked.connect(lambda checked, r=row: self.remove_from_cart(r))
            
            qty_layout.addWidget(dec_btn)
            qty_layout.addWidget(inc_btn)
            actions_layout.addLayout(qty_layout)
            actions_layout.addWidget(remove_btn)
            actions_layout.addStretch()
            
            self.cart_table.setCellWidget(row, 4, actions_widget)
        
        self.cart_table.resizeColumnsToContents()
        self.update_totals()
    
    def increase_quantity(self, row):
        """Increase item quantity."""
        if row < len(self.cart_items):
            try:
                product = self.db.get_product_by_id(self.cart_items[row]['product_id'])
                if product and self.cart_items[row]['quantity'] < product['stock_quantity']:
                    self.cart_items[row]['quantity'] += 1
                    self.cart_items[row]['total_price'] = self.cart_items[row]['quantity'] * self.cart_items[row]['unit_price']
                    self.update_cart_table()
                else:
                    QMessageBox.warning(self, "Stock Limit", f"Not enough stock available! Only {product['stock_quantity'] if product else 0} items in stock.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to increase quantity: {str(e)}")
    
    def decrease_quantity(self, row):
        """Decrease item quantity."""
        if row < len(self.cart_items):
            if self.cart_items[row]['quantity'] > 1:
                self.cart_items[row]['quantity'] -= 1
                self.cart_items[row]['total_price'] = self.cart_items[row]['quantity'] * self.cart_items[row]['unit_price']
                self.update_cart_table()
            else:
                self.remove_from_cart(row)
    
    def remove_from_cart(self, row):
        """Remove item from cart."""
        if row < len(self.cart_items):
            self.cart_items.pop(row)
            self.update_cart_table()
    
    def update_totals(self):
        """Update total calculations."""
        subtotal = sum(item['total_price'] for item in self.cart_items)
        tax_rate = self.tax_input.value()
        tax_amount = subtotal * (tax_rate / 100)
        discount = self.discount_input.value()
        total = subtotal + tax_amount - discount
        
        self.subtotal_label.setText(f"Subtotal: ₹{subtotal:.2f}")
        self.tax_amount_label.setText(f"Tax Amount: ₹{tax_amount:.2f}")
        self.total_label.setText(f"TOTAL: ₹{total:.2f}")
    
    def clear_cart(self):
        """Clear shopping cart."""
        reply = QMessageBox.question(
            self, "Clear Cart", "Are you sure you want to clear the cart?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.cart_items.clear()
            self.update_cart_table()
    
    def generate_invoice_number(self):
        """Generate unique invoice number."""
        timestamp = datetime.now().strftime("%Y%m%d")
        random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        return f"INV-{timestamp}-{random_suffix}"
    
    def checkout(self):
        """Process checkout and generate invoice."""
        if not self.cart_items:
            QMessageBox.warning(self, "Empty Cart", "Cart is empty!")
            return
        
        # Get customer
        customer_id = self.customer_combo.currentData()
        customer_name = self.customer_combo.currentText()
        
        # Calculate totals
        subtotal = sum(item['total_price'] for item in self.cart_items)
        tax_rate = self.tax_input.value()
        tax_amount = subtotal * (tax_rate / 100)
        discount = self.discount_input.value()
        total = subtotal + tax_amount - discount
        
        # Create invoice
        invoice_number = self.generate_invoice_number()
        
        try:
            invoice_id = self.db.create_invoice(
                invoice_number=invoice_number,
                customer_id=customer_id,
                customer_name=customer_name if customer_id else None,
                items=self.cart_items,
                tax_rate=tax_rate,
                discount=discount,
                payment_method=self.payment_combo.currentText(),
                notes=None
            )
            
            # Get invoice data for PDF
            invoice_data = self.db.get_invoice(invoice_id)
            if invoice_data:
                # Get customer details if available
                if customer_id:
                    customer = self.db.get_customer(customer_id)
                    if customer:
                        invoice_data['customer_address'] = customer.get('address', '')
                        invoice_data['customer_phone'] = customer.get('phone', '')
                        invoice_data['customer_email'] = customer.get('email', '')
                
                # Generate PDF
                from invoice_generator import InvoiceGenerator
                generator = InvoiceGenerator()
                pdf_path = generator.generate_invoice(invoice_data)
                
                QMessageBox.information(
                    self, "Success",
                    f"Invoice generated successfully!\n\n"
                    f"Invoice Number: {invoice_number}\n"
                    f"Total: ₹{total:.2f}\n\n"
                    f"PDF saved to: {pdf_path}"
                )
                
                # Clear cart
                self.cart_items.clear()
                self.update_cart_table()
                
                # Refresh invoice and analysis widgets if they exist
                try:
                    if hasattr(self, 'invoice_widget') and self.invoice_widget:
                        self.invoice_widget.load_invoices()
                    if hasattr(self, 'analysis_widget') and self.analysis_widget:
                        self.analysis_widget.load_analysis()
                except Exception as e:
                    print(f"Error refreshing widgets: {e}")
            else:
                QMessageBox.critical(self, "Error", "Failed to retrieve invoice data!")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to create invoice: {str(e)}")
            import traceback
            traceback.print_exc()

