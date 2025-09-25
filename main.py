from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.responses import JSONResponse, FileResponse, Response
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
import tempfile
import os
import uuid
from typing import List, Dict, Any
import base64
from PIL import Image
import io
import json
from datetime import datetime
import shutil

# Import your YOLO model class and PDF generator
from car_detector import CarDentDetector
from pdf_generator import CarDamageReportGenerator

app = FastAPI(
    title="Car Dent/Scratch Detector API",
    description="AI-powered car damage detection using YOLO model",
    version="1.0.0"
)

# Add CORS middleware to allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize your car detector model and PDF generator
detector = None
pdf_generator = None

# Create directories for saving images
UPLOAD_DIR = "uploaded_images"
RESULTS_DIR = "detection_results"

def ensure_directories():
    """Ensure upload and results directories exist"""
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)

def save_uploaded_image(file: UploadFile) -> str:
    """Save uploaded image to disk and return the file path"""
    ensure_directories()
    
    # Generate unique filename
    file_extension = os.path.splitext(file.filename)[1] if file.filename else '.jpg'
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # Save the file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    return file_path

def process_saved_image(image_path: str, confidence_threshold: float = 0.35, nms_threshold: float = 0.4) -> Dict[str, Any]:
    """Process a saved image file for detection"""
    try:
        # Read the saved image
        cv_image = cv2.imread(image_path)
        if cv_image is None:
            raise ValueError(f"Could not read image from {image_path}")
        
        # Run detection
        detection_result = detector.detect_damage(
            cv_image, 
            confidence_threshold=confidence_threshold,
            nms_threshold=nms_threshold
        )
        
        return {
            "success": True,
            "image_path": image_path,
            "detections": detection_result["detections"],
            "damage_count": len(detection_result["detections"]),
            "has_damage": len(detection_result["detections"]) > 0,
            "processed_image_base64": detection_result["processed_image_base64"]
        }
        
    except Exception as e:
        return {
            "success": False,
            "image_path": image_path,
            "error": str(e),
            "detections": [],
            "damage_count": 0,
            "has_damage": False,
            "processed_image_base64": ""
        }

@app.on_event("startup")
async def startup_event():
    """Initialize the YOLO model and PDF generator on startup"""
    global detector, pdf_generator
    try:
        # Create directories
        ensure_directories()
        
        # Initialize model and PDF generator
        detector = CarDentDetector()
        pdf_generator = CarDamageReportGenerator()
        print("✅ Car Dent Detector model loaded successfully!")
        print("✅ PDF Report Generator initialized successfully!")
        print(f"✅ Created directories: {UPLOAD_DIR}, {RESULTS_DIR}")
    except Exception as e:
        print(f"❌ Error loading model: {str(e)}")
        raise e

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Car Dent/Scratch Detector API",
        "status": "running",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "model_loaded": detector is not None,
        "timestamp": datetime.now().isoformat()
    }

