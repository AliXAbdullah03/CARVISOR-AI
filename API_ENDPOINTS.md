# Car Damage Detection API Endpoints

## 🚀 **Available Endpoints**

### **1. Health Check Endpoints**

#### **GET `/`**
- **Purpose**: Basic health check
- **Response**: Simple status message
- **Example**: `GET http://localhost:8000/`

```json
{
    "message": "Car Dent/Scratch Detector API",
    "status": "running",
    "timestamp": "2024-01-15T10:30:00.000Z"
}
```

#### **GET `/health`**
- **Purpose**: Detailed health status
- **Response**: Model loading status and system info
- **Example**: `GET http://localhost:8000/health`

```json
{
    "status": "healthy",
    "model_loaded": true,
    "timestamp": "2024-01-15T10:30:00.000Z"
}
```

#### **GET `/model-info`**
- **Purpose**: Get model information
- **Response**: Model details and supported classes
- **Example**: `GET http://localhost:8000/model-info`

```json
{
    "model_name": "Car Dent/Scratch Detector",
    "model_type": "YOLO",
    "model_loaded": true,
    "input_size": "(640, 640)",
    "classes": ["Bonnet", "Bumper", "Dickey", "Door", "Fender", "Light", "Windsheild"]
}
```

---

### **2. Detection Endpoints**

#### **POST `/detect`**
- **Purpose**: Detect damage in multiple images (up to 4)
- **Method**: POST
- **Content-Type**: multipart/form-data
- **Parameters**:
  - `files`: List of image files (required)
  - `confidence_threshold`: Float (optional, default: 0.35)
  - `nms_threshold`: Float (optional, default: 0.4)

**Example Request:**
```bash
curl -X POST "http://localhost:8000/detect" \
     -H "Content-Type: multipart/form-data" \
     -F "files=@car1.jpg" \
     -F "files=@car2.jpg" \
     -F "confidence_threshold=0.6"
```

**Example Response:**
```json
{
    "success": true,
    "timestamp": "2024-01-15T10:30:00.000Z",
    "message": "✅ Detection completed successfully!\n🔍 Damage detected:\n   • Bumper\n   • Fender\n📊 Results saved to: car_damage_report_20241215_143022.pdf",
    "summary": {
        "total_images_processed": 2,
        "images_with_damage": 2,
        "total_damage_detected": 3,
        "detection_parameters": {
            "confidence_threshold": 0.6,
            "nms_threshold": 0.4
        }
    },
    "results": [...],
    "processed_images": [...]
}
```

#### **POST `/detect-single`**
- **Purpose**: Detect damage in a single image
- **Method**: POST
- **Content-Type**: multipart/form-data
- **Parameters**:
  - `file`: Single image file (required)
  - `confidence_threshold`: Float (optional, default: 0.35)
  - `nms_threshold`: Float (optional, default: 0.4)

**Example Request:**
```bash
curl -X POST "http://localhost:8000/detect-single" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@car.jpg" \
     -F "confidence_threshold=0.7"
```

**Example Response:**
```json
{
    "success": true,
    "timestamp": "2024-01-15T10:30:00.000Z",
    "message": "✅ Detection completed successfully!\n🔍 Damage detected:\n   • Bumper\n📊 Results saved to: car_damage_report_20241215_143022.pdf",
    "filename": "car.jpg",
    "detections": [
        {
            "class_id": 1,
            "class_name": "Bumper",
            "confidence": 0.85,
            "bbox": {
                "x1": 100.0,
                "y1": 150.0,
                "x2": 200.0,
                "y2": 250.0
            },
            "center": {
                "x": 150.0,
                "y": 200.0
            }
        }
    ],
    "damage_count": 1,
    "has_damage": true,
    "processed_image_base64": "base64_encoded_image...",
    "detection_parameters": {
        "confidence_threshold": 0.7,
        "nms_threshold": 0.4
    }
}
```

---

### **3. PDF Generation Endpoints**

#### **POST `/generate-pdf-report`**
- **Purpose**: Generate and download professional PDF report
- **Method**: POST
- **Content-Type**: multipart/form-data
- **Parameters**:
  - `files`: List of image files (required, up to 4)
  - `confidence_threshold`: Float (optional, default: 0.35)
  - `nms_threshold`: Float (optional, default: 0.4)
- **Response**: PDF file download

**Example Request:**
```bash
curl -X POST "http://localhost:8000/generate-pdf-report" \
     -H "Content-Type: multipart/form-data" \
     -F "files=@car1.jpg" \
     -F "files=@car2.jpg" \
     --output damage_report.pdf
```

