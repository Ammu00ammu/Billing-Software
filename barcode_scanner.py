"""
Barcode scanning module supporting scanner guns and camera input.
"""
import cv2
from PIL import Image
import numpy as np
from typing import Optional, Callable

# Try to import pyzbar, but make it optional
try:
    from pyzbar.pyzbar import decode as pyzbar_decode
    PYZBAR_AVAILABLE = True
except (ImportError, OSError, FileNotFoundError) as e:
    PYZBAR_AVAILABLE = False
    pyzbar_decode = None
    print(f"Warning: pyzbar not available. Camera barcode scanning will be disabled. Error: {e}")
    print("Note: Barcode scanner guns (keyboard input) will still work!")


class BarcodeScanner:
    def __init__(self):
        """Initialize barcode scanner."""
        self.camera = None
        self.is_scanning = False
        self.available = PYZBAR_AVAILABLE
    
    def is_available(self):
        """Check if barcode scanning is available."""
        return self.available
    
    def scan_from_camera(self, timeout: int = 10) -> Optional[str]:
        """
        Scan barcode from camera feed.
        Returns barcode string or None if not found.
        """
        if not self.available:
            return None
        
        if self.camera is None:
            self.camera = cv2.VideoCapture(0)
        
        if not self.camera.isOpened():
            return None
        
        start_time = cv2.getTickCount()
        timeout_seconds = timeout
        
        while True:
            ret, frame = self.camera.read()
            if not ret:
                break
            
            # Convert to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Decode barcodes
            try:
                if pyzbar_decode:
                    barcodes = pyzbar_decode(gray)
                    
                    if barcodes:
                        barcode_data = barcodes[0].data.decode('utf-8')
                        return barcode_data
            except Exception:
                return None
            
            # Check timeout
            elapsed = (cv2.getTickCount() - start_time) / cv2.getTickFrequency()
            if elapsed > timeout_seconds:
                break
        
        return None
    
    def scan_from_image(self, image_path: str) -> Optional[str]:
        """Scan barcode from image file."""
        if not self.available or not pyzbar_decode:
            return None
        try:
            image = Image.open(image_path)
            barcodes = pyzbar_decode(image)
            if barcodes:
                return barcodes[0].data.decode('utf-8')
        except Exception as e:
            print(f"Error scanning image: {e}")
        return None
    
    def scan_from_array(self, image_array: np.ndarray) -> Optional[str]:
        """Scan barcode from numpy array (for camera frames)."""
        if not self.available or not pyzbar_decode:
            return None
        try:
            barcodes = pyzbar_decode(image_array)
            if barcodes:
                return barcodes[0].data.decode('utf-8')
        except Exception as e:
            print(f"Error scanning array: {e}")
        return None
    
    def start_continuous_scan(self, callback: Callable[[str], None]):
        """Start continuous scanning with callback."""
        if not self.available:
            return False
        
        if self.camera is None:
            self.camera = cv2.VideoCapture(0)
        
        if not self.camera.isOpened():
            return False
        
        self.is_scanning = True
        
        while self.is_scanning:
            ret, frame = self.camera.read()
            if not ret:
                break
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            try:
                if pyzbar_decode:
                    barcodes = pyzbar_decode(gray)
                    
                    if barcodes:
                        barcode_data = barcodes[0].data.decode('utf-8')
                        callback(barcode_data)
                        break
            except Exception:
                break
        
        return True
    
    def stop_scanning(self):
        """Stop continuous scanning."""
        self.is_scanning = False
    
    def release_camera(self):
        """Release camera resource."""
        if self.camera:
            self.camera.release()
            self.camera = None
    
    def get_camera_frame(self):
        """Get current camera frame for display."""
        if self.camera is None:
            self.camera = cv2.VideoCapture(0)
        
        if not self.camera.isOpened():
            return None
        
        ret, frame = self.camera.read()
        if ret:
            return frame
        return None

