"""
Sales analysis and reporting widget.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                            QLabel, QTableWidget, QTableWidgetItem, QDateEdit,
                            QHeaderView, QFrame)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from datetime import datetime
import matplotlib
# Try to use QtAgg backend for PyQt6, fallback to Qt5Agg if not available
try:
    matplotlib.use('QtAgg')
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
except (ImportError, ValueError):
    matplotlib.use('Qt5Agg')
    from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt
from matplotlib.figure import Figure


class AnalysisWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.init_ui()
        self.load_analysis()
    
    def init_ui(self):
        """Initialize UI."""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("Sales Analysis & Reports")
        title_font = QFont()
        title_font.setPointSize(20)
        title_font.setBold(True)
        title.setFont(title_font)
        title.setStyleSheet("color: #2c3e50;")
        header_layout.addWidget(title)
        header_layout.addStretch()
        
        # Date filters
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
        # Set to 1 year ago to show all data by default
        self.start_date.setDate(QDate.currentDate().addDays(-365))
        self.start_date.setCalendarPopup(True)
        self.start_date.dateChanged.connect(self.load_analysis)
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
        self.end_date.dateChanged.connect(self.load_analysis)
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
        refresh_btn.clicked.connect(self.load_analysis)
        filter_layout.addWidget(refresh_btn)
        
        header_layout.addLayout(filter_layout)
        layout.addLayout(header_layout)
        
        # Summary cards
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(12)
        
        self.total_revenue_card = self.create_summary_card("Total Revenue", "₹0.00", "#27ae60")
        self.total_invoices_card = self.create_summary_card("Total Invoices", "0", "#3498db")
        self.avg_order_card = self.create_summary_card("Avg Order Value", "₹0.00", "#9b59b6")
        self.top_product_card = self.create_summary_card("Top Product", "N/A", "#e67e22")
        
        cards_layout.addWidget(self.total_revenue_card)
        cards_layout.addWidget(self.total_invoices_card)
        cards_layout.addWidget(self.avg_order_card)
        cards_layout.addWidget(self.top_product_card)
        
        layout.addLayout(cards_layout)
        
        # Charts and tables layout
        content_layout = QHBoxLayout()
        
        # Left - Chart
        chart_frame = QFrame()
        chart_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 5px;
            }
        """)
        chart_layout = QVBoxLayout(chart_frame)
        chart_layout.setContentsMargins(15, 15, 15, 15)
        chart_layout.setSpacing(10)
        
        chart_label = QLabel("Sales Trend")
        chart_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        chart_label.setStyleSheet("color: #2c3e50;")
        chart_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        chart_layout.addWidget(chart_label)
        
        self.chart_canvas = FigureCanvas(Figure(figsize=(8, 4)))
        chart_layout.addWidget(self.chart_canvas)
        
        content_layout.addWidget(chart_frame, stretch=2)
        
        # Right - Top products table
        table_frame = QFrame()
        table_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 5px;
            }
        """)
        table_layout = QVBoxLayout(table_frame)
        table_layout.setContentsMargins(15, 15, 15, 15)
        table_layout.setSpacing(10)
        
        table_label = QLabel("Top Selling Products")
        table_label.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        table_label.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        table_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        table_layout.addWidget(table_label)
        
        self.top_products_table = QTableWidget()
        self.top_products_table.setColumnCount(4)
        self.top_products_table.setHorizontalHeaderLabels(["Product", "Quantity Sold", "Revenue", "Rank"])
        self.top_products_table.horizontalHeader().setStretchLastSection(True)
        self.top_products_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.top_products_table.setAlternatingRowColors(True)
        self.top_products_table.setStyleSheet("""
            QTableWidget {
                gridline-color: #e0e0e0;
                background-color: white;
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
                padding: 8px;
                border: none;
                font-weight: bold;
            }
        """)
        table_layout.addWidget(self.top_products_table)
        
        content_layout.addWidget(table_frame, stretch=1)
        
        layout.addLayout(content_layout)
    
    def create_summary_card(self, title, value, color):
        """Create a summary card widget."""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 10px;
                padding: 20px;
            }}
        """)
        card.setFixedHeight(120)
        
        layout = QVBoxLayout(card)
        layout.setSpacing(5)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("color: white; font-size: 12px;")
        layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setStyleSheet("color: white; font-size: 24px; font-weight: bold;")
        layout.addWidget(value_label)
        
        layout.addStretch()
        
        return card
    
    def load_analysis(self):
        """Load and display analysis data."""
        try:
            start_date = self.start_date.date().toString("yyyy-MM-dd")
            end_date = self.end_date.date().toString("yyyy-MM-dd")
            
            # Get summary
            summary = self.db.get_sales_summary(start_date=start_date, end_date=end_date)
            
            total_revenue = summary.get('total_revenue', 0) or 0
            total_invoices = summary.get('total_invoices', 0) or 0
            avg_order = total_revenue / total_invoices if total_invoices > 0 else 0
            
            # Update summary cards
            self.update_card_value(self.total_revenue_card, f"₹{total_revenue:,.2f}")
            self.update_card_value(self.total_invoices_card, str(total_invoices))
            self.update_card_value(self.avg_order_card, f"₹{avg_order:,.2f}")
            
            # Get top products
            top_products = self.db.get_top_products(limit=10, start_date=start_date, end_date=end_date)
            
            if top_products:
                top_product_name = top_products[0]['name']
                self.update_card_value(self.top_product_card, top_product_name[:20])
            else:
                self.update_card_value(self.top_product_card, "N/A")
            
            # Load top products table
            self.top_products_table.setRowCount(len(top_products))
            for row, product in enumerate(top_products):
                self.top_products_table.setItem(row, 0, QTableWidgetItem(product['name']))
                self.top_products_table.setItem(row, 1, QTableWidgetItem(str(product['total_quantity'])))
                self.top_products_table.setItem(row, 2, QTableWidgetItem(f"₹{product['total_revenue']:.2f}"))
                self.top_products_table.setItem(row, 3, QTableWidgetItem(f"#{row + 1}"))
            
            self.top_products_table.resizeColumnsToContents()
            
            # Load sales chart
            self.load_sales_chart(start_date, end_date)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load analysis data: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def update_card_value(self, card, value):
        """Update value in summary card."""
        layout = card.layout()
        if layout and layout.count() > 1:
            value_label = layout.itemAt(1).widget()
            if value_label:
                value_label.setText(value)
    
    def load_sales_chart(self, start_date, end_date):
        """Load and display sales trend chart."""
        try:
            sales_data = self.db.get_sales_by_date(start_date=start_date, end_date=end_date)
            
            if not sales_data:
                # Show empty chart message
                self.chart_canvas.figure.clear()
                ax = self.chart_canvas.figure.add_subplot(111)
                ax.text(0.5, 0.5, 'No sales data available\nfor the selected date range', 
                       ha='center', va='center', transform=ax.transAxes,
                       fontsize=12, color='#7f8c8d')
                ax.set_xticks([])
                ax.set_yticks([])
                self.chart_canvas.draw()
                return
            
            # Prepare data
            dates = []
            revenues = []
            
            for item in reversed(sales_data):  # Reverse to show chronological order
                date_str = item.get('sale_date', '')
                if date_str:
                    dates.append(date_str)
                    revenues.append(float(item.get('daily_revenue', 0) or 0))
            
            if not dates:
                return
            
            # Clear previous plot
            self.chart_canvas.figure.clear()
            ax = self.chart_canvas.figure.add_subplot(111)
            
            # Plot
            ax.plot(range(len(dates)), revenues, marker='o', linewidth=2, markersize=6, color='#3498db')
            ax.fill_between(range(len(dates)), revenues, alpha=0.3, color='#3498db')
            ax.set_xlabel('Date', fontsize=10, color='#2c3e50')
            ax.set_ylabel('Revenue (₹)', fontsize=10, color='#2c3e50')
            ax.set_title('Daily Sales Trend', fontsize=12, fontweight='bold', color='#2c3e50')
            ax.grid(True, alpha=0.3)
            
            # Set x-axis labels
            if len(dates) <= 10:
                ax.set_xticks(range(len(dates)))
                ax.set_xticklabels([d[:10] if len(d) > 10 else d for d in dates], rotation=45, ha='right')
            else:
                # Show every nth label
                step = max(1, len(dates) // 10)
                ax.set_xticks(range(0, len(dates), step))
                ax.set_xticklabels([dates[i][:10] if len(dates[i]) > 10 else dates[i] 
                                   for i in range(0, len(dates), step)], rotation=45, ha='right')
            
            # Format y-axis as currency
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'₹{x:,.0f}'))
            ax.tick_params(colors='#2c3e50')
            
            self.chart_canvas.figure.tight_layout()
            self.chart_canvas.draw()
        except Exception as e:
            # Show error message on chart
            self.chart_canvas.figure.clear()
            ax = self.chart_canvas.figure.add_subplot(111)
            ax.text(0.5, 0.5, f'Error loading chart:\n{str(e)}', 
                   ha='center', va='center', transform=ax.transAxes,
                   fontsize=10, color='#e74c3c')
            ax.set_xticks([])
            ax.set_yticks([])
            self.chart_canvas.draw()

