#!/usr/bin/env python3
"""
Automated Setup Script
Creates directory structure and provides setup guidance
"""

import os
import sys
import subprocess

def print_header():
    print("=" * 70)
    print(" OCR Testing Framework - Automated Setup")
    print("=" * 70)
    print()

def create_directories():
    """Create required directories"""
    print("📁 Creating directory structure...")
    
    directories = ['test_input', 'test_output', 'logs']
    created = []
    
    for dir_name in directories:
        try:
            if not os.path.exists(dir_name):
                os.makedirs(dir_name)
                created.append(dir_name)
                print(f"  ✓ Created: {dir_name}/")
            else:
                print(f"  ✓ Already exists: {dir_name}/")
        except Exception as e:
            print(f"  ✗ Failed to create {dir_name}/: {e}")
            return False
    
    if created:
        print(f"\n  Created {len(created)} new director{'y' if len(created) == 1 else 'ies'}")
    print()
    return True

def check_python_version():
    """Check Python version"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    print(f"  Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("  ⚠️  Warning: Python 3.7+ recommended")
        return False
    else:
        print("  ✓ Version OK")
    print()
    return True

def install_dependencies():
    """Prompt to install dependencies"""
    print("📦 Checking dependencies...")
    
    try:
        import PyPDF2
        print("  ✓ PyPDF2 installed")
    except ImportError:
        print("  ✗ PyPDF2 not installed")
    
    try:
        import requests
        print("  ✓ requests installed")
    except ImportError:
        print("  ✗ requests not installed")
    
    print()
    response = input("  Install dependencies now? (y/n): ").strip().lower()
    
    if response == 'y':
        print("\n  Installing dependencies...")
        try:
            subprocess.run([
                sys.executable, '-m', 'pip', 'install', 
                'PyPDF2', 'requests', '--break-system-packages'
            ], check=True)
            print("  ✓ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError:
            print("  ✗ Installation failed")
            print("  Try manually: pip install PyPDF2 requests --break-system-packages")
            return False
    else:
        print("  Skipped. Install manually with:")
        print("  pip install -r requirements.txt --break-system-packages")
    
    print()
    return True

def check_api_key():
    """Check and prompt for API key"""
    print("🔑 Checking API key...")
    
    api_key = os.getenv('SARVAM_API_KEY', '')
    
    if api_key:
        print(f"  ✓ SARVAM_API_KEY is set ({len(api_key)} characters)")
        print()
        return True
    else:
        print("  ✗ SARVAM_API_KEY not set")
        print()
        print("  Set your API key with:")
        print('  export SARVAM_API_KEY="your_api_key_here"')
        print()
        print("  Or add to your shell profile (~/.bashrc or ~/.zshrc):")
        print('  echo \'export SARVAM_API_KEY="your_key"\' >> ~/.bashrc')
        print('  source ~/.bashrc')
        print()
        return False

def check_test_files():
    """Check for test files"""
    print("📄 Checking test files...")
    
    try:
        files = [f for f in os.listdir('test_input') if f.endswith('.pdf')]
        
        if files:
            print(f"  ✓ Found {len(files)} PDF file(s)")
            for f in files[:3]:
                size = os.path.getsize(os.path.join('test_input', f)) / 1024
                print(f"    - {f} ({size:.1f} KB)")
            if len(files) > 3:
                print(f"    ... and {len(files) - 3} more")
        else:
            print("  ⚠️  No PDF files found in test_input/")
            print()
            print("  Add test PDFs with:")
            print("  cp /path/to/your/test*.pdf test_input/")
            print()
            print("  Recommended: Start with 5-10 representative files")
    except FileNotFoundError:
        print("  ⚠️  test_input/ directory not found")
    
    print()

def update_api_endpoint():
    """Prompt to check API endpoint"""
    print("🌐 API Configuration...")
    print("  ⚠️  Remember to update SARVAM_API_URL in test_ocr.py")
    print("  Current default: https://api.sarvam.ai/vision")
    print()
    print("  Check Sarvam documentation for the correct endpoint")
    print()

def print_next_steps():
    """Print next steps"""
    print("=" * 70)
    print(" Setup Complete - Next Steps")
    print("=" * 70)
    print()
    print("1. Verify everything:")
    print("   python setup_check.py")
    print()
    print("2. Add test PDF files (if not done):")
    print("   cp /path/to/test*.pdf test_input/")
    print()
    print("3. Update API endpoint in test_ocr.py (if needed)")
    print()
    print("4. Run main test:")
    print("   python test_ocr.py")
    print()
    print("5. Analyze results:")
    print("   python analyze_results.py")
    print()
    print("6. Manual evaluation:")
    print("   Fill evaluation_template.csv")
    print()
    print("=" * 70)
    print()
    print("📖 For detailed instructions, see:")
    print("   - QUICKSTART.md (5-minute guide)")
    print("   - README.md (full documentation)")
    print()
    print("🎯 Goal: Test 5-10 files to evaluate OCR quality")
    print("   Success: 90%+ files with readable score ≥4")
    print()
    print("=" * 70)

def main():
    """Run setup"""
    print_header()
    
    # Create directories
    if not create_directories():
        print("⚠️  Directory creation failed. Fix issues and try again.")
        sys.exit(1)
    
    # Check Python
    check_python_version()
    
    # Install dependencies
    install_dependencies()
    
    # Check API key
    api_key_set = check_api_key()
    
    # Check for test files
    check_test_files()
    
    # Remind about API endpoint
    update_api_endpoint()
    
    # Print next steps
    print_next_steps()
    
    if not api_key_set:
        print("⚠️  Setup incomplete: API key not set")
        print("   Set SARVAM_API_KEY and run setup_check.py")
    else:
        print("✅ Setup complete! Run: python setup_check.py to verify")

if __name__ == "__main__":
    main()
