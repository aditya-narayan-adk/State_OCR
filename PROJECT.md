# OCR Testing Framework - Project Overview

## What You Have

A complete, production-ready testing framework for evaluating Sarvam Vision OCR accuracy on regional language PDFs.

## Design Philosophy

**Keep it simple. Test quality first. Scale later.**

- Sequential processing (no parallelism)
- Comprehensive logging
- Easy manual evaluation
- Production-quality code
- Well-documented

## Complete File Structure

```
ocr-testing-framework/
│
├── Core Scripts
│   ├── test_ocr.py              # Main OCR testing pipeline
│   ├── setup_check.py           # Pre-flight verification
│   ├── analyze_results.py       # Results analysis
│   └── compare_text.py          # Text comparison utility
│
├── Configuration
│   ├── requirements.txt         # Python dependencies
│   ├── config.env.example       # Sample configuration
│   └── .gitignore              # Git ignore rules
│
├── Documentation
│   ├── README.md               # Full documentation (comprehensive)
│   ├── QUICKSTART.md           # Quick start guide (5-minute setup)
│   └── evaluation_template.csv # Manual evaluation sheet
│
├── Directories (created automatically)
│   ├── test_input/             # Place your test PDFs here
│   ├── test_output/            # OCR results (txt + json)
│   └── logs/                   # Processing logs and summaries
│
└── Project Overview
    └── PROJECT.md              # This file
```

## System Architecture

### Five Core Components

**A. File Loader**
- Scans test_input/ directory
- Loads PDF files sequentially
- Simple, predictable processing order

**B. Native Text Probe**
- Extracts text from PDFs before OCR
- Identifies scanned vs. native documents
- Threshold: >1000 characters = native text
- Helps understand dataset composition

**C. Sarvam Vision API Caller**
- Clean API encapsulation
- 60-second timeout per request
- Maximum 2 retry attempts
- Exponential backoff (2s, 4s)
- Comprehensive error handling

**D. Raw Response Saver**
- Saves complete API JSON response
- Preserves bounding boxes, metadata
- Essential for debugging
- Enables future enhancements

**E. Text Cleaner**
- Minimal normalization only
- Unicode normalization (NFC)
- Removes excessive blank lines
- Preserves section numbers
- No aggressive formatting

### Execution Flow

```
For each PDF file:
  1. Print filename
  2. Native text probe
  3. Call Sarvam OCR API
  4. Save raw JSON response
  5. Extract and clean text
  6. Save cleaned text
  7. Log metrics (time, length, status)
```

## Scripts Explained

### 1. test_ocr.py (Main Script)

**Purpose**: Core OCR testing pipeline

**What it does**:
- Processes PDFs sequentially
- Calls Sarvam Vision API
- Saves raw responses AND cleaned text
- Logs everything
- Generates summary report

**When to use**: Primary testing script

**Output**:
- `test_output/file.txt` - Clean text
- `test_output/file_raw.json` - Raw API response
- `logs/results_TIMESTAMP.log` - Detailed log
- `logs/test_summary.json` - Aggregated metrics

### 2. setup_check.py (Pre-flight Verification)

**Purpose**: Verify environment before testing

**What it checks**:
- Python version (3.7+)
- Dependencies installed (PyPDF2, requests)
- API key set (SARVAM_API_KEY)
- Required directories exist
- Test files present
- API endpoint configured

**When to use**: Before running test_ocr.py

**Returns**: Success/failure with specific issues

### 3. analyze_results.py (Results Analysis)

**Purpose**: Automated analysis of test results

**What it analyzes**:
- Processing success rate
- API performance metrics
- Native text detection rate
- Text length statistics
- Failure patterns
- File size correlation

**When to use**: After test_ocr.py completes

**Output**: Console report with recommendations

### 4. compare_text.py (Text Comparison)

**Purpose**: Compare text files for manual evaluation

**What it shows**:
- Character and line counts
- Regional character detection
- Section number extraction
- Potential issues (spacing, broken words)
- Side-by-side comparison

**When to use**: During manual evaluation

**Usage**:
```bash
# Analyze single file
python compare_text.py test_output/file1.txt

# Compare two files
python compare_text.py native.txt ocr.txt
```