**Response**: Direct PDF file download with filename like `car_damage_report_20241215_143022.pdf`

#### **POST `/detect-and-generate-pdf`**
- **Purpose**: Detect damage AND return both JSON results and PDF
- **Method**: POST
- **Content-Type**: multipart/form-data
- **Parameters**:
  - `files`: List of image files (required, up to 4)
  - `confidence_threshold`: Float (optional, default: 0.35)
  - `nms_threshold`: Float (optional, default: 0.4)
- **Response**: JSON with detection results + PDF as base64

**Example Request:**
```bash
curl -X POST "http://localhost:8000/detect-and-generate-pdf" \
     -H "Content-Type: multipart/form-data" \
     -F "files=@car1.jpg" \
     -F "files=@car2.jpg"
```

**Example Response:**
```json
{
    "success": true,
    "timestamp": "2024-01-15T10:30:00.000Z",
    "message": "✅ Detection completed successfully!\n🔍 Damage detected:\n   • Bumper\n   • Fender\n📊 Results saved to: car_damage_report_20241215_143022.pdf",
    "summary": {
        "total_images_processed": 2,
        "images_with_damage": 2,
        "total_damage_detected": 3
    },
    "results": [...],
    "processed_images": [...],
    "pdf_report_base64": "JVBERi0xLjQKJeLjz9MKMSAwIG9iago8PAovVHlwZSAvQ2F0YWxvZwo...",
    "pdf_filename": "car_damage_report_20241215_143022.pdf"
}
```

---

## 📋 **Endpoint Summary**

| Method | Endpoint | Purpose | Max Images | Response Type |
|--------|----------|---------|------------|---------------|
| GET | `/` | Health check | - | JSON |
| GET | `/health` | Detailed health | - | JSON |
| GET | `/model-info` | Model information | - | JSON |
| POST | `/detect` | Multi-image detection | 4 | JSON |
| POST | `/detect-single` | Single image detection | 1 | JSON |
| POST | `/generate-pdf-report` | PDF report download | 4 | PDF File |
| POST | `/detect-and-generate-pdf` | Detection + PDF | 4 | JSON + PDF |

---

## 🔧 **Common Parameters**

### **confidence_threshold**
- **Type**: Float
- **Range**: 0.0 - 1.0
- **Default**: 0.35
- **Description**: Minimum confidence score for detections

### **nms_threshold**
- **Type**: Float
- **Range**: 0.0 - 1.0
- **Default**: 0.4
- **Description**: Non-maximum suppression threshold

---

## 🎯 **Supported Image Formats**
- JPEG (.jpg, .jpeg)
- PNG (.png)
- BMP (.bmp)
- TIFF (.tiff)

---

## 📚 **API Documentation**
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

---

## 🚀 **Quick Start Examples**

### **Python Client**
```python
import requests

# Single image detection
files = {'file': open('car.jpg', 'rb')}
response = requests.post('http://localhost:8000/detect-single', files=files)
print(response.json()['message'])

# Multiple images with PDF
files = [
    ('files', open('car1.jpg', 'rb')),
    ('files', open('car2.jpg', 'rb'))
]
response = requests.post('http://localhost:8000/detect-and-generate-pdf', files=files)
data = response.json()
print(data['message'])

# Save PDF
import base64
pdf_content = base64.b64decode(data['pdf_report_base64'])
with open(data['pdf_filename'], 'wb') as f:
    f.write(pdf_content)
```

### **JavaScript Client**
```javascript
// Single image detection
const formData = new FormData();
formData.append('file', imageFile);

fetch('http://localhost:8000/detect-single', {
    method: 'POST',
    body: formData
})
.then(response => response.json())
.then(data => {
    console.log(data.message);
    // Display processed image
    document.getElementById('result').src = `data:image/jpeg;base64,${data.processed_image_base64}`;
});

// Generate PDF report
const files = [file1, file2, file3];
const formData = new FormData();
files.forEach(file => formData.append('files', file));

fetch('http://localhost:8000/generate-pdf-report', {
    method: 'POST',
    body: formData
})
.then(response => response.blob())
.then(blob => {
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'damage_report.pdf';
    a.click();
});
```

---

## ⚠️ **Error Handling**

All endpoints return appropriate HTTP status codes:
- **200**: Success
- **400**: Bad Request (invalid parameters, wrong file types)
- **500**: Internal Server Error (model not loaded, processing errors)

Error responses include detailed messages:
```json
{
    "detail": "Maximum 4 images allowed"
}
```
