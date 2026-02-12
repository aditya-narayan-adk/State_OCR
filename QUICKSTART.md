# Quick Start Guide - OCR Testing

## 5-Minute Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt --break-system-packages
```

### 2. Set API Key
```bash
export SARVAM_API_KEY="your_key_here"
```

### 3. Add Test Files
```bash
cp /path/to/your/*.pdf test_input/
```

Recommended: Start with 5-10 files representing your dataset.

### 4. Verify Setup
```bash
python setup_check.py
```

Should show all ✓ checks passed.

### 5. Run Tests
```bash
python test_ocr.py
```

Watch the console for progress. Processing takes ~1 minute per file.

### 6. Analyze Results
```bash
python analyze_results.py
```

### 7. Manual Evaluation

Open files side-by-side:
- Original PDF
- `test_output/filename.txt`

Rate in `evaluation_template.csv`:
- Readable Score: 1-5
- Regional Language Accuracy
- Section Numbering
- Broken Characters Count
- Major Errors

## Success = 90%+ files score ≥4

If successful → Scale to full dataset
If not → Investigate patterns, adjust, retest

---

## Troubleshooting

**"No PDF files found"**
→ Add PDFs to test_input/

**"API key not set"**
→ `export SARVAM_API_KEY="your_key"`

**"Empty output files"**
→ Check logs/results*.log for errors
→ Verify API endpoint in test_ocr.py

**"Text looks garbled"**
→ Check *_raw.json for actual API response
→ May need to adjust text extraction logic

---

## File Output

Each PDF produces:
- `filename.txt` - Clean extracted text
- `filename_raw.json` - Full API response with metadata

Plus logs:
- `logs/results_TIMESTAMP.log` - Detailed processing log
- `logs/test_summary.json` - Aggregated metrics

---

## What to Check

✓ Regional characters display correctly
✓ Section numbers (1.1, 1.2, etc.) preserved
✓ Lines don't merge inappropriately
✓ Paragraphs aren't missing
✓ Page breaks are marked

✗ Heavy character corruption
✗ Unreadable regional text
✗ Missing large sections
✗ Persistent line merging

---

## Next Steps

**After testing completes:**

1. Run `analyze_results.py` for metrics
2. Fill `evaluation_template.csv` manually
3. Calculate: How many files scored ≥4?

**If ≥90% pass:**
- Archive test results
- Update config for full 3,580 files
- Add batch processing
- Consider parallelism (with rate limits)

**If <90% pass:**
- Identify failure patterns
- Check specific language issues
- Review scan quality problems
- May need preprocessing or different OCR

---

## Key Files

- `test_ocr.py` - Main testing script
- `setup_check.py` - Pre-flight verification
- `analyze_results.py` - Results analysis
- `evaluation_template.csv` - Manual rating sheet
- `README.md` - Full documentation

---

**Keep it simple. Test quality first. Scale later.**
