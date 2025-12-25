import cv2
import numpy as np
import easyocr
from ultralytics import YOLO
from flask import current_app
import os
import uuid

class ALPRService:
    _instance = None
    _model = None
    _reader = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ALPRService, cls).__new__(cls)
            # Initialize model and reader only once
            cls._instance._initialize()
        return cls._instance

    def _initialize(self):
        """Load YOLO model and EasyOCR reader."""
        try:
            model_path = current_app.config.get('YOLO_MODEL_PATH', 'best.pt')
            print(f"Loading YOLO model from: {model_path}")
            
            if not os.path.exists(model_path):
                # Fallback to yolov8n.pt which Ultralytics can auto-download
                print(f"Warning: {model_path} not found. Trying to download/load default yolov8n.pt...")
                model_path = 'yolov8n.pt'
            
            self._model = YOLO(model_path)
            
            print("Loading EasyOCR reader...")
            self._reader = easyocr.Reader(['en'], gpu=False, verbose=False) 
        except Exception as e:
            print(f"Error initializing ALPR Service: {e}")
            # Don't raise if it's just the model, allow system to run without ALPR if needed
            # but for this app it's critical.
            self._model = None
            self._reader = None

    def process_image(self, file_storage):
        """
        Process an uploaded image file: save it, detect plate, read text.
        Returns: (ocr_text, processed_image_path)
        """
        # Save temp file
        filename = f"{uuid.uuid4().hex}.jpg"
        save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file_storage.save(save_path)

        # 1. Detection (YOLO)
        results = self._model(save_path)
        
        detected_text = "No Plate Detected"
        
        # 2. OCR Processing
        # We iterate through detections
        for result in results:
            boxes = result.boxes.data.tolist()
            for box in boxes:
                x1, y1, x2, y2, conf, cls = box
                # Crop the plate
                img = cv2.imread(save_path)
                plate_img = img[int(y1):int(y2), int(x1):int(x2)]
                
                # Enhance plate image for OCR (Grayscale, Threshold, etc if needed)
                gray_plate = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
                
                # Perform OCR (EasyOCR for now as it was in original, but we can swap to Tesseract)
                ocr_result = self._reader.readtext(gray_plate)
                
                # Extract text
                for (bbox, text, prob) in ocr_result:
                    if prob > 0.2: # Confidence threshold
                        detected_text = text
                        # Draw/Annotate original image
                        cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
                        cv2.putText(img, text, (int(x1), int(y1)-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

                # Overwrite/Save annotated image
                cv2.imwrite(save_path, img)

        # Return relative path for frontend access
        return {
            "text": detected_text,
            "image_url": f"/uploads/{filename}"
        }
