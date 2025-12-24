"""
Barcode scanner dialog with camera support.
"""
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                            QLabel, QMessageBox)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap
import cv2
import numpy as np
from barcode_scanner import BarcodeScanner

# Try to import pyzbar, but make it optional
try:
    from pyzbar.pyzbar import decode as pyzbar_decode
    PYZBAR_AVAILABLE = True
except (ImportError, OSError, FileNotFoundError):
    PYZBAR_AVAILABLE = False
    pyzbar_decode = None


class BarcodeScannerDialog(QDialog):
    """Dialog for scanning barcodes using camera."""
    
    barcode_scanned = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scanner = BarcodeScanner()
        self.captured_barcode = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_frame)
        self.init_ui()
        
        # Check if barcode scanning is available
        if not self.scanner.is_available():
            QMessageBox.warning(
                self, "Barcode Scanning Unavailable",
                "Barcode scanning is not available.\n\n"
                "To enable barcode scanning, you need to install ZBar DLLs:\n"
                "1. Download from: https://github.com/mchehab/zbar/releases\n"
                "2. Extract libzbar-64.dll and libiconv.dll\n"
                "3. Place them in your Python Scripts folder or system PATH\n\n"
                "You can still use the software without barcode scanning - "
                "just enter barcodes manually."
            )
    
    def init_ui(self):
        """Initialize dialog UI."""
        self.setWindowTitle("Barcode Scanner")
        self.setModal(True)
        self.resize(800, 600)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        
        # Instructions
        instructions = QLabel(
            "Point the camera at a barcode or use a barcode scanner gun.\n"
            "The barcode will be automatically detected."
        )
        instructions.setAlignment(Qt.AlignmentFlag.AlignCenter)
        instructions.setStyleSheet("color: #34495e; font-size: 12px; padding: 10px;")
        layout.addWidget(instructions)
        
        # Camera view
        self.camera_label = QLabel()
        self.camera_label.setMinimumSize(640, 480)
        self.camera_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.camera_label.setStyleSheet("""
            QLabel {
                background-color: #000;
                border: 2px solid #34495e;
                border-radius: 5px;
            }
        """)
        layout.addWidget(self.camera_label)
        
        # Status label
        self.status_label = QLabel("Initializing camera...")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #7f8c8d; font-size: 11px;")
        layout.addWidget(self.status_label)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(btn_layout)
        
        # Start camera
        self.start_camera()
    
    def start_camera(self):
        """Start camera feed."""
        try:
            self.scanner.camera = cv2.VideoCapture(0)
            if not self.scanner.camera.isOpened():
                self.status_label.setText("Camera not available. Please connect a camera.")
                self.status_label.setStyleSheet("color: #e74c3c; font-size: 11px;")
                return
            
            self.timer.start(30)  # Update every 30ms
            self.status_label.setText("Camera ready. Scanning for barcodes...")
            self.status_label.setStyleSheet("color: #27ae60; font-size: 11px;")
        except Exception as e:
            self.status_label.setText(f"Error: {str(e)}")
            self.status_label.setStyleSheet("color: #e74c3c; font-size: 11px;")
    
    def update_frame(self):
        """Update camera frame and scan for barcodes."""
        if not PYZBAR_AVAILABLE or not self.scanner.is_available():
            return
        
        ret, frame = self.scanner.camera.read()
        if not ret:
            return
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Scan for barcodes
        barcodes = []
        if PYZBAR_AVAILABLE and pyzbar_decode:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            try:
                barcodes = pyzbar_decode(gray)
            except Exception:
                barcodes = []
        
        # Draw barcode boxes
        for barcode in barcodes:
            points = barcode.polygon
            if len(points) == 4:
                pts = np.array(points, dtype=np.int32)
                cv2.polylines(frame, [pts], True, (0, 255, 0), 2)
            
            barcode_data = barcode.data.decode('utf-8')
            barcode_type = barcode.type
            
            # Draw text
            x, y = barcode.rect.left, barcode.rect.top
            cv2.putText(frame, f"{barcode_type}: {barcode_data}", 
                       (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.5, (0, 255, 0), 2)
            
            # Found barcode
            self.captured_barcode = barcode_data
            self.status_label.setText(f"Barcode detected: {barcode_data}")
            self.status_label.setStyleSheet("color: #27ae60; font-size: 11px; font-weight: bold;")
            
            # Auto-accept after short delay
            QTimer.singleShot(500, self.accept_scan)
        
        # Convert to QPixmap
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        qt_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_image)
        
        # Scale to fit label
        scaled_pixmap = pixmap.scaled(
            self.camera_label.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        self.camera_label.setPixmap(scaled_pixmap)
    
    def accept_scan(self):
        """Accept scanned barcode."""
        if self.captured_barcode:
            self.accept()
    
    def get_barcode(self):
        """Get captured barcode."""
        return self.captured_barcode
    
    def closeEvent(self, event):
        """Clean up on close."""
        self.timer.stop()
        self.scanner.release_camera()
        event.accept()