## Workflow

### Initial Setup (5 minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt --break-system-packages

# 2. Set API key
export SARVAM_API_KEY="your_key_here"

# 3. Add test files (5-10 PDFs)
cp /path/to/test/*.pdf test_input/

# 4. Verify setup
python setup_check.py
```

### Testing Phase (30-60 minutes)

```bash
# Run main test
python test_ocr.py

# Watch console for progress
# Each file takes 30-90 seconds
```

### Analysis Phase (15 minutes)

```bash
# 1. Automated analysis
python analyze_results.py

# 2. Manual comparison
python compare_text.py test_output/file1.txt

# 3. Fill evaluation sheet
# Open evaluation_template.csv
# Rate each file's quality
```

### Decision Point

**If 90%+ files score ≥4:**
→ OCR quality acceptable
→ Ready to scale to full 3,580 files

**If <90% pass:**
→ Investigate failure patterns
→ Adjust configuration
→ Re-test with improvements

## Key Features

### Logging System

**Two-tier logging:**

1. **Detailed Log** (`logs/results_*.log`)
   - Real-time console + file
   - Every API call logged
   - Error messages preserved
   - Performance metrics

2. **JSON Summary** (`logs/test_summary.json`)
   - Structured results
   - Easy to parse
   - Aggregated statistics
   - Machine-readable

### Error Handling

**Robust retry mechanism:**
- Network timeouts: Retry with backoff
- API errors: Log and continue
- File errors: Skip and report
- Never crash silently

**Comprehensive logging:**
- Every error captured
- Stack traces preserved
- Context included
- Easy debugging

### Performance Tracking

**Metrics captured:**
- API response time per file
- Text extraction length
- Number of retry attempts
- File size correlation
- Success/failure rate

### Quality Checks

**Built-in validation:**
- Native text detection
- Character count analysis
- Section number verification
- Output file creation
- API response structure

## Configuration Options

### In test_ocr.py

```python
TIMEOUT = 60                    # API timeout (seconds)
MAX_RETRIES = 2                 # Retry attempts
NATIVE_TEXT_THRESHOLD = 1000    # Native text detection
```

### Via Environment Variables

```bash
export SARVAM_API_KEY="your_key"
```

### API Endpoint

Update in `test_ocr.py`:
```python
SARVAM_API_URL = "https://api.sarvam.ai/vision"
```

## Evaluation Criteria

### Quantitative Metrics

- **Readable Score**: 1-5 scale
- **Text Length**: Characters extracted
- **Processing Time**: Seconds per file
- **Success Rate**: Percentage

### Qualitative Assessment

- **Regional Language Accuracy**: Excellent/Good/Fair/Poor
- **Section Numbering**: Yes/Partial/No
- **Broken Characters**: Count per page
- **Line Continuity**: None/Minor/Moderate/Severe
- **Major Errors**: Free-form description

### Success Threshold

**Must meet ALL criteria:**
1. 90%+ files with Readable Score ≥ 4
2. Regional language accuracy = Good or Excellent
3. Section numbering preserved (Yes or Partial)
4. No major structural issues

## Expected Results

### For Single Column Regional Documents

**Should see:**
- ✓ Strong Hindi recognition
- ✓ Good Marathi, Tamil, Telugu
- ✓ Minor spacing issues
- ✓ Occasional ligature mistakes
- ✓ Section numbers preserved

**May encounter:**
- Minor spacing inconsistencies
- 1-2 broken characters per page
- Rare line merge issues
- Some table formatting loss

**Should NOT see:**
- ✗ Heavy character corruption
- ✗ Missing paragraphs
- ✗ Persistent line merging
- ✗ Unreadable regional text

## What Not to Do

**❌ Don't batch 100 files at once**
- Start small (5-10 files)
- Understand quality before scaling

**❌ Don't add parallelism yet**
- Sequential processing easier to debug
- Focus on quality, not speed

**❌ Don't over-optimize**
- No premature performance tuning
- Test accuracy first

**❌ Don't skip raw JSON**
- Critical for debugging
- Useful for future enhancements

**❌ Don't skip manual evaluation**
- Automated metrics aren't enough
- Need human judgment on quality

## Troubleshooting Guide

### Common Issues

**"No PDF files found"**
```bash
# Add files to test_input
cp /path/to/*.pdf test_input/
```

**"API key not set"**
```bash
export SARVAM_API_KEY="your_key"
# Or add to ~/.bashrc for persistence
```

**"Empty output files"**
```bash
# Check logs for errors
cat logs/results_*.log | grep ERROR

# Verify API endpoint
# Check *_raw.json for response structure
```

**"Text looks corrupted"**
```bash
# Examine raw JSON
cat test_output/*_raw.json

# May need to adjust text extraction logic
# Check unicode encoding
```

### Debug Checklist

1. ✓ API key set correctly?
2. ✓ API endpoint correct?
3. ✓ Network connectivity?
4. ✓ File formats valid (PDF)?
5. ✓ Files not password-protected?
6. ✓ Dependencies installed?
7. ✓ Python version 3.7+?

## Next Steps After Testing

### If Tests Pass

1. **Archive Results**
   ```bash
   mkdir archive/test_$(date +%Y%m%d)
   cp -r test_output logs archive/test_$(date +%Y%m%d)/
   ```

2. **Update Configuration**
   - Adjust for larger batches
   - Add progress tracking
   - Consider parallelism

3. **Scale to Full Dataset**
   - Process 3,580 files
   - Monitor API rate limits
   - Track overall progress

### If Tests Fail

1. **Analyze Failure Patterns**
   - Which languages fail?
   - Scan quality issues?
   - Document structure problems?

2. **Potential Solutions**
   - Preprocessing (deskew, denoise)
   - Different OCR settings
   - Pre-filter problematic files
   - Alternative OCR engine

3. **Re-test**
   - Apply improvements
   - Run new test batch
   - Measure improvement

## Advanced Usage

### Batch Multiple Test Sets

```bash
# Test different document types separately
mkdir test_input/hindi test_input/marathi test_input/tamil

# Process each set
python test_ocr.py  # Processes all PDFs found
```

### Custom Analysis

```python
# Load and analyze summary programmatically
import json
with open('logs/test_summary.json', 'r') as f:
    summary = json.load(f)

# Custom metrics
for result in summary['results']:
    if result['ocr_call']['success']:
        print(f"{result['filename']}: {result['ocr_call']['text_length']} chars")
```

### Compare Native vs OCR

```bash
# Extract native text
python -c "import PyPDF2; ..."

# Compare with OCR output
python compare_text.py native.txt ocr_output.txt
```

## Technical Details

### Dependencies

- **PyPDF2**: PDF text extraction
- **requests**: HTTP client for API calls

### Python Version

- Minimum: Python 3.7
- Recommended: Python 3.8+

### API Requirements

- Valid Sarvam API key
- Network connectivity
- Correct endpoint URL

### File Formats

- Input: PDF files only
- Output: UTF-8 text files, JSON

## Project Goals

**Primary Goal**: Determine if Sarvam Vision OCR meets quality standards for processing 3,580 regional language PDFs.

**Success Criteria**: 90%+ accuracy on test set with preserved structure.

**Timeline**: 
- Setup: 5 minutes
- Testing: 30-60 minutes
- Analysis: 15 minutes
- Total: ~1 hour

## Support Resources

### Documentation
- `README.md` - Comprehensive guide
- `QUICKSTART.md` - Quick setup
- `evaluation_template.csv` - Rating criteria

### Scripts
- `setup_check.py` - Verify configuration
- `analyze_results.py` - Automated analysis
- `compare_text.py` - Manual comparison

### Logs
- `logs/results_*.log` - Detailed processing log
- `logs/test_summary.json` - Metrics summary

## Contributing

This is a testing framework. Improvements welcome:

1. Better text cleaning heuristics
2. Additional language support
3. Enhanced metrics
4. Visualization tools
5. Automated quality scoring

## License

Open source, use freely for OCR testing.

---

**Remember**: This is a testing phase. Keep it controlled. Understand quality before scaling to 3,580 files.
