"""
Database module for managing all data storage and retrieval.
"""
import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple


class Database:
    def __init__(self, db_path: str = "billing_software.db"):
        """Initialize database connection and create tables if they don't exist."""
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()
    
    def create_tables(self):
        """Create all necessary tables."""
        cursor = self.conn.cursor()
        
        # Products/Inventory table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                barcode TEXT UNIQUE,
                sku TEXT UNIQUE,
                description TEXT,
                category TEXT,
                price REAL NOT NULL,
                cost REAL,
                stock_quantity INTEGER DEFAULT 0,
                min_stock_level INTEGER DEFAULT 0,
                unit TEXT DEFAULT 'pcs',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Customers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                address TEXT,
                city TEXT,
                state TEXT,
                zip_code TEXT,
                gstin TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Sales/Invoices table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT UNIQUE NOT NULL,
                customer_id INTEGER,
                customer_name TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                subtotal REAL NOT NULL,
                tax_rate REAL DEFAULT 0,
                tax_amount REAL DEFAULT 0,
                discount REAL DEFAULT 0,
                total REAL NOT NULL,
                payment_method TEXT,
                status TEXT DEFAULT 'paid',
                notes TEXT,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            )
        """)
        
        # Invoice items table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS invoice_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total_price REAL NOT NULL,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id),
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)
        
        # Stock movements table (for inventory tracking)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_movements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                movement_type TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                reference TEXT,
                notes TEXT,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products(id)
            )
        """)
        
        self.conn.commit()
    
    # Product/Inventory methods
    def add_product(self, name: str, price: float, barcode: str = None, 
                   sku: str = None, description: str = None, category: str = None,
                   cost: float = None, stock_quantity: int = 0, 
                   min_stock_level: int = 0, unit: str = 'pcs') -> int:
        """Add a new product to inventory."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO products (name, barcode, sku, description, category, 
                                price, cost, stock_quantity, min_stock_level, unit)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, barcode, sku, description, category, price, cost, 
              stock_quantity, min_stock_level, unit))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_product_by_barcode(self, barcode: str) -> Optional[Dict]:
        """Get product by barcode."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products WHERE barcode = ?", (barcode,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_product_by_id(self, product_id: int) -> Optional[Dict]:
        """Get product by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def get_all_products(self, search: str = None, category: str = None) -> List[Dict]:
        """Get all products with optional search and category filter."""
        cursor = self.conn.cursor()
        query = "SELECT * FROM products WHERE 1=1"
        params = []
        
        if search:
            query += " AND (name LIKE ? OR barcode LIKE ? OR sku LIKE ?)"
            search_term = f"%{search}%"
            params.extend([search_term, search_term, search_term])
        
        if category:
            query += " AND category = ?"
            params.append(category)
        
        query += " ORDER BY name"
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    def update_product(self, product_id: int, **kwargs) -> bool:
        """Update product information."""
        if not kwargs:
            return False
        
        allowed_fields = ['name', 'barcode', 'sku', 'description', 'category', 
                         'price', 'cost', 'stock_quantity', 'min_stock_level', 'unit']
        updates = []
        values = []
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                updates.append(f"{key} = ?")
                values.append(value)
        
        if not updates:
            return False
        
        updates.append("updated_at = ?")
        values.append(datetime.now().isoformat())
        values.append(product_id)
        
        cursor = self.conn.cursor()
        cursor.execute(f"UPDATE products SET {', '.join(updates)} WHERE id = ?", values)
        self.conn.commit()
        return cursor.rowcount > 0
    
    def delete_product(self, product_id: int) -> bool:
        """Delete a product."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
        self.conn.commit()
        return cursor.rowcount > 0
    
    def update_stock(self, product_id: int, quantity_change: int, 
                    movement_type: str = 'sale', reference: str = None, 
                    notes: str = None):
        """Update product stock quantity."""
        cursor = self.conn.cursor()
        
        # Update product stock
        cursor.execute("""
            UPDATE products 
            SET stock_quantity = stock_quantity + ?, updated_at = ?
            WHERE id = ?
        """, (quantity_change, datetime.now().isoformat(), product_id))
        
        # Record stock movement
        cursor.execute("""
            INSERT INTO stock_movements (product_id, movement_type, quantity, reference, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (product_id, movement_type, quantity_change, reference, notes))
        
        self.conn.commit()
    
    # Customer methods
    def add_customer(self, name: str, email: str = None, phone: str = None,
                    address: str = None, city: str = None, state: str = None,
                    zip_code: str = None, gstin: str = None) -> int:
        """Add a new customer."""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO customers (name, email, phone, address, city, state, zip_code, gstin)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, email, phone, address, city, state, zip_code, gstin))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_all_customers(self, search: str = None) -> List[Dict]:
        """Get all customers with optional search."""
        cursor = self.conn.cursor()
        if search:
            cursor.execute("""
                SELECT * FROM customers 
                WHERE name LIKE ? OR email LIKE ? OR phone LIKE ?
                ORDER BY name
            """, (f"%{search}%", f"%{search}%", f"%{search}%"))
        else:
            cursor.execute("SELECT * FROM customers ORDER BY name")
        return [dict(row) for row in cursor.fetchall()]
    
    def get_customer(self, customer_id: int) -> Optional[Dict]:
        """Get customer by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM customers WHERE id = ?", (customer_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def update_customer(self, customer_id: int, **kwargs) -> bool:
        """Update customer information."""
        if not kwargs:
            return False
        
        allowed_fields = ['name', 'email', 'phone', 'address', 'city', 'state', 'zip_code', 'gstin']
        updates = []
        values = []
        
        for key, value in kwargs.items():
            if key in allowed_fields:
                updates.append(f"{key} = ?")
                values.append(value)
        
        if not updates:
            return False
        
        values.append(customer_id)
        
        cursor = self.conn.cursor()
        cursor.execute(f"UPDATE customers SET {', '.join(updates)} WHERE id = ?", values)
        self.conn.commit()
        return cursor.rowcount > 0
    
    # Invoice methods
    def create_invoice(self, invoice_number: str, customer_id: int = None,
                      customer_name: str = None, items: List[Dict] = None,
                      tax_rate: float = 0, discount: float = 0,
                      payment_method: str = 'cash', notes: str = None) -> int:
        """Create a new invoice."""
        if not items:
            return None
        
        cursor = self.conn.cursor()
        
        # Calculate totals
        subtotal = sum(item['total_price'] for item in items)
        tax_amount = subtotal * (tax_rate / 100)
        total = subtotal + tax_amount - discount
        
        # Insert invoice
        cursor.execute("""
            INSERT INTO invoices (invoice_number, customer_id, customer_name, 
                                subtotal, tax_rate, tax_amount, discount, total,
                                payment_method, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (invoice_number, customer_id, customer_name, subtotal, tax_rate,
              tax_amount, discount, total, payment_method, notes))
        
        invoice_id = cursor.lastrowid
        
        # Insert invoice items
        for item in items:
            cursor.execute("""
                INSERT INTO invoice_items (invoice_id, product_id, product_name,
                                         quantity, unit_price, total_price)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (invoice_id, item['product_id'], item['product_name'],
                  item['quantity'], item['unit_price'], item['total_price']))
            
            # Update stock
            self.update_stock(item['product_id'], -item['quantity'], 
                            'sale', invoice_number, 'Invoice sale')
        
        self.conn.commit()
        return invoice_id
    
    def get_invoice(self, invoice_id: int) -> Optional[Dict]:
        """Get invoice with items."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,))
        invoice = cursor.fetchone()
        if not invoice:
            return None
        
        invoice_dict = dict(invoice)
        
        # Get invoice items
        cursor.execute("SELECT * FROM invoice_items WHERE invoice_id = ?", (invoice_id,))
        invoice_dict['items'] = [dict(row) for row in cursor.fetchall()]
        
        return invoice_dict
    
    def get_all_invoices(self, start_date: str = None, end_date: str = None) -> List[Dict]:
        """Get all invoices with optional date range."""
        cursor = self.conn.cursor()
        query = "SELECT * FROM invoices WHERE 1=1"
        params = []
        
        if start_date:
            query += " AND DATE(date) >= DATE(?)"
            params.append(start_date)
        
        if end_date:
            query += " AND DATE(date) <= DATE(?)"
            params.append(end_date)
        
        query += " ORDER BY date DESC"
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    # Sales analysis methods
    def get_sales_summary(self, start_date: str = None, end_date: str = None) -> Dict:
        """Get sales summary statistics."""
        cursor = self.conn.cursor()
        query = """
            SELECT 
                COUNT(*) as total_invoices,
                SUM(total) as total_revenue,
                SUM(subtotal) as total_subtotal,
                SUM(tax_amount) as total_tax,
                SUM(discount) as total_discount
            FROM invoices
            WHERE 1=1
        """
        params = []
        
        if start_date:
            query += " AND DATE(date) >= DATE(?)"
            params.append(start_date)
        
        if end_date:
            query += " AND DATE(date) <= DATE(?)"
            params.append(end_date)
        
        cursor.execute(query, params)
        result = cursor.fetchone()
        return dict(result) if result else {}
    
    def get_top_products(self, limit: int = 10, start_date: str = None, 
                        end_date: str = None) -> List[Dict]:
        """Get top selling products."""
        cursor = self.conn.cursor()
        query = """
            SELECT 
                p.id,
                p.name,
                p.barcode,
                SUM(ii.quantity) as total_quantity,
                SUM(ii.total_price) as total_revenue
            FROM invoice_items ii
            JOIN products p ON ii.product_id = p.id
            JOIN invoices i ON ii.invoice_id = i.id
            WHERE 1=1
        """
        params = []
        
        if start_date:
            query += " AND DATE(i.date) >= DATE(?)"
            params.append(start_date)
        
        if end_date:
            query += " AND DATE(i.date) <= DATE(?)"
            params.append(end_date)
        
        query += """
            GROUP BY p.id, p.name, p.barcode
            ORDER BY total_quantity DESC
            LIMIT ?
        """
        params.append(limit)
        
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    def get_sales_by_date(self, start_date: str = None, end_date: str = None) -> List[Dict]:
        """Get sales grouped by date."""
        cursor = self.conn.cursor()
        query = """
            SELECT 
                DATE(date) as sale_date,
                COUNT(*) as invoice_count,
                SUM(total) as daily_revenue
            FROM invoices
            WHERE 1=1
        """
        params = []
        
        if start_date:
            query += " AND DATE(date) >= DATE(?)"
            params.append(start_date)
        
        if end_date:
            query += " AND DATE(date) <= DATE(?)"
            params.append(end_date)
        
        query += " GROUP BY DATE(date) ORDER BY sale_date DESC"
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]
    
    def close(self):
        """Close database connection."""
        self.conn.close()

