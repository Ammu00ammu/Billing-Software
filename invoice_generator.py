"""
Invoice PDF generation module.
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
from datetime import datetime
from typing import Dict, List
import os


class InvoiceGenerator:
    def __init__(self):
        """Initialize invoice generator."""
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom paragraph styles."""
        self.styles.add(ParagraphStyle(
            name='InvoiceTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        self.styles.add(ParagraphStyle(
            name='InvoiceHeader',
            parent=self.styles['Normal'],
            fontSize=12,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=12
        ))
        
        self.styles.add(ParagraphStyle(
            name='InvoiceFooter',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#7f8c8d'),
            alignment=TA_CENTER
        ))
    
    def generate_invoice(self, invoice_data: Dict, output_path: str = None) -> str:
        """
        Generate PDF invoice from invoice data.
        
        Args:
            invoice_data: Dictionary containing invoice information
            output_path: Optional output file path
            
        Returns:
            Path to generated PDF file
        """
        if output_path is None:
            output_dir = "invoices"
            os.makedirs(output_dir, exist_ok=True)
            output_path = os.path.join(output_dir, f"invoice_{invoice_data['invoice_number']}.pdf")
        
        doc = SimpleDocTemplate(output_path, pagesize=A4,
                              rightMargin=0.75*inch, leftMargin=0.75*inch,
                              topMargin=0.75*inch, bottomMargin=0.75*inch)
        
        story = []
        
        # Title
        story.append(Paragraph("INVOICE", self.styles['InvoiceTitle']))
        story.append(Spacer(1, 0.3*inch))
        
        # Invoice details table
        invoice_info_data = [
            ['Invoice Number:', invoice_data.get('invoice_number', 'N/A')],
            ['Date:', self.format_date(invoice_data.get('date'))],
            ['Status:', invoice_data.get('status', 'Paid').upper()],
        ]
        
        invoice_info_table = Table(invoice_info_data, colWidths=[2*inch, 3*inch])
        invoice_info_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        story.append(invoice_info_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Customer information
        if invoice_data.get('customer_name'):
            story.append(Paragraph("<b>Bill To:</b>", self.styles['InvoiceHeader']))
            customer_info = invoice_data.get('customer_name', '')
            if invoice_data.get('customer_address'):
                customer_info += f"<br/>{invoice_data.get('customer_address')}"
            if invoice_data.get('customer_phone'):
                customer_info += f"<br/>Phone: {invoice_data.get('customer_phone')}"
            if invoice_data.get('customer_email'):
                customer_info += f"<br/>Email: {invoice_data.get('customer_email')}"
            story.append(Paragraph(customer_info, self.styles['Normal']))
            story.append(Spacer(1, 0.3*inch))
        
        # Items table
        items_data = [['Item', 'Quantity', 'Unit Price', 'Total']]
        
        for item in invoice_data.get('items', []):
            items_data.append([
                item.get('product_name', 'N/A'),
                str(item.get('quantity', 0)),
                f"₹{item.get('unit_price', 0):.2f}",
                f"₹{item.get('total_price', 0):.2f}"
            ])
        
        items_table = Table(items_data, colWidths=[3*inch, 1*inch, 1.5*inch, 1.5*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
            ('ALIGN', (3, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
        ]))
        
        story.append(items_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Totals
        totals_data = []
        subtotal = invoice_data.get('subtotal', 0)
        tax_rate = invoice_data.get('tax_rate', 0)
        tax_amount = invoice_data.get('tax_amount', 0)
        discount = invoice_data.get('discount', 0)
        total = invoice_data.get('total', 0)
        
        totals_data.append(['Subtotal:', f"₹{subtotal:.2f}"])
        if tax_rate > 0:
            totals_data.append([f'Tax ({tax_rate}%):', f"₹{tax_amount:.2f}"])
        if discount > 0:
            totals_data.append(['Discount:', f"-₹{discount:.2f}"])
        totals_data.append(['<b>TOTAL:</b>', f"<b>₹{total:.2f}</b>"])
        
        totals_table = Table(totals_data, colWidths=[4*inch, 2*inch])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        story.append(totals_table)
        story.append(Spacer(1, 0.4*inch))
        
        # Payment method
        if invoice_data.get('payment_method'):
            story.append(Paragraph(
                f"<b>Payment Method:</b> {invoice_data.get('payment_method', '').upper()}",
                self.styles['Normal']
            ))
            story.append(Spacer(1, 0.2*inch))
        
        # Notes
        if invoice_data.get('notes'):
            story.append(Paragraph("<b>Notes:</b>", self.styles['Normal']))
            story.append(Paragraph(invoice_data.get('notes'), self.styles['Normal']))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        footer_text = "Thank you for your business!"
        story.append(Paragraph(footer_text, self.styles['InvoiceFooter']))
        
        doc.build(story)
        return output_path
    
    def format_date(self, date_str):
        """Format date string for display."""
        if not date_str:
            return datetime.now().strftime("%B %d, %Y")
        
        try:
            if isinstance(date_str, str):
                dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            else:
                dt = date_str
            return dt.strftime("%B %d, %Y")
        except:
            return str(date_str)

