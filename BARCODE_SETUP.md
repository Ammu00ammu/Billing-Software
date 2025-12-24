# Barcode Scanning Setup Guide

## Current Status

The billing software **works without barcode scanning**. You can use all features except camera-based barcode scanning. You can still:
- Manually enter barcodes when adding products
- Search for products by name
- Use barcode scanner guns (they work as keyboard input)

## Enabling Barcode Scanning (Optional)

If you want to enable camera-based barcode scanning, you need to install ZBar DLLs on Windows.

### Option 1: Download Pre-built DLLs (Recommended)

1. **Download ZBar DLLs:**
   - Visit: https://github.com/mchehab/zbar/releases
   - Download the latest Windows release (e.g., `zbar-0.23.90-setup.exe` or DLL package)

2. **Extract DLLs:**
   - Extract or install the package
   - Find these files:
     - `libzbar-64.dll`
     - `libiconv.dll`

3. **Place DLLs in Python Scripts folder:**
   - Copy both DLLs to: `C:\Python312\Scripts\` (or your Python installation Scripts folder)
   - Alternatively, add them to your system PATH

4. **Restart the application:**
   - Close and reopen the billing software
   - Barcode scanning should now work!

### Option 2: Use Anaconda/Miniconda

If you're using Anaconda or Miniconda:

```bash
conda install -c conda-forge zbar
```

### Option 3: Manual Installation

1. Download ZBar source or binaries from: http://zbar.sourceforge.net/
2. Extract `libzbar-64.dll` and `libiconv.dll`
3. Place them in:
   - Python Scripts folder: `C:\Python312\Scripts\`
   - OR Python DLLs folder: `C:\Python312\DLLs\`
   - OR System32: `C:\Windows\System32\`

### Verification

After installing the DLLs, restart the application and try:
1. Go to **Inventory** → Click **📷 Scan Barcode**
2. If the camera opens and scans barcodes, it's working!

## Troubleshooting

### "Could not find module 'libzbar-64.dll'"
- Make sure the DLLs are in the correct location
- Check that you downloaded the 64-bit version (not 32-bit)
- Try placing DLLs in multiple locations (Scripts, DLLs, System32)

### "Could not find module 'libiconv.dll'"
- This DLL is required by libzbar-64.dll
- Make sure both DLLs are in the same folder
- Download libiconv separately if needed

### Camera Not Opening
- Check camera permissions in Windows Settings
- Make sure no other application is using the camera
- Try restarting the application

### Barcode Not Detecting
- Ensure good lighting
- Hold barcode steady
- Try different barcode formats
- Make sure the barcode is not damaged

## Alternative: Barcode Scanner Guns

**Good news!** Barcode scanner guns work **without any setup** - they act as keyboard input. Just:
1. Connect your barcode scanner gun via USB
2. Scan a barcode - it will automatically type the barcode number
3. The software will detect it as text input

This works immediately without installing any DLLs!

## Need Help?

If you continue to have issues:
1. The software works perfectly fine without barcode scanning
2. You can always enter barcodes manually
3. Barcode scanner guns work automatically
4. Camera scanning is optional and can be added later

