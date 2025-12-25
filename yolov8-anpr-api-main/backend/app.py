from flask import Flask, request, jsonify
import os
from werkzeug.utils import secure_filename
import subprocess
import uuid
import glob
import json
from flask import send_file
import logging
from flask_cors import CORS

# Setup logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Store the latest detection folder path and OCR results
latest_detect_folder = None
detected_image_files = []

@app.route('/')
def index():
    return {"status": "SUCCESS", "message": "Service is up"}, 200

@app.route('/detect', methods=['POST'])
def detect():
    global latest_detect_folder, detected_image_files

    if 'file' not in request.files:
        app.logger.error('No file part in the request')
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        app.logger.error('No selected file')
        return jsonify({'error': 'No selected file'}), 400
    if file:
        filename = secure_filename(file.filename)
        file_ext = os.path.splitext(filename)[1]
        unique_filename = str(uuid.uuid4()) + file_ext
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        
        command = f'python predict_modified.py model="best.pt" source="{file_path}"'
        app.logger.debug(f'Running command: {command}')
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        app.logger.debug(f'Command output: {result.stdout}')
        if result.stderr:
            app.logger.error(f'Command error: {result.stderr}')
        
        latest_detect_folder = max(glob.glob('runs/detect/*'), key=os.path.getmtime)
        app.logger.debug(f'Latest detect folder: {latest_detect_folder}')

        # Clear the previous detection results
        detected_image_files = []

        # Find all image files in the detect_folder
        for image_file in glob.glob(os.path.join(latest_detect_folder, '*.jpg')) + glob.glob(os.path.join(latest_detect_folder, '*.png')):
            detected_image_files.append(image_file.replace('\\', '/'))
        
        ocr_results_path = os.path.join(latest_detect_folder, 'ocr_results.json')
        if os.path.exists(ocr_results_path):
            with open(ocr_results_path, 'r') as f:
                ocr_results = json.load(f)
        else:
            ocr_results = ["No text detected"]
        
        return jsonify({
            'ocr_results': ocr_results,
            'image_files': detected_image_files
        })

    return jsonify({'error': 'Failed to process file'}), 500

@app.route('/runs/detect/<path:filename>', methods=['GET'])
def get_image(filename):
    image_path = os.path.join('runs/detect', filename)
    if not os.path.exists(image_path):
        app.logger.error(f'Image not found: {image_path}')
        return jsonify({'error': 'Image not found'}), 404

    return send_file(image_path, mimetype='image/jpeg')

