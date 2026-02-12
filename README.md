# Sarvam Vision OCR Testing Framework

Simple, controlled testing framework for evaluating OCR accuracy on hard PDFs with regional languages.

## Purpose

Test Sarvam Vision OCR on:
- Hard PDFs (likely scanned)
- Mixed regional languages (Hindi, Marathi, Tamil, Telugu)
- Single column documents
- Before scaling to full 3580-file dataset

## Folder Structure

```
.
├── test_input/          # Place test PDFs here
├── test_output/         # OCR results go here
│   ├── file1.txt        # Extracted text
│   ├── file1_raw.json   # Raw API response
│   ├── file2.txt
│   └── file2_raw.json
├── logs/                # Processing logs
│   ├── results_YYYYMMDD_HHMMSS.log
│   └── test_summary.json
├── test_ocr.py          # Main test script
├── evaluation_template.csv  # Manual evaluation sheet
└── README.md            # This file
```

## Setup

### 1. Install Dependencies

```bash
pip install PyPDF2 requests --break-system-packages
```

### 2. Set API Key

```bash
export SARVAM_API_KEY="your_api_key_here"
```

Or set it in your shell profile:

```bash
echo 'export SARVAM_API_KEY="your_key"' >> ~/.bashrc
source ~/.bashrc
```

### 3. Update API Endpoint

Edit `test_ocr.py` and set the correct Sarvam Vision API endpoint:

```python
SARVAM_API_URL = "https://api.sarvam.ai/vision"  # Update this
```

### 4. Add Test Files

Place 5-10 representative PDF files in `test_input/`:

```bash
cp /path/to/sample1.pdf test_input/
cp /path/to/sample2.pdf test_input/
cp /path/to/sample3.pdf test_input/
```

**Selection criteria for test files:**
- Mix of languages (Hindi, Marathi, Tamil, Telugu)
- Different scan qualities
- Varying document lengths
- At least one with native text (for comparison)

## Running Tests

### Basic Run

```bash
python test_ocr.py
```

### What Happens

For each PDF file:

1. **Native Text Probe** - Checks if PDF has extractable text
   - If >1000 characters: Logs "native_detected"
   - Still processes through OCR for comparison

2. **Sarvam OCR Call**
   - Sends file to API
   - Timeout: 60 seconds
   - Retries: Max 2 times
   - Logs processing time

3. **Save Raw Response**
   - Full JSON response → `file_raw.json`
   - Preserves bounding boxes, structure

4. **Extract & Clean Text**
   - Minimal normalization
   - Preserves line breaks
   - Removes excessive blank lines
   - Keeps section numbers intact

5. **Save Text**
   - Final text → `file.txt`

## System Components

### A. File Loader
- Scans `test_input/` directory
- Picks only `.pdf` files
- Processes sequentially (no parallelism)

### B. Native Text Probe
- Attempts PDF text extraction before OCR
- Identifies scanned vs. native PDFs
- Helps understand document types

### C. Sarvam Vision API Caller
- Clean API encapsulation
- 60-second timeout
- 2 retry attempts
- Exponential backoff

### D. Raw Response Saver
- Saves complete API JSON
- Enables inspection of:
  - Bounding boxes
  - Confidence scores
  - Structural elements

### E. Text Cleaner
- Unicode normalization (NFC)
- Preserves line breaks
- Removes excessive blank lines (max 2 consecutive)
- **Does not alter section numbers**

## Performance Metrics

The script logs:
- API response time per file
- Text length extracted
- Number of retries needed
- File size
- Success/failure status

Check `logs/test_summary.json` for aggregated metrics.

## Manual Evaluation

### Step 1: Compare Output with Original

For each test file:
1. Open original PDF
2. Open extracted `.txt` file
3. Compare side-by-side

### Step 2: Fill Evaluation Sheet

Copy `evaluation_template.csv` to `evaluation_results.csv`:

```bash
cp evaluation_template.csv evaluation_results.csv
```

For each file, rate:

| Metric | Scale |
|--------|-------|
| **Readable Score** | 1-5 (5=perfect, 1=unusable) |
| **Regional Language Accuracy** | Excellent/Good/Fair/Poor |
| **Section Numbering** | Yes/Partial/No |
| **Broken Characters** | Count per page |
| **Line Continuity** | None/Minor/Moderate/Severe |
| **Page Breaks** | Yes/Partial/No |
| **Major Errors** | Describe specific issues |

