#!/usr/bin/env python3
"""
Simple Text Comparison Utility
Helps with manual evaluation by showing key metrics
"""

import sys
import unicodedata
from pathlib import Path

def analyze_text(text):
    """Analyze text characteristics"""
    if not text:
        return {
            "total_chars": 0,
            "total_lines": 0,
            "blank_lines": 0,
            "avg_line_length": 0,
            "has_regional_chars": False,
            "section_numbers": []
        }
    
    lines = text.split('\n')
    blank_lines = sum(1 for line in lines if not line.strip())
    non_blank_lines = [line for line in lines if line.strip()]
    
    # Check for regional characters
    has_regional = any(
        unicodedata.category(c)[0] not in ('L', 'N', 'P', 'Z', 'S')
        or ord(c) > 128
        for c in text
    )
    
    # Find section numbers (e.g., 1.1, 2.3.4, etc.)
    import re
    section_pattern = r'\b\d+(\.\d+)+\b'
    section_numbers = re.findall(section_pattern, text)
    
    avg_line_len = sum(len(line) for line in non_blank_lines) / len(non_blank_lines) if non_blank_lines else 0
    
    return {
        "total_chars": len(text),
        "total_lines": len(lines),
        "blank_lines": blank_lines,
        "avg_line_length": avg_line_len,
        "has_regional_chars": has_regional,
        "section_numbers": section_numbers[:10]  # First 10
    }

def count_broken_patterns(text):
    """Count potentially broken patterns"""
    if not text:
        return {}
    
    # Common OCR issues
    excessive_spaces = text.count('  ')  # Double spaces
    orphan_chars = len([c for c in text if c in '।॥'])  # Devanagari punctuation alone
    
    # Line breaks in mid-word (rough heuristic)
    broken_words = 0
    lines = text.split('\n')
    for i in range(len(lines) - 1):
        if lines[i] and not lines[i][-1].isspace() and lines[i][-1] not in '.!?।॥':
            if lines[i+1] and lines[i+1][0].islower():
                broken_words += 1
    
    return {
        "excessive_spaces": excessive_spaces,
        "potential_broken_words": broken_words,
        "orphan_punctuation": orphan_chars
    }

def compare_files(file1, file2):
    """Compare two text files"""
    
    # Read files
    try:
        with open(file1, 'r', encoding='utf-8') as f:
            text1 = f.read()
    except Exception as e:
        print(f"Error reading {file1}: {e}")
        return
    
    try:
        with open(file2, 'r', encoding='utf-8') as f:
            text2 = f.read()
    except Exception as e:
        print(f"Error reading {file2}: {e}")
        return
    
    # Analyze both
    analysis1 = analyze_text(text1)
    analysis2 = analyze_text(text2)
    
    issues1 = count_broken_patterns(text1)
    issues2 = count_broken_patterns(text2)
    
    # Print comparison
    print("="*70)
    print("TEXT COMPARISON")
    print("="*70)
    print(f"\nFile 1: {file1}")
    print(f"File 2: {file2}")
    
    print("\n" + "-"*70)
    print("BASIC METRICS")
    print("-"*70)
    print(f"{'Metric':<30} {'File 1':>15} {'File 2':>15}")
    print("-"*70)
    print(f"{'Total characters':<30} {analysis1['total_chars']:>15} {analysis2['total_chars']:>15}")
    print(f"{'Total lines':<30} {analysis1['total_lines']:>15} {analysis2['total_lines']:>15}")
    print(f"{'Blank lines':<30} {analysis1['blank_lines']:>15} {analysis2['blank_lines']:>15}")
    print(f"{'Avg line length':<30} {analysis1['avg_line_length']:>15.1f} {analysis2['avg_line_length']:>15.1f}")
    print(f"{'Has regional chars':<30} {str(analysis1['has_regional_chars']):>15} {str(analysis2['has_regional_chars']):>15}")
    
    print("\n" + "-"*70)
    print("POTENTIAL ISSUES")
    print("-"*70)
    print(f"{'Issue Type':<30} {'File 1':>15} {'File 2':>15}")
    print("-"*70)
    print(f"{'Excessive spaces':<30} {issues1['excessive_spaces']:>15} {issues2['excessive_spaces']:>15}")
    print(f"{'Potential broken words':<30} {issues1['potential_broken_words']:>15} {issues2['potential_broken_words']:>15}")
    print(f"{'Orphan punctuation':<30} {issues1['orphan_punctuation']:>15} {issues2['orphan_punctuation']:>15}")
    
    # Section numbers
    if analysis1['section_numbers'] or analysis2['section_numbers']:
        print("\n" + "-"*70)
        print("SECTION NUMBERS (first 10)")
        print("-"*70)
        print(f"File 1: {', '.join(str(s) for s in analysis1['section_numbers'][:10])}")
        print(f"File 2: {', '.join(str(s) for s in analysis2['section_numbers'][:10])}")
    
    print("\n" + "="*70)

def analyze_single(filepath):
    """Analyze a single file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            text = f.read()
    except Exception as e:
        print(f"Error reading {filepath}: {e}")
        return
    
    analysis = analyze_text(text)
    issues = count_broken_patterns(text)
    
    print("="*70)
    print("TEXT ANALYSIS")
    print("="*70)
    print(f"\nFile: {filepath}")
    
    print("\n" + "-"*70)
    print("BASIC METRICS")
    print("-"*70)
    print(f"Total characters: {analysis['total_chars']}")
    print(f"Total lines: {analysis['total_lines']}")
    print(f"Blank lines: {analysis['blank_lines']}")
    print(f"Average line length: {analysis['avg_line_length']:.1f}")
    print(f"Has regional characters: {analysis['has_regional_chars']}")
    
    print("\n" + "-"*70)
    print("POTENTIAL ISSUES")
    print("-"*70)
    print(f"Excessive spaces: {issues['excessive_spaces']}")
    print(f"Potential broken words: {issues['potential_broken_words']}")
    print(f"Orphan punctuation: {issues['orphan_punctuation']}")
    
    if analysis['section_numbers']:
        print("\n" + "-"*70)
        print("SECTION NUMBERS (first 10)")
        print("-"*70)
        print(', '.join(str(s) for s in analysis['section_numbers'][:10]))
    
    # Show first 500 characters as sample
    print("\n" + "-"*70)
    print("TEXT SAMPLE (first 500 characters)")
    print("-"*70)
    print(text[:500])
    if len(text) > 500:
        print("\n... (truncated)")
    
    print("\n" + "="*70)

def main():
    """Main function"""
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Compare two files:")
        print("    python compare_text.py file1.txt file2.txt")
        print()
        print("  Analyze single file:")
        print("    python compare_text.py file.txt")
        sys.exit(1)
    
    if len(sys.argv) == 2:
        # Single file analysis
        analyze_single(sys.argv[1])
    elif len(sys.argv) == 3:
        # Compare two files
        compare_files(sys.argv[1], sys.argv[2])
    else:
        print("Error: Too many arguments")
        print("Usage: python compare_text.py file1.txt [file2.txt]")
        sys.exit(1)

if __name__ == "__main__":
    main()
