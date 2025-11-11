from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
import os
import uuid
import datetime
import pandas as pd

app = FastAPI()

# Enable CORS so frontend can fetch
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for demo, allows all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Folder for uploaded images
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# CSV file to store plant health history
HISTORY_FILE = "history.csv"
if not os.path.exists(HISTORY_FILE):
    pd.DataFrame(columns=["timestamp","plant_id","status","score"]).to_csv(HISTORY_FILE, index=False)

# Simple plant health analyzer
def analyze_plant_health(image_path):
    img = cv2.imread(image_path)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    avg_hue = np.mean(hsv[:,:,0])
    
    if avg_hue < 30:
        return "red", 0.3
    elif avg_hue < 60:
        return "yellow", 0.6
    else:
        return "green", 1.0

# Upload endpoint
@app.post("/upload")
async def upload_image(plant_id: str = Form(...), image: UploadFile = File(...)):
    filename = f"{uuid.uuid4()}.jpg"
    file_path = os.path.join(UPLOAD_DIR, filename)
    
    with open(file_path, "wb") as f:
        f.write(await image.read())

    status, score = analyze_plant_health(file_path)

    df = pd.read_csv(HISTORY_FILE)
    df = df.append({"timestamp": datetime.datetime.now(),
                    "plant_id": plant_id,
                    "status": status,
                    "score": score}, ignore_index=True)
    df.to_csv(HISTORY_FILE, index=False)
    
    if status == "red":
        print(f"ALERT: Plant {plant_id} is stressed!")

    return JSONResponse({"plant_id": plant_id, "status": status, "score": score})

# Get history
@app.get("/history")
def get_history():
    df = pd.read_csv(HISTORY_FILE)
    return df.to_dict(orient="records")