@app.post("/detect")
async def detect_car_damage(
    files: List[UploadFile] = File(...),
    confidence_threshold: float = 0.35,
    nms_threshold: float = 0.4
):
    """
    Detect car dents and scratches in uploaded images
    
    Args:
        files: List of uploaded image files (up to 4 images)
        confidence_threshold: Minimum confidence for detections (default: 0.35)
        nms_threshold: Non-maximum suppression threshold (default: 0.4)
    
    Returns:
        JSON response with detection results and processed images
    """
    if not detector:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    if len(files) > 4:
        raise HTTPException(status_code=400, detail="Maximum 4 images allowed")
    
    if not files:
        raise HTTPException(status_code=400, detail="No images provided")
    
    results = []
    processed_images = []
    
    try:
        for i, file in enumerate(files):
            # Validate file type
            if file.content_type and not file.content_type.startswith('image/'):
                raise HTTPException(
                    status_code=400, 
                    detail=f"File {file.filename} is not an image"
                )
            
            # Save the uploaded image
            saved_image_path = save_uploaded_image(file)
            
            # Process the saved image
            detection_result = process_saved_image(
                saved_image_path,
                confidence_threshold=confidence_threshold,
                nms_threshold=nms_threshold
            )
            
            if not detection_result["success"]:
                print(f"Warning: Failed to process image {file.filename}: {detection_result.get('error', 'Unknown error')}")
            
            # Process results
            result = {
                "image_id": i + 1,
                "filename": file.filename,
                "saved_path": saved_image_path,
                "detections": detection_result["detections"],
                "damage_count": detection_result["damage_count"],
                "has_damage": detection_result["has_damage"],
                "processed_image_base64": detection_result["processed_image_base64"]
            }
            
            results.append(result)
            
            # Store processed image for download
            processed_images.append({
                "filename": f"processed_{file.filename}",
                "image_base64": detection_result["processed_image_base64"]
            })
        
        # Generate summary
        total_damage_count = sum(result["damage_count"] for result in results)
        images_with_damage = sum(1 for result in results if result["has_damage"])
        
        # Generate success message
        success_message = pdf_generator.generate_success_message(results)
        
        response = {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "message": success_message,
            "summary": {
                "total_images_processed": len(results),
                "images_with_damage": images_with_damage,
                "total_damage_detected": total_damage_count,
                "detection_parameters": {
                    "confidence_threshold": confidence_threshold,
                    "nms_threshold": nms_threshold
                }
            },
            "results": results,
            "processed_images": processed_images
        }
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.post("/detect-single")
async def detect_single_image(
    file: UploadFile = File(...),
    confidence_threshold: float = 0.35,
    nms_threshold: float = 0.4
):
    """
    Detect car dents and scratches in a single uploaded image
    
    Args:
        file: Single uploaded image file
        confidence_threshold: Minimum confidence for detections (default: 0.35)
        nms_threshold: Non-maximum suppression threshold
    
    Returns:
        JSON response with detection results
    """
    if not detector:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    try:
        # Validate file type
        if file.content_type and not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File is not an image")
        
        # Save the uploaded image
        saved_image_path = save_uploaded_image(file)
        
        # Process the saved image
        detection_result = process_saved_image(
            saved_image_path,
            confidence_threshold=confidence_threshold,
            nms_threshold=nms_threshold
        )
        
        if not detection_result["success"]:
            raise HTTPException(status_code=500, detail=f"Failed to process image: {detection_result.get('error', 'Unknown error')}")
        
        # Create single result for message generation
        single_result = {
            "filename": file.filename,
            "detections": detection_result["detections"],
            "damage_count": detection_result["damage_count"],
            "has_damage": detection_result["has_damage"],
            "processed_image_base64": detection_result["processed_image_base64"]
        }
        
        # Generate success message
        success_message = pdf_generator.generate_success_message([single_result])
        
        response = {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "message": success_message,
            "filename": file.filename,
            "saved_path": saved_image_path,
            "detections": detection_result["detections"],
            "damage_count": detection_result["damage_count"],
            "has_damage": detection_result["has_damage"],
            "processed_image_base64": detection_result["processed_image_base64"],
            "detection_parameters": {
                "confidence_threshold": confidence_threshold,
                "nms_threshold": nms_threshold
            }
        }
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.post("/generate-pdf-report")
async def generate_pdf_report(
    files: List[UploadFile] = File(...),
    confidence_threshold: float = 0.35,
    nms_threshold: float = 0.4
):
    """
    Generate a professional PDF report with detection results
    
    Args:
        files: List of uploaded image files (up to 4 images)
        confidence_threshold: Minimum confidence for detections (default: 0.35)
        nms_threshold: Non-maximum suppression threshold
    
    Returns:
        PDF file download
    """
    if not detector or not pdf_generator:
        raise HTTPException(status_code=500, detail="Model or PDF generator not loaded")
    
    if len(files) > 4:
        raise HTTPException(status_code=400, detail="Maximum 4 images allowed")
    
    if not files:
        raise HTTPException(status_code=400, detail="No images provided")
    
    results = []
    
    try:
        for i, file in enumerate(files):
            # Validate file type
            if file.content_type and not file.content_type.startswith('image/'):
                raise HTTPException(
                    status_code=400, 
                    detail=f"File {file.filename} is not an image"
                )
            
            # Read image data
            image_data = await file.read()
            image = Image.open(io.BytesIO(image_data))
            
            # Convert PIL to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Run detection
            detection_result = detector.detect_damage(
                cv_image, 
                confidence_threshold=confidence_threshold,
                nms_threshold=nms_threshold
            )
            
            # Process results
            result = {
                "filename": file.filename,
                "detections": detection_result["detections"],
                "damage_count": len(detection_result["detections"]),
                "has_damage": len(detection_result["detections"]) > 0,
                "processed_image_base64": detection_result["processed_image_base64"]
            }
            
            results.append(result)
        
        # Generate PDF report
        pdf_content = pdf_generator.generate_report(results)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"car_damage_report_{timestamp}.pdf"
        
        # Return PDF as downloadable file
        return Response(
            content=pdf_content,
            media_type="application/pdf",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF generation error: {str(e)}")

@app.post("/detect-and-generate-pdf")
async def detect_and_generate_pdf(
    files: List[UploadFile] = File(...),
    confidence_threshold: float = 0.35,
    nms_threshold: float = 0.4
):
    """
    Detect damage and return both JSON results and PDF report
    
    Args:
        files: List of uploaded image files (up to 4 images)
        confidence_threshold: Minimum confidence for detections (default: 0.35)
        nms_threshold: Non-maximum suppression threshold
    
    Returns:
        JSON response with detection results and PDF base64
    """
    if not detector or not pdf_generator:
        raise HTTPException(status_code=500, detail="Model or PDF generator not loaded")
    
    if len(files) > 4:
        raise HTTPException(status_code=400, detail="Maximum 4 images allowed")
    
    if not files:
        raise HTTPException(status_code=400, detail="No images provided")
    
    results = []
    processed_images = []
    
    try:
        for i, file in enumerate(files):
            # Validate file type
            if file.content_type and not file.content_type.startswith('image/'):
                raise HTTPException(
                    status_code=400, 
                    detail=f"File {file.filename} is not an image"
                )
            
            # Read image data
            image_data = await file.read()
            image = Image.open(io.BytesIO(image_data))
            
            # Convert PIL to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            
            # Run detection
            detection_result = detector.detect_damage(
                cv_image, 
                confidence_threshold=confidence_threshold,
                nms_threshold=nms_threshold
            )
            
            # Process results
            result = {
                "image_id": i + 1,
                "filename": file.filename,
                "detections": detection_result["detections"],
                "damage_count": len(detection_result["detections"]),
                "has_damage": len(detection_result["detections"]) > 0,
                "processed_image_base64": detection_result["processed_image_base64"]
            }
            
            results.append(result)
            
            # Store processed image for download
            processed_images.append({
                "filename": f"processed_{file.filename}",
                "image_base64": detection_result["processed_image_base64"]
            })
        
        # Generate summary
        total_damage_count = sum(result["damage_count"] for result in results)
        images_with_damage = sum(1 for result in results if result["has_damage"])
        
        # Generate success message
        success_message = pdf_generator.generate_success_message(results)
        
        # Generate PDF report
        pdf_content = pdf_generator.generate_report(results)
        pdf_base64 = base64.b64encode(pdf_content).decode('utf-8')
        
        response = {
            "success": True,
            "timestamp": datetime.now().isoformat(),
            "message": success_message,
            "summary": {
                "total_images_processed": len(results),
                "images_with_damage": images_with_damage,
                "total_damage_detected": total_damage_count,
                "detection_parameters": {
                    "confidence_threshold": confidence_threshold,
                    "nms_threshold": nms_threshold
                }
            },
            "results": results,
            "processed_images": processed_images,
            "pdf_report_base64": pdf_base64,
            "pdf_filename": f"car_damage_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        }
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.get("/saved-images")
async def get_saved_images():
    """Get list of saved images"""
    try:
        ensure_directories()
        if not os.path.exists(UPLOAD_DIR):
            return {"saved_images": [], "count": 0}
        
        saved_files = []
        for filename in os.listdir(UPLOAD_DIR):
            file_path = os.path.join(UPLOAD_DIR, filename)
            if os.path.isfile(file_path):
                file_size = os.path.getsize(file_path)
                saved_files.append({
                    "filename": filename,
                    "size_bytes": file_size,
                    "path": file_path
                })
        
        return {
            "saved_images": saved_files,
            "count": len(saved_files),
            "upload_directory": UPLOAD_DIR
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing saved images: {str(e)}")

@app.delete("/cleanup-images")
async def cleanup_saved_images():
    """Clean up all saved images"""
    try:
        if os.path.exists(UPLOAD_DIR):
            for filename in os.listdir(UPLOAD_DIR):
                file_path = os.path.join(UPLOAD_DIR, filename)
                if os.path.isfile(file_path):
                    os.remove(file_path)
        
        if os.path.exists(RESULTS_DIR):
            for filename in os.listdir(RESULTS_DIR):
                file_path = os.path.join(RESULTS_DIR, filename)
                if os.path.isfile(file_path):
                    os.remove(file_path)
        
        return {
            "message": "All saved images and results cleaned up successfully",
            "upload_directory": UPLOAD_DIR,
            "results_directory": RESULTS_DIR
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error cleaning up images: {str(e)}")

@app.get("/model-info")
async def get_model_info():
    """Get information about the loaded model"""
    if not detector:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    return {
        "model_name": "Car Dent/Scratch Detector",
        "model_type": "YOLO",
        "model_loaded": True,
        "input_size": detector.input_size if hasattr(detector, 'input_size') else "Unknown",
        "classes": detector.classes if hasattr(detector, 'classes') else ["Bonnet", "Bumper", "Dickey", "Door", "Fender", "Light", "Windsheild"],
        "directories": {
            "upload_dir": UPLOAD_DIR,
            "results_dir": RESULTS_DIR
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
