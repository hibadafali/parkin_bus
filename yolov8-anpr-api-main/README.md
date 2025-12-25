# 🚗 YOLOv8-ANPR-API

**Automatic Number Plate Recognition (ANPR) System** - A Flask-based REST API for real-time license plate detection and OCR using YOLOv8.

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0%2B-green)](https://flask.palletsprojects.com/)
[![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-orange)](https://github.com/ultralytics/ultralytics)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🎯 Features

- **Real-time License Plate Detection** using YOLOv8
- **OCR Text Extraction** from detected plates
- **RESTful API** for easy integration
- **Image Upload & Processing** with unique file handling
- **Annotated Results** with bounding boxes
- **JSON Output** for detected text
- **Fast Processing** with optimized YOLO inference

## 📋 Table of Contents

- [Requirements](#requirements)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [API Endpoints](#api-endpoints)
- [Usage Examples](#usage-examples)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## 🔧 Requirements

- Python 3.8+
- Flask
- YOLOv8 (Ultralytics)
- OpenCV
- Tesseract OCR
- Other dependencies (see `requirements.txt`)

## 📦 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/pishapis/yolov8-anpr-api.git
cd yolov8-anpr-api
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Tesseract OCR

**Ubuntu/Debian:**
```bash
sudo apt-get install tesseract-ocr
```

**macOS:**
```bash
brew install tesseract
```

**Windows:**
Download and install from [Tesseract GitHub](https://github.com/UB-Mannheim/tesseract/wiki)

### 5. Download or Train YOLOv8 Model

Place your trained model `best.pt` in the project root directory.

```bash
# Or train your own model
# python train.py --data license_plate.yaml --epochs 100
```

## 🚀 Quick Start

### Start the API Server

```bash
python app.py
```

The server will start on `http://0.0.0.0:5000`

### Test the API

```bash
curl http://localhost:5000/
```

Expected response:
```json
{
  "status": "SUCCESS",
  "message": "Service is up"
}
```

## 📡 API Endpoints

### 1. Health Check

```http
GET /
```

**Response:**
```json
{
  "status": "SUCCESS",
  "message": "Service is up"
}
```

### 2. Detect License Plate

```http
POST /detect
Content-Type: multipart/form-data
```

**Parameters:**
- `file`: Image file (JPEG, PNG)

**Response:**
```json
{
  "ocr_results": ["ABC1234", "XYZ5678"],
  "image_files": [
    "runs/detect/exp/image1.jpg",
    "runs/detect/exp/image2.jpg"
  ]
}
```

### 3. Get Detected Image

```http
GET /runs/detect/<path:filename>
```

**Example:**
```
GET /runs/detect/exp/result.jpg
```

**Response:** Image file with bounding boxes

## 💡 Usage Examples

### Python Example

```python
import requests

# Upload image for detection
url = "http://localhost:5000/detect"
files = {'file': open('car_image.jpg', 'rb')}

response = requests.post(url, files=files)
result = response.json()

print("Detected Plates:", result['ocr_results'])
print("Result Images:", result['image_files'])

# Download annotated image
image_url = f"http://localhost:5000/{result['image_files'][0]}"
img_response = requests.get(image_url)

with open('result.jpg', 'wb') as f:
    f.write(img_response.content)
```

### cURL Example

```bash
# Detect license plate
curl -X POST -F "file=@car_image.jpg" http://localhost:5000/detect

# Download result image
curl http://localhost:5000/runs/detect/exp/result.jpg -o result.jpg
```

### JavaScript/Fetch Example

```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:5000/detect', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => {
  console.log('OCR Results:', data.ocr_results);
  console.log('Images:', data.image_files);
});
```

## 📁 Project Structure

```
YOLOv8-ANPR-API/
├── .env                    # Your configuration (git ignored)
├── .env.example           # Template for others
├── .gitignore             # Git ignore rules
├── app.py
├── predict_modified.py
├── best.pt
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── nginx.conf
├── README.md
├── uploads/               # Git ignored
│   └── .gitkeep          # Keep folder in git
├── runs/                  # Git ignored
│   └── detect/
├── logs/                  # Git ignored
│   └── anpr.log
└── docs/
    └── images/ 
```

## ⚙️ Configuration

### Model Configuration

Edit `predict_modified.py` to adjust:

```python
# Detection confidence threshold
conf = 0.5

# IoU threshold for NMS
iou = 0.45

# Image size
imgsz = 640
```

### Flask Configuration

Edit `app.py`:

```python
# Upload folder
UPLOAD_FOLDER = 'uploads'

# Allowed extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

# Maximum file size (16MB)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
```

### OCR Configuration

Improve OCR accuracy by configuring Tesseract:

```python
# In predict_modified.py
custom_config = r'--oem 3 --psm 7'  # PSM 7 for single line text
text = pytesseract.image_to_string(plate_img, config=custom_config)
```

## 🐛 Troubleshooting

### Issue: "No file part" error

**Solution:** Ensure the file is sent with key `file` in the form data.

### Issue: Model not found

**Solution:** Verify `best.pt` exists in the project root:
```bash
ls -la best.pt
```

### Issue: Tesseract not found

**Solution:** Install Tesseract and set the path:
```python
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'  # Windows
```

### Issue: Poor OCR accuracy

**Solutions:**
- Improve image quality (higher resolution)
- Train YOLOv8 model with more data
- Preprocess images (contrast, brightness)
- Fine-tune OCR configuration
- Use specialized OCR for license plates

### Issue: Memory errors with large images

**Solution:** Resize images before processing:
```python
# In predict_modified.py
max_dimension = 1280
```

## 🔒 Security Considerations

- **Input Validation:** Validate file types and sizes
- **Rate Limiting:** Implement to prevent abuse
- **Authentication:** Add API key authentication for production
- **HTTPS:** Use SSL/TLS in production
- **File Cleanup:** Regularly clean old uploaded files

## 🚀 Production Deployment

### Using Docker

See [Docker Setup](#docker-setup) section below.

### Using Gunicorn

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Using Nginx as Reverse Proxy

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 🎯 Performance Optimization

- Use **GPU** for faster inference
- Implement **caching** for repeated images
- Use **async processing** for multiple requests
- Optimize **model size** (export to ONNX/TensorRT)
- Add **request queuing** for high traffic

## 📊 Model Training

To train your own YOLOv8 model:

```bash
# Prepare dataset in YOLO format
# dataset/
#   ├── images/
#   │   ├── train/
#   │   └── val/
#   └── labels/
#       ├── train/
#       └── val/

# Train model
python train.py \
  --data license_plate.yaml \
  --epochs 100 \
  --imgsz 640 \
  --batch 16 \
  --weights yolov8n.pt
```

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics)
- [Flask](https://flask.palletsprojects.com/)
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)

## 📧 Contact

For questions or support, please open an issue or contact:
- **Email:** hapisadi12@gmail.com
- **GitHub:** [@pishapis](https://github.com/pishapis)

## 🌟 Star History

If this project helped you, please consider giving it a ⭐!

---

**Built with ❤️ for the Computer Vision Community**