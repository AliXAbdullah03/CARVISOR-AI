# Car Dent/Scratch Detector API

A FastAPI-based backend service for detecting car dents and scratches using a trained YOLO model. This API can process up to 4 car images simultaneously and returns detection results with annotated images.

## Features

- **Multi-image Processing**: Handle up to 4 car images in a single request
- **Real-time Detection**: Fast inference using YOLO model
- **Visual Results**: Returns annotated images with bounding boxes
- **Configurable Thresholds**: Adjustable confidence and NMS thresholds
- **RESTful API**: Clean and documented endpoints
- **CORS Support**: Ready for frontend integration
- **Error Handling**: Comprehensive error handling and validation

## Installation

### Prerequisites

- Python 3.8 or higher
- Your trained YOLO model file (`.pt` format)
- CUDA support (optional, for GPU acceleration)

### Setup

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Place your model file**:
   - Put your trained YOLO model file in the project directory
   - Default expected filename: `best.pt`
   - Update the `model_path` in `car_detector.py` if your model has a different name

4. **Run the server**:
   ```bash
   python main.py
   ```
   
   Or using uvicorn directly:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

## API Endpoints

### Health Check
- **GET** `/` - Basic health check
- **GET** `/health` - Detailed health status
- **GET** `/model-info` - Model information

### Detection Endpoints

#### 1. Multi-Image Detection
- **POST** `/detect`
- **Parameters**:
  - `files`: List of image files (up to 4)
  - `confidence_threshold`: Minimum confidence (default: 0.5)
  - `nms_threshold`: NMS threshold (default: 0.4)

#### 2. Single Image Detection
- **POST** `/detect-single`
- **Parameters**:
  - `file`: Single image file
  - `confidence_threshold`: Minimum confidence (default: 0.5)
  - `nms_threshold`: NMS threshold (default: 0.4)

## Usage Examples

### Python Client Example

```python
import requests
import base64

# Single image detection
def detect_single_image(image_path):
    url = "http://localhost:8000/detect-single"
    
    with open(image_path, 'rb') as f:
        files = {'file': f}
        response = requests.post(url, files=files)
    
    return response.json()

# Multiple images detection
def detect_multiple_images(image_paths):
    url = "http://localhost:8000/detect"
    
    files = []
    for path in image_paths:
        files.append(('files', open(path, 'rb')))
    
    response = requests.post(url, files=files)
    
    # Close files
    for _, file in files:
        file.close()
    
    return response.json()

# Example usage
result = detect_single_image("car_image.jpg")
print(f"Detected {result['damage_count']} damages")
```

### JavaScript/Frontend Example

```javascript
// Single image detection
async function detectSingleImage(imageFile) {
    const formData = new FormData();
    formData.append('file', imageFile);
    
    const response = await fetch('http://localhost:8000/detect-single', {
        method: 'POST',
        body: formData
    });
    
    return await response.json();
}

// Multiple images detection
async function detectMultipleImages(imageFiles) {
    const formData = new FormData();
    imageFiles.forEach(file => {
        formData.append('files', file);
    });
    
    const response = await fetch('http://localhost:8000/detect', {
        method: 'POST',
        body: formData
    });
    
    return await response.json();
}

// Example usage
const fileInput = document.getElementById('imageInput');
const file = fileInput.files[0];

detectSingleImage(file).then(result => {
    console.log('Detection result:', result);
    
    // Display the processed image
    const processedImage = document.getElementById('processedImage');
    processedImage.src = `data:image/jpeg;base64,${result.processed_image_base64}`;
});
```

### cURL Examples

```bash
# Single image detection
curl -X POST "http://localhost:8000/detect-single" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@car_image.jpg" \
     -F "confidence_threshold=0.5"

# Multiple images detection
curl -X POST "http://localhost:8000/detect" \
     -H "accept: application/json" \
     -H "Content-Type: multipart/form-data" \
     -F "files=@car1.jpg" \
     -F "files=@car2.jpg" \
     -F "files=@car3.jpg" \
     -F "confidence_threshold=0.6"
```

## Response Format

### Single Image Response
```json
{
    "success": true,
    "timestamp": "2024-01-15T10:30:00.000Z",
    "filename": "car_image.jpg",
    "detections": [
        {
            "class_id": 0,
            "class_name": "dent",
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
    "processed_image_base64": "base64_encoded_image_string...",
    "detection_parameters": {
        "confidence_threshold": 0.5,
        "nms_threshold": 0.4
    }
}
```

### Multiple Images Response
```json
{
    "success": true,
    "timestamp": "2024-01-15T10:30:00.000Z",
    "summary": {
        "total_images_processed": 3,
        "images_with_damage": 2,
        "total_damage_detected": 4,
        "detection_parameters": {
            "confidence_threshold": 0.5,
            "nms_threshold": 0.4
        }
    },
    "results": [
        {
            "image_id": 1,
            "filename": "car1.jpg",
            "detections": [...],
            "damage_count": 2,
            "has_damage": true,
            "processed_image_base64": "..."
        },
        ...
    ],
    "processed_images": [
        {
            "filename": "processed_car1.jpg",
            "image_base64": "..."
        },
        ...
    ]
}
```

## Configuration

### Model Configuration

Update the `CarDentDetector` class in `car_detector.py`:

```python
# Update class names to match your model
self.classes = ["dent", "scratch", "crack"]  # Your actual classes

# Update input size if different
self.input_size = (640, 640)  # or (416, 416), (512, 512), etc.

# Update model path
model_path = "path/to/your/model.pt"
```

### API Configuration

Update CORS settings in `main.py` for production:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Replace with your domain
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

## Troubleshooting

### Common Issues

1. **Model not loading**:
   - Ensure your model file exists and is accessible
   - Check the file path in `car_detector.py`
   - Verify the model format is supported (.pt for PyTorch)

2. **CUDA/GPU issues**:
   - Install PyTorch with CUDA support if using GPU
   - Check CUDA compatibility with your PyTorch version

3. **Memory issues**:
   - Reduce batch size or image resolution
   - Process images one at a time for large images

4. **Import errors**:
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check Python version compatibility

### Performance Optimization

1. **GPU Acceleration**:
   ```bash
   # Install PyTorch with CUDA support
   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
   ```

2. **Model Optimization**:
   - Convert to ONNX format for faster inference
   - Use TensorRT for NVIDIA GPUs
   - Quantize the model for smaller size

3. **Image Preprocessing**:
   - Resize images to model input size before sending
   - Use appropriate image formats (JPEG for photos, PNG for screenshots)

## Development

### Running in Development Mode

```bash
# Install development dependencies
pip install pytest pytest-asyncio

# Run with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Run tests
pytest
```

### API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Production Deployment

### Using Docker (Optional)

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Environment Variables

```bash
# Set environment variables
export MODEL_PATH="/path/to/your/model.pt"
export API_HOST="0.0.0.0"
export API_PORT="8000"
```

## License

This project is provided as-is for educational and development purposes. Please ensure you have the appropriate licenses for any models or datasets used.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Verify your model compatibility
3. Test with the provided examples
4. Check the API documentation at `/docs`