### Step 3: Check for Red Flags

**Warning signs:**
- Heavy character corruption
- Repeated line merging
- Missing paragraphs
- Tables completely mangled
- Ligature mistakes throughout

**If you see these issues in >10% of files:**
→ OCR quality insufficient for full dataset

## Expected Results

### For Single Column Regional Documents

**Should expect:**
- ✓ Strong Hindi recognition
- ✓ Good Marathi, Tamil, Telugu (depending on scan quality)
- ✓ Minor spacing issues
- ✓ Occasional ligature mistakes

**May encounter:**
- Minor spacing inconsistencies
- 1-2 broken characters per page
- Rare line merge issues
- Some table formatting loss

**Should NOT see:**
- ✗ Heavy character corruption
- ✗ Entire paragraphs missing
- ✗ Persistent line merging
- ✗ Unreadable regional text

## Success Criteria

Testing is successful if:

- **90%** of test files have Readable Score ≥ 4
- **Regional text** is readable and accurate
- **Section numbers** are preserved
- **No major structural issues**

If criteria met → Safe to scale to full 3,580 files.

## What NOT to Do During Testing

❌ **Don't batch 100 files at once**
- Keep it small (5-10 files)
- Understand quality first

❌ **Don't add concurrency**
- Sequential processing only
- Easier to debug issues

❌ **Don't over-optimize**
- No premature performance tuning
- Focus on accuracy, not speed

❌ **Don't skip raw JSON saving**
- You may need bounding boxes later
- Helpful for debugging

## Troubleshooting

### API Connection Issues

```
Error: API returned status 401
```
→ Check SARVAM_API_KEY is set correctly

```
Error: Timeout on attempt 1
```
→ File may be too large or API slow
→ Check file size in logs
→ Script will retry automatically

### No Native Text Detected

This is expected for scanned documents. The probe helps you understand your dataset composition.

### Empty Output Files

Check logs for:
- API response structure (may need to adjust text extraction key)
- Error messages from API
- Network issues

## Next Steps After Testing

### If Tests Pass (90%+ quality)

1. Archive test results
2. Update configuration for full dataset
3. Scale to batch processing
4. Add progress tracking
5. Consider parallelism (with rate limits)

### If Tests Fail (<90% quality)

1. Identify failure patterns:
   - Specific languages?
   - Scan quality issues?
   - Document structure problems?

2. Options:
   - Adjust preprocessing (deskew, denoise)
   - Try different OCR settings
   - Pre-filter problematic files
   - Consider alternative OCR engine

3. Re-test with adjustments

## File Naming Convention

Output files use this pattern:
```
original_name.pdf → original_name.txt
                  → original_name_raw.json
```

No prefixes or suffixes added.

## Logging

Two log types:

1. **Console + File Log** (`logs/results_*.log`)
   - Real-time processing updates
   - Errors and warnings
   - Performance metrics

2. **JSON Summary** (`logs/test_summary.json`)
   - Structured results
   - Aggregated metrics
   - Easy to parse programmatically

## API Response Structure

Adjust text extraction in `test_ocr.py` if API structure differs:

```python
# Current implementation tries multiple keys:
raw_text = ocr_result["response"].get("text", "")
raw_text = raw_text or ocr_result["response"].get("extracted_text", "")
raw_text = raw_text or ocr_result["response"].get("content", "")
```

Check `*_raw.json` files to see actual API response structure.

## Configuration Variables

Edit these in `test_ocr.py` if needed:

```python
TIMEOUT = 60                      # API timeout in seconds
MAX_RETRIES = 2                   # Number of retry attempts
NATIVE_TEXT_THRESHOLD = 1000      # Characters to flag native text
```

## Performance Expectations

For testing (5-10 files):
- **Total time**: 5-15 minutes
- **Per file**: 30-90 seconds (depending on size)
- **API calls**: 1 per file + retries

## Support

For issues with:
- **Sarvam API**: Contact Sarvam support
- **Script bugs**: Check logs first, then debug
- **Evaluation criteria**: Refer to template comments

---

**Remember**: This is a testing phase. Keep it simple, controlled, and focused on understanding OCR quality before scaling to 3,580 files.
