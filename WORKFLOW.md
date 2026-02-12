# OCR Testing Framework - Visual Workflow

## Complete Testing Process Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         SETUP PHASE                              │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ Install Dependencies  │
                    │ pip install -r        │
                    │ requirements.txt      │
                    └───────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ Set API Key           │
                    │ export SARVAM_API_KEY │
                    └───────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ Add Test PDFs         │
                    │ test_input/*.pdf      │
                    └───────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ Run setup_check.py    │
                    │ Verify configuration  │
                    └───────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                        TESTING PHASE                             │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
                    ┌───────────────────────┐
                    │ Run test_ocr.py       │
                    └───────────────────────┘
                                │
                ┌───────────────┴───────────────┐
                │                               │
                ▼                               ▼
    ┌───────────────────┐           ┌───────────────────┐
    │ For Each PDF File │           │  Create Folders   │
    │   Sequential      │           │  - test_output/   │
    └───────────────────┘           │  - logs/          │
                │                   └───────────────────┘
                │
                ▼
┌───────────────────────────────────────────────────────────────┐
│                     PER-FILE PROCESSING                        │
└───────────────────────────────────────────────────────────────┘
                │
        ┌───────┴───────┐
        │               │
        ▼               │
┌───────────────┐       │
│ Step 1:       │       │
│ Native Text   │       │
│ Probe         │       │
└───────────────┘       │
        │               │
        │  Extract      │
        │  native text  │
        │               │
        ▼               │
┌───────────────┐       │
│ Check length  │       │
│ >1000 chars?  │       │
└───────────────┘       │
        │               │
        ▼               │
   Log result           │
        │               │
        │               │
        ▼               │
┌───────────────┐       │
│ Step 2:       │       │
│ Call Sarvam   │       │
│ Vision API    │       │
└───────────────┘       │
        │               │
        │  POST request │
        │  Timeout: 60s │
        │               │
        ▼               │
┌───────────────┐       │
│ API Success?  │───No──┤
└───────────────┘       │
        │               │
       Yes              │
        │               │
        ▼               │
┌───────────────┐       │
│ Retry needed? │───Yes─┤
└───────────────┘   (Max 2)
        │
       No
        │
        ▼
┌───────────────┐
│ Step 3:       │
│ Save Raw      │
│ Response      │
└───────────────┘
        │
        │  JSON format
        │  Includes:
        │  - Text
        │  - Metadata
        │  - Bboxes
        │
        ▼
┌───────────────┐
│ Step 4:       │
│ Extract Text  │
└───────────────┘
        │
        │  Get "text" key
        │  from response
        │
        ▼
┌───────────────┐
│ Step 5:       │
│ Clean Text    │
└───────────────┘
        │
        │  - Unicode NFC
        │  - Remove blanks
        │  - Keep sections
        │
        ▼
┌───────────────┐
│ Save Text     │
│ file.txt      │
└───────────────┘
        │
        │
        ▼
┌───────────────┐
│ Log Metrics:  │
│ - Time        │
│ - Text length │
│ - Success     │
└───────────────┘
        │
        │
    Next file
        │
        ▼
┌───────────────────────────────────────────────────────────────┐
│                    POST-PROCESSING                             │
└───────────────────────────────────────────────────────────────┘
                │
                ▼
    ┌───────────────────────┐
    │ Generate Summary      │
    │ - Success rate        │
    │ - Performance metrics │
    │ - Native text stats   │
    └───────────────────────┘
                │
                ▼
    ┌───────────────────────┐
    │ Save Summary JSON     │
    │ logs/test_summary.json│
    └───────────────────────┘
                │
                ▼
┌─────────────────────────────────────────────────────────────────┐
│                        ANALYSIS PHASE                            │
└─────────────────────────────────────────────────────────────────┘
                │
        ┌───────┴────────┐
        │                │
        ▼                ▼
┌────────────────┐  ┌────────────────┐
│ Automated      │  │ Manual         │
│ Analysis       │  │ Evaluation     │
└────────────────┘  └────────────────┘
        │                │
        ▼                ▼
┌────────────────┐  ┌────────────────┐
│ Run            │  │ Open original  │
│ analyze_       │  │ PDF vs output  │
│ results.py     │  │ text file      │
└────────────────┘  └────────────────┘
        │                │
        ▼                ▼
┌────────────────┐  ┌────────────────┐
│ View:          │  │ Use compare_   │
│ - Success rate │  │ text.py        │
│ - API metrics  │  │ for side-by-   │
│ - Failures     │  │ side           │
│ - Recommend    │  └────────────────┘
└────────────────┘         │
                           ▼
                   ┌────────────────┐
                   │ Fill           │
                   │ evaluation_    │
                   │ template.csv   │
                   └────────────────┘
                           │
                           ▼
                   ┌────────────────┐
                   │ Rate each file:│
                   │ - Readable 1-5 │
                   │ - Language acc │
                   │ - Section nums │
                   │ - Errors       │
                   └────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                       DECISION POINT                             │
└─────────────────────────────────────────────────────────────────┘
                           │
                   ┌───────┴───────┐
                   │               │
                   ▼               ▼
            ┌──────────┐     ┌──────────┐
            │ 90%+ pass│     │ <90% pass│
            │ Score ≥4 │     │          │
            └──────────┘     └──────────┘
                   │               │
                   ▼               ▼
         ┌──────────────┐   ┌──────────────┐
         │ SUCCESS      │   │ INVESTIGATE  │
         │              │   │              │
         │ Ready to     │   │ - Patterns   │
         │ scale to     │   │ - Languages  │
         │ full 3,580   │   │ - Scan qual  │
         │ files        │   │              │
         └──────────────┘   │ Adjust &     │
                            │ Re-test      │
                            └──────────────┘
```

## Output Structure

```
project/
│
├── test_input/
│   ├── doc1.pdf
│   ├── doc2.pdf
│   └── doc3.pdf
│
├── test_output/
│   ├── doc1.txt          ← Clean text
│   ├── doc1_raw.json     ← Raw API response
│   ├── doc2.txt
│   ├── doc2_raw.json
│   ├── doc3.txt
│   └── doc3_raw.json
│
└── logs/
    ├── results_20240212_143022.log  ← Detailed log
    └── test_summary.json             ← Metrics summary
```

## Component Interaction Diagram

```
┌─────────────────────────────────────────────────────────┐
│                     test_ocr.py                          │
│                                                          │
│  ┌────────────────┐  ┌────────────────┐                │
│  │  FileLoader    │  │  NativeProbe   │                │
│  │  - Scan dir    │  │  - Extract txt │                │
│  │  - Get PDFs    │  │  - Check length│                │
│  └────────────────┘  └────────────────┘                │
│           │                   │                          │
│           └─────────┬─────────┘                          │
│                     │                                    │
│                     ▼                                    │
│          ┌────────────────────┐                         │
│          │  SarvamOCRClient   │                         │
│          │  - API call        │                         │
│          │  - Retry logic     │                         │
│          │  - Error handling  │                         │
│          └────────────────────┘                         │
│                     │                                    │
│         ┌───────────┴───────────┐                       │
│         │                       │                       │
│         ▼                       ▼                       │
│  ┌────────────────┐    ┌────────────────┐             │
│  │ ResponseSaver  │    │  TextCleaner   │             │
│  │ - Save JSON    │    │  - Normalize   │             │
│  │ - Save text    │    │  - Clean       │             │
│  └────────────────┘    └────────────────┘             │
│                                                          │
└─────────────────────────────────────────────────────────┘
                        │
                        ▼
            ┌────────────────────┐
            │   Output Files     │
            │   - *.txt          │
            │   - *_raw.json     │
            └────────────────────┘
                        │
                        ▼
            ┌────────────────────┐
            │   Logging          │
            │   - Console        │
            │   - File log       │
            │   - Summary JSON   │
            └────────────────────┘
```

## Timeline Visualization

```
┌─────────────────────────────────────────────────────────┐
│                   PROJECT TIMELINE                       │
└─────────────────────────────────────────────────────────┘

Setup Phase              5 min  ▓▓░░░░░░░░░░░░░░░░░░░░░░░░
├─ Install deps          1 min
├─ Set API key           1 min
├─ Add test files        2 min
└─ Run setup_check       1 min

Testing Phase           45 min  ░░░░▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░
├─ Process 5-10 files   30 min
└─ Generate summary     15 min

Analysis Phase          15 min  ░░░░░░░░░░░░░░░░░░▓▓░░░░░░
├─ Automated analysis    5 min
└─ Manual evaluation    10 min

Decision                 5 min  ░░░░░░░░░░░░░░░░░░░░▓░░░░░
└─ Review & decide       5 min

Total                   70 min  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░

Per file: ~6 min average (30-90s API + processing overhead)
```

## Data Flow

```
Input PDF
    │
    ├─→ Native Text Probe
    │       │
    │       ├─→ Extract native text
    │       ├─→ Count characters
    │       └─→ Log: "native_detected" or "scanned"
    │
    ├─→ Sarvam Vision API
    │       │
    │       ├─→ HTTP POST with PDF
    │       ├─→ Wait for response (max 60s)
    │       ├─→ Retry on failure (max 2x)
    │       └─→ Return JSON response
    │
    ├─→ Raw Response Saver
    │       │
    │       └─→ Save complete JSON
    │           - Text content
    │           - Bounding boxes
    │           - Metadata
    │           - Confidence scores
    │
    └─→ Text Cleaner
            │
            ├─→ Extract text field
            ├─→ Normalize unicode (NFC)
            ├─→ Remove excessive blanks
            ├─→ Preserve structure
            └─→ Save cleaned text
                    │
                    └─→ Output TXT file

All stages → Logging System
                │
                ├─→ Console output
                ├─→ Detailed log file
                └─→ Summary JSON
```

## Error Handling Flow

```
API Call Attempt
    │
    ├─ Success?
    │   └─→ Yes → Continue to save
    │
    └─ No → Check error
            │
            ├─ Timeout?
            │   ├─ Retry < 2?
            │   │   └─→ Yes → Wait (2^attempt)s → Retry
            │   └─ No → Log failure → Continue
            │
            ├─ HTTP Error?
            │   ├─ Retry < 2?
            │   │   └─→ Yes → Wait (2^attempt)s → Retry
            │   └─ No → Log failure → Continue
            │
            └─ Other Error?
                ├─ Log error details
                └─ Continue to next file

Never crash entire process
Log everything
Continue processing other files
```

## Quality Assessment Flow

```
For Each Output File:

    Open Original PDF
         │
         ▼
    Open Output TXT
         │
         ▼
    Compare Side-by-Side
         │
         ├─→ Check Readability
         │       └─→ Rate 1-5
         │
         ├─→ Check Regional Chars
         │       └─→ Excellent/Good/Fair/Poor
         │
         ├─→ Check Section Numbers
         │       └─→ Yes/Partial/No
         │
         ├─→ Count Broken Chars
         │       └─→ Number per page
         │
         ├─→ Check Line Continuity
         │       └─→ None/Minor/Moderate/Severe
         │
         └─→ Document Errors
                 └─→ Free text description

    Record in evaluation_template.csv
         │
         ▼
    Calculate: % files with score ≥4
         │
         ▼
    Decision: ≥90% pass? → Scale or Re-test
```

---

## Legend

```
▓ - Active processing
░ - Inactive/waiting
│ - Sequential flow
├ - Branch/fork
└ - End of branch
→ - Direction of flow
```
