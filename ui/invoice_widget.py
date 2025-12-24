"""
Invoice management widget.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QTableWidget, QTableWidgetItem, QLabel, QMessageBox,
                            QHeaderView, QLineEdit, QDateEdit, QFrame)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from datetime import datetime, timedelta
from typing import Dict, List, Optional


class InvoiceWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
        self.load_invoices()
    
    def init_ui(self):
        """Initialize UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Invoice Management")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Filters
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(8)
        from_label = QLabel("From:")
        from_label.setStyleSheet("color: #2c3e50; font-weight: bold;")
        filter_layout.addWidget(from_label)
        self.start_date = QDateEdit()
        self.start_date.setStyleSheet("""
            QDateEdit {
                background-color: white;
                color: #2c3e50;
                border: 1px solid #ddd;
                padding: 8px;
                border-radius: 4px;
            }
        """)
        # Set to 1 year ago to show all invoices by default
        self.start_date.setDate(QDate.currentDate().addDays(-365))
        self.start_date.setCalendarPopup(True)
        self.start_date.dateChanged.connect(self.load_invoices)
        filter_layout.addWidget(self.start_date)
        
        to_label = QLabel("To:")
        to_label.setStyleSheet("color: #2c3e50; font-weight: bold;")
        filter_layout.addWidget(to_label)
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate().addDays(1))  # Add 1 day to include today
        self.end_date.setCalendarPopup(True)
        self.end_date.setStyleSheet("""
            QDateEdit {
                background-color: white;
                color: #2c3e50;
                border: 1px solid #ddd;
                padding: 8px;
                border-radius: 4px;
            }
        """)
        self.end_date.dateChanged.connect(self.load_invoices)
        filter_layout.addWidget(self.end_date)
        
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
        refresh_btn.clicked.connect(self.load_invoices)
        filter_layout.addWidget(refresh_btn)
        
        header_layout.addLayout(filter_layout)
        layout.addLayout(header_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "Invoice #", "Date", "Customer", "Items", 
            "Subtotal", "Tax", "Discount", "Total", "Actions"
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
    
    def load_invoices(self):
        """Load invoices into table."""
        try:
            start_date = self.start_date.date().toString("yyyy-MM-dd")
            end_date = self.end_date.date().toString("yyyy-MM-dd")
            
            invoices = self.db.get_all_invoices(start_date=start_date, end_date=end_date)
            self.table.setRowCount(len(invoices))
            
            total_revenue = 0
            
            for row, invoice in enumerate(invoices):
                self.table.setItem(row, 0, QTableWidgetItem(invoice['invoice_number']))
                
                # Format date
                try:
                    date_str = invoice['date']
                    if isinstance(date_str, str):
                        dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                        date_display = dt.strftime("%Y-%m-%d %H:%M")
                    else:
                        date_display = str(date_str)
                except:
                    date_display = str(invoice['date'])
                
                self.table.setItem(row, 1, QTableWidgetItem(date_display))
                self.table.setItem(row, 2, QTableWidgetItem(invoice['customer_name'] or 'Walk-in'))
                # Get item count from database
                try:
                    cursor = self.db.conn.cursor()
                    cursor.execute("SELECT COUNT(*) FROM invoice_items WHERE invoice_id = ?", (invoice['id'],))
                    item_count = cursor.fetchone()[0]
                except:
                    item_count = 0
                self.table.setItem(row, 3, QTableWidgetItem(str(item_count)))
                self.table.setItem(row, 4, QTableWidgetItem(f"₹{invoice['subtotal']:.2f}"))
                self.table.setItem(row, 5, QTableWidgetItem(f"₹{invoice['tax_amount']:.2f}"))
                self.table.setItem(row, 6, QTableWidgetItem(f"₹{invoice['discount']:.2f}"))
                self.table.setItem(row, 7, QTableWidgetItem(f"₹{invoice['total']:.2f}"))
                
                total_revenue += invoice['total']
                
                # Actions
                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(5, 5, 5, 5)
                
                view_btn = QPushButton("👁️ View")
                view_btn.setFixedSize(70, 30)
                view_btn.setStyleSheet("""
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
                view_btn.clicked.connect(lambda checked, inv=invoice: self.view_invoice(inv))
                
                pdf_btn = QPushButton("📄 PDF")
                pdf_btn.setFixedSize(70, 30)
                pdf_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #27ae60;
                        color: white;
                        border: none;
                        border-radius: 4px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #229954;
                    }
                """)
                pdf_btn.clicked.connect(lambda checked, inv=invoice: self.generate_pdf(inv))
                
                actions_layout.addWidget(view_btn)
                actions_layout.addWidget(pdf_btn)
                actions_layout.addStretch()
                
                self.table.setCellWidget(row, 8, actions_widget)
            
            # Resize columns
            self.table.resizeColumnsToContents()
            
            # Update stats
            self.stats_label.setText(
                f"Total Invoices: {len(invoices)} | "
                f"Total Revenue: ₹{total_revenue:,.2f}"
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load invoices: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def view_invoice(self, invoice):
        """View invoice details."""
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTextEdit
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Invoice {invoice['invoice_number']}")
        dialog.resize(600, 500)
        
        layout = QVBoxLayout(dialog)
        
        # Get full invoice data
        full_invoice = self.db.get_invoice(invoice['id'])
        if not full_invoice:
            QMessageBox.warning(self, "Error", "Invoice not found!")
            return
        
        # Format invoice details
        details = f"""
        <h2>Invoice Details</h2>
        <p><b>Invoice Number:</b> {full_invoice['invoice_number']}</p>
        <p><b>Date:</b> {full_invoice['date']}</p>
        <p><b>Customer:</b> {full_invoice['customer_name'] or 'Walk-in Customer'}</p>
        <p><b>Payment Method:</b> {full_invoice['payment_method']}</p>
        <hr/>
        <h3>Items:</h3>
        <table border="1" cellpadding="5">
        <tr>
            <th>Product</th>
            <th>Quantity</th>
            <th>Unit Price</th>
            <th>Total</th>
        </tr>
        """
        
        for item in full_invoice.get('items', []):
            details += f"""
            <tr>
                <td>{item['product_name']}</td>
                <td>{item['quantity']}</td>
                <td>₹{item['unit_price']:.2f}</td>
                <td>₹{item['total_price']:.2f}</td>
            </tr>
            """
        
        details += f"""
        </table>
        <hr/>
        <p><b>Subtotal:</b> ₹{full_invoice['subtotal']:.2f}</p>
        <p><b>Tax ({full_invoice['tax_rate']}%):</b> ₹{full_invoice['tax_amount']:.2f}</p>
        <p><b>Discount:</b> ₹{full_invoice['discount']:.2f}</p>
        <h3><b>Total:</b> ₹{full_invoice['total']:.2f}</h3>
        """
        
        if full_invoice.get('notes'):
            details += f"<p><b>Notes:</b> {full_invoice['notes']}</p>"
        
        text_edit = QTextEdit()
        text_edit.setReadOnly(True)
        text_edit.setHtml(details)
        layout.addWidget(text_edit)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)
        
        dialog.exec()
    
    def generate_pdf(self, invoice):
        """Generate PDF for invoice."""
        try:
            # Get full invoice data
            full_invoice = self.db.get_invoice(invoice['id'])
            if not full_invoice:
                QMessageBox.warning(self, "Error", "Invoice not found!")
                return
            
            # Get customer details if available
            if full_invoice.get('customer_id'):
                customer = self.db.get_customer(full_invoice['customer_id'])
                if customer:
                    full_invoice['customer_address'] = customer.get('address', '')
                    full_invoice['customer_phone'] = customer.get('phone', '')
                    full_invoice['customer_email'] = customer.get('email', '')
            
            # Generate PDF
            from invoice_generator import InvoiceGenerator
            generator = InvoiceGenerator()
            pdf_path = generator.generate_invoice(full_invoice)
            
            QMessageBox.information(
                self, "Success",
                f"PDF generated successfully!\n\nSaved to: {pdf_path}"
            )
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate PDF: {str(e)}")

