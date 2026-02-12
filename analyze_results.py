#!/usr/bin/env python3
"""
Quick Analysis of OCR Test Results (Updated for SDK)
Run after test_ocr.py completes
"""

import os
import json
from pathlib import Path
from collections import Counter

def load_summary():
    """Load test summary JSON"""
    summary_path = "logs/test_summary.json"
    if not os.path.exists(summary_path):
        print("[ERROR] No test summary found. Run test_ocr.py first.")
        return None
    
    with open(summary_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def analyze_performance(summary):
    """Analyze performance metrics"""
    print("\n" + "="*60)
    print("PERFORMANCE ANALYSIS")
    print("="*60)
    
    total = summary['total_files']
    successful = summary['successful']
    failed = total - successful
    
    print(f"\nProcessing Summary:")
    print(f"  Total files: {total}")
    print(f"  Successful: {successful} ({successful/total*100:.1f}%)")
    print(f"  Failed: {failed} ({failed/total*100:.1f}%)")
    
    if successful > 0:
        # API timing
        api_times = [r['ocr_call']['elapsed_time'] 
                    for r in summary['results'] 
                    if r.get('ocr_call', {}).get('elapsed_time')]
        
        if api_times:
            print(f"\nAPI Response Times:")
            print(f"  Average: {sum(api_times)/len(api_times):.2f}s")
            print(f"  Min: {min(api_times):.2f}s")
            print(f"  Max: {max(api_times):.2f}s")
        
        # File sizes
        file_sizes = [r['ocr_call'].get('file_size', 0) / 1024  # Convert to KB
                     for r in summary['results'] 
                     if r.get('ocr_call', {}).get('file_size')]
        
        if file_sizes:
            print(f"\nFile Sizes:")
            print(f"  Average: {sum(file_sizes)/len(file_sizes):.1f} KB")
            print(f"  Min: {min(file_sizes):.1f} KB")
            print(f"  Max: {max(file_sizes):.1f} KB")

def analyze_native_text(summary):
    """Analyze native text detection"""
    print("\n" + "="*60)
    print("NATIVE TEXT DETECTION")
    print("="*60)
    
    total = len(summary['results'])
    if total == 0: return
    
    native_detected = sum(1 for r in summary['results'] 
                         if r.get('native_probe', {}).get('has_native_text'))
    scanned = total - native_detected
    
    print(f"\nDocument Types:")
    print(f"  Likely scanned: {scanned} ({scanned/total*100:.1f}%)")
    print(f"  Has native text: {native_detected} ({native_detected/total*100:.1f}%)")

def analyze_failures(summary):
    """Analyze failures"""
    failures = [r for r in summary['results'] 
               if not r.get('ocr_call', {}).get('success')]
    
    if not failures:
        print("\n[OK] No failures detected")
        return
    
    print("\n" + "="*60)
    print("FAILURE ANALYSIS")
    print("="*60)
    
    for failure in failures:
        print(f"\n[ERROR] {failure['filename']}")
        error = failure.get('ocr_call', {}).get('error', 'Unknown error')
        print(f"   Error: {error}")

def check_output_files():
    """Check if output files were created"""
    print("\n" + "="*60)
    print("OUTPUT DIRECTORIES")
    print("="*60)
    
    test_output_path = Path(r"D:\AIO\Indian Acts\State_Acts\test-output")
    if not test_output_path.exists():
        print("[ERROR] test-output directory missing")
        return
        
    output_dirs = [d for d in test_output_path.iterdir() if d.is_dir()]
    
    print(f"\nProcessed file directories: {len(output_dirs)}")
    for d in output_dirs:
        zip_file = d / "output.zip"
        extracted_dir = d / "extracted"
        has_zip = "[OK]" if zip_file.exists() else "[FAIL]"
        has_extracted = "[OK]" if extracted_dir.exists() else "[FAIL]"
        print(f"  - {d.name}: ZIP {has_zip}, Extracted {has_extracted}")

def main():
    """Run analysis"""
    print("="*60)
    print("OCR TEST RESULTS ANALYSIS (SDK VERSION)")
    print("="*60)
    
    summary = load_summary()
    if not summary:
        return
    
    print(f"\nTest Date: {summary['test_date']}")
    print(f"Total Processing Time: {summary['total_time']:.2f}s")
    
    analyze_performance(summary)
    analyze_native_text(summary)
    analyze_failures(summary)
    check_output_files()
    
    print("\n" + "="*60)
    print("NEXT STEPS")
    print("="*60)
    print("""
1. Review individual output directories in test_output/
2. Check the 'extracted' folder for HTML or Markdown files
3. Compare the OCR output with original PDFs
4. Fill out evaluation_template.csv based on visual inspection
    """)
    print("="*60)

if __name__ == "__main__":
    main()
