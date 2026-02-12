#!/usr/bin/env python3
"""
Sarvam Vision OCR Testing Framework
Using official sarvamai SDK for document intelligence
"""

import os
import json
import time
import logging
import zipfile
import shutil
from pathlib import Path
from datetime import datetime
import PyPDF2
import unicodedata
from dotenv import load_dotenv
from sarvamai import SarvamAI

# Load environment variables from .env file
load_dotenv()

# Configuration
TEST_INPUT_DIR = r"D:\AIO\Indian Acts\State_Acts\test"
TEST_OUTPUT_DIR = r"D:\AIO\Indian Acts\State_Acts\test-output"
LOGS_DIR = "logs"
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY", "")
NATIVE_TEXT_THRESHOLD = 1000

# Setup logging
if not os.path.exists(LOGS_DIR):
    os.makedirs(LOGS_DIR)

log_file = os.path.join(LOGS_DIR, f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


# ========== COMPONENT A: File Loader ==========
class FileLoader:
    """Scan and load PDF files from test directory"""
    
    @staticmethod
    def get_pdf_files(directory):
        """Get all PDF files from directory"""
        if not os.path.exists(directory):
            os.makedirs(directory)
        pdf_files = sorted(Path(directory).glob("*.pdf"))
        logger.info(f"Found {len(pdf_files)} PDF files in {directory}")
        return pdf_files


# ========== COMPONENT B: Native Text Probe ==========
class NativeTextProbe:
    """Check if PDF has extractable native text"""
    
    @staticmethod
    def extract_native_text(pdf_path):
        """Attempt native text extraction from PDF"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() or ""
                
                text_length = len(text.strip())
                has_native = text_length > NATIVE_TEXT_THRESHOLD
                
                logger.info(f"Native text extraction: {text_length} characters")
                if has_native:
                    logger.info("[WARN] Native text detected (>1000 chars) - likely not scanned")
                else:
                    logger.info("[OK] Minimal native text - likely scanned document")
                
                return {
                    "has_native_text": has_native,
                    "text_length": text_length,
                    "sample_text": text[:200] if text else ""
                }
        except Exception as e:
            logger.error(f"Native text extraction failed: {e}")
            return {
                "has_native_text": False,
                "text_length": 0,
                "sample_text": "",
                "error": str(e)
            }


# ========== COMPONENT C: Sarvam SDK Client ==========
class SarvamOCRClient:
    """Call Sarvam Document Intelligence via SDK"""
    
    def __init__(self, api_key):
        self.client = SarvamAI(api_subscription_key=api_key)
    
    def call_ocr(self, pdf_path, language="en-IN"):
        """
        Process PDF using Sarvam Document Intelligence SDK
        """
        file_size = os.path.getsize(pdf_path)
        logger.info(f"Processing via Sarvam SDK (File size: {file_size / 1024:.2f} KB)")
        
        try:
            start_time = time.time()
            
            # 1. Create job
            logger.info(f"Creating job for {os.path.basename(pdf_path)}...")
            job = self.client.document_intelligence.create_job(
                language=language,
                output_format="html"  # You can change to 'markdown' if preferred
            )
            job_id = job.job_id
            logger.info(f"Job created: {job_id}")
            
            # 2. Upload file
            logger.info("Uploading file...")
            job.upload_file(str(pdf_path))
            logger.info("File uploaded successfully")
            
            # 3. Start processing
            logger.info("Starting job...")
            job.start()
            
            # 4. Wait for completion
            logger.info("Waiting for job to complete...")
            status = job.wait_until_complete()
            elapsed_time = time.time() - start_time
            
            # The SDK might return "Completed" (uppercase) or "completed" (lowercase)
            if status.job_state.lower() == "completed":
                logger.info(f"[OK] Job completed in {elapsed_time:.2f}s")
                
                # Get metrics
                try:
                    metrics = job.get_page_metrics()
                except:
                    metrics = {}

                return {
                    "success": True,
                    "job_id": job_id,
                    "job": job,
                    "elapsed_time": elapsed_time,
                    "metrics": metrics,
                    "file_size": file_size
                }
            else:
                logger.error(f"Job failed with state: {status.job_state}")
                return {
                    "success": False,
                    "error": f"Job state: {status.job_state}",
                    "job_id": job_id
                }
                
        except Exception as e:
            logger.error(f"SDK Error: {e}")
            return {
                "success": False,
                "error": str(e)
            }


# ========== COMPONENT D: Response Saver ==========
class ResponseSaver:
    """Save SDK outputs and extracted text"""
    
    @staticmethod
    def save_output(filename, job, output_dir):
        """Download and extract output from job"""
        base_name = Path(filename).stem
        file_output_dir = os.path.join(output_dir, base_name)
        if not os.path.exists(file_output_dir):
            os.makedirs(file_output_dir)
            
        zip_path = os.path.join(file_output_dir, "output.zip")
        
        # Download ZIP
        job.download_output(zip_path)
        logger.info(f"Output saved to {zip_path}")
        
        # Extract ZIP to look for text/html
        extracted_path = os.path.join(file_output_dir, "extracted")
        if os.path.exists(extracted_path):
            shutil.rmtree(extracted_path)
        os.makedirs(extracted_path)
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extracted_path)
            
        return file_output_dir, extracted_path


# ========== COMPONENT E: Text Cleaner ==========
class TextCleaner:
    """Minimal text normalization"""
    
    @staticmethod
    def clean(text):
        if not text:
            return ""
        text = unicodedata.normalize('NFC', text)
        lines = text.split('\n')
        cleaned_lines = [line.rstrip() for line in lines if line.strip() or lines.count(line) < 3]
        return '\n'.join(cleaned_lines).strip()


# ========== Main Processing Pipeline ==========
class OCRTester:
    """Main orchestrator for OCR testing"""
    
    def __init__(self):
        if not SARVAM_API_KEY:
            logger.error("[ERROR] SARVAM_API_KEY not set in .env file or environment.")
            self.ocr_client = None
        else:
            self.ocr_client = SarvamOCRClient(SARVAM_API_KEY)
        self.results = []
    
    def process_file(self, pdf_path):
        filename = os.path.basename(pdf_path)
        logger.info("=" * 80)
        logger.info(f"Processing: {filename}")
        logger.info("=" * 80)
        
        result = {
            "filename": filename,
            "timestamp": datetime.now().isoformat(),
            "native_probe": {},
            "ocr_call": {},
            "output_files": {}
        }
        
        # Step 1: Native text probe
        result["native_probe"] = NativeTextProbe.extract_native_text(pdf_path)
        
        # Step 2: Call Sarvam SDK
        if not self.ocr_client:
            result["ocr_call"] = {"success": False, "error": "API Key missing"}
            return result
            
        ocr_result = self.ocr_client.call_ocr(pdf_path)
        result["ocr_call"] = {
            "success": ocr_result["success"],
            "job_id": ocr_result.get("job_id"),
            "elapsed_time": ocr_result.get("elapsed_time"),
            "file_size": ocr_result.get("file_size"),
            "metrics": ocr_result.get("metrics")
        }
        
        if not ocr_result["success"]:
            result["ocr_call"]["error"] = ocr_result.get("error")
            return result
        
        # Step 3: Save output
        file_output_dir, extracted_path = ResponseSaver.save_output(
            filename, 
            ocr_result["job"], 
            TEST_OUTPUT_DIR
        )
        result["output_files"]["output_dir"] = file_output_dir
        
        # Step 4: Extract text (Looking for .html or .txt in extracted folder)
        # Note: Sarvam SDK output structure depends on format. 
        # Here we just log where it is.
        logger.info(f"Extracted files available in: {extracted_path}")
        
        return result
    
    def run(self):
        if not self.ocr_client:
            return
            
        pdf_files = FileLoader.get_pdf_files(TEST_INPUT_DIR)
        if not pdf_files:
            logger.warning("No PDF files found in test_input/")
            return
            
        start_time = time.time()
        for pdf_path in pdf_files:
            try:
                res = self.process_file(pdf_path)
                self.results.append(res)
            except Exception as e:
                logger.error(f"Error processing {pdf_path}: {e}")
                self.results.append({"filename": os.path.basename(pdf_path), "error": str(e)})
        
        total_time = time.time() - start_time
        self.generate_summary(total_time)
    
    def generate_summary(self, total_time):
        summary_path = os.path.join(LOGS_DIR, "test_summary.json")
        summary_data = {
            "test_date": datetime.now().isoformat(),
            "total_files": len(self.results),
            "successful": sum(1 for r in self.results if r.get("ocr_call", {}).get("success")),
            "total_time": total_time,
            "results": self.results
        }
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(summary_data, f, indent=2, ensure_ascii=False)
        logger.info(f"Summary saved: {summary_path}")


if __name__ == "__main__":
    tester = OCRTester()
    tester.run()
