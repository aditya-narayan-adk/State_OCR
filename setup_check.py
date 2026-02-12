#!/usr/bin/env python3
"""
Pre-flight checks for OCR testing framework
Run this before test_ocr.py to verify setup
"""

import os
import sys

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("  ⚠️  Warning: Python 3.7+ recommended")
        return False
    return True

def check_dependencies():
    """Check required packages"""
    required = {
        'PyPDF2': 'PyPDF2',
        'requests': 'requests'
    }
    
    missing = []
    for display_name, import_name in required.items():
        try:
            __import__(import_name)
            print(f"✓ {display_name} installed")
        except ImportError:
            print(f"✗ {display_name} NOT installed")
            missing.append(display_name)
    
    if missing:
        print("\nInstall missing packages:")
        print("pip install PyPDF2 requests --break-system-packages")
        return False
    return True

def check_api_key():
    """Check if API key is set"""
    api_key = os.getenv("SARVAM_API_KEY", "")
    if api_key:
        print(f"✓ SARVAM_API_KEY set ({len(api_key)} characters)")
        return True
    else:
        print("✗ SARVAM_API_KEY not set")
        print("\nSet your API key:")
        print('export SARVAM_API_KEY="your_key_here"')
        return False

def check_directories():
    """Check required directories"""
    dirs = ['test_input', 'test_output', 'logs']
    all_exist = True
    
    for dir_name in dirs:
        if os.path.exists(dir_name):
            print(f"✓ {dir_name}/ exists")
        else:
            print(f"✗ {dir_name}/ missing")
            all_exist = False
    
    if not all_exist:
        print("\nCreate directories:")
        print("mkdir -p test_input test_output logs")
        return False
    return True

def check_test_files():
    """Check if test files exist"""
    test_files = [f for f in os.listdir('test_input') if f.endswith('.pdf')]
    
    if test_files:
        print(f"✓ Found {len(test_files)} PDF file(s) in test_input/")
        for f in test_files[:5]:  # Show first 5
            size_kb = os.path.getsize(os.path.join('test_input', f)) / 1024
            print(f"  - {f} ({size_kb:.1f} KB)")
        if len(test_files) > 5:
            print(f"  ... and {len(test_files) - 5} more")
        return True
    else:
        print("✗ No PDF files in test_input/")
        print("\nAdd test PDFs:")
        print("cp /path/to/your/test.pdf test_input/")
        return False

def check_api_endpoint():
    """Check if API endpoint is configured"""
    with open('test_ocr.py', 'r') as f:
        content = f.read()
        if 'https://api.sarvam.ai/vision' in content:
            print("⚠️  Using default API endpoint")
            print("  Update SARVAM_API_URL in test_ocr.py if needed")
            return True
    return True

def main():
    """Run all checks"""
    print("=" * 60)
    print("OCR Testing Framework - Pre-flight Checks")
    print("=" * 60)
    print()
    
    checks = [
        ("Python version", check_python_version),
        ("Dependencies", check_dependencies),
        ("API key", check_api_key),
        ("Directories", check_directories),
        ("Test files", check_test_files),
        ("API endpoint", check_api_endpoint)
    ]
    
    results = []
    for name, check_func in checks:
        print(f"\n{name}:")
        result = check_func()
        results.append(result)
    
    print("\n" + "=" * 60)
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"✓ All checks passed ({passed}/{total})")
        print("\nYou're ready to run:")
        print("python test_ocr.py")
    else:
        print(f"⚠️  {total - passed} check(s) failed ({passed}/{total} passed)")
        print("\nFix the issues above before running test_ocr.py")
    
    print("=" * 60)
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
