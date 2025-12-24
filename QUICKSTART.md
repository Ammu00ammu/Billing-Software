# Quick Start Guide

## Installation

1. **Install Python 3.8 or higher**
   - Download from https://www.python.org/downloads/
   - Make sure to check "Add Python to PATH" during installation

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the Application**
   ```bash
   python main.py
   ```

## First Time Setup

When you first run the application, a database file (`billing_software.db`) will be automatically created.

## Getting Started

### 1. Add Products to Inventory
- Click on **📦 Inventory** in the sidebar
- Click **➕ Add Product** button
- Fill in product details (name and price are required)
- Use **📷 Scan** button to scan barcode with camera
- Products can be searched by name, barcode, or SKU

### 2. Add Customers (Optional)
- Click on **👥 Customers** in the sidebar
- Click **➕ Add Customer** button
- Fill in customer information
- Customers can be selected during checkout

### 3. Create a Sale
- Click on **🛒 Sales** in the sidebar
- Search for products or scan barcode to add to cart
- Adjust quantities using +/- buttons
- Select customer (optional)
- Set tax rate and discount if needed
- Choose payment method
- Click **💳 Checkout & Generate Invoice**

### 4. View Invoices
- Click on **🧾 Invoices** in the sidebar
- View all invoices with date filters
- Click **👁️ View** to see invoice details
- Click **📄 PDF** to generate/download PDF invoice

### 5. View Sales Analysis
- Click on **📊 Analysis** in the sidebar
- View sales summary cards
- See sales trend chart
- Check top selling products
- Use date filters to analyze specific periods

## Features

### Barcode Scanning
- **Camera Scanning**: Click the 📷 Scan button to use your webcam
- **Scanner Gun**: Barcode scanner guns work automatically - just scan and the product will be added
- **Mobile Camera**: You can also use your mobile phone camera through the scanning dialog

### Keyboard Shortcuts
- **Enter** in product search: Add product to cart
- **Escape**: Close dialogs

### Tips
- Products with low stock levels are highlighted in inventory
- Invoice PDFs are saved in the `invoices/` folder
- All data is stored locally in `billing_software.db`
- Use search filters to quickly find products, customers, or invoices

## Troubleshooting

### Camera Not Working
- Make sure your camera is connected and not being used by another application
- Check camera permissions in your system settings
- Try restarting the application

### Database Errors
- If you encounter database errors, delete `billing_software.db` and restart the application
- Make sure you have write permissions in the application directory

### Import Errors
- Make sure all dependencies are installed: `pip install -r requirements.txt`
- Check that you're using Python 3.8 or higher

## Support

For issues or questions, please check the README.md file or contact support.

