# -*- coding: utf-8 -*-
\"\"\"
Модуль детекции объектов с использованием YOLOv12
\"\"\"

import numpy as np
from ultralytics import YOLO
from typing import List, Dict, Optional

class Detector:
    def __init__(self, weights_path: str, device: str = \"cuda\", imgsz: int = 640, 
                 conf: float = 0.3, half: bool = False):
        self.device = device
        self.half = half
        self.imgsz = imgsz
        self.conf = conf
        
        # Загрузка модели
        self.model = YOLO(weights_path)
        self.names = self.model.names
        
    def detect(self, frame: np.ndarray) -> List[Dict]:
        \"\"\"Выполняет детекцию объектов на кадре\"\"\"
        if frame is None or frame.size == 0:
            return []
        
        # Выполнение предсказания
        results = self.model.predict(
            frame, 
            device=self.device,
            imgsz=self.imgsz,
            conf=self.conf,
            verbose=False,
            half=self.half
        )
        
        # Обработка результатов
        detections = []
        if results and results[0].boxes is not None:
            boxes = results[0].boxes
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                conf = box.conf[0].cpu().numpy()
                cls = int(box.cls[0].cpu().numpy())
                
                detections.append({
                    \"class\": cls,
                    \"confidence\": float(conf),
                    \"bbox\": [int(x1), int(y1), int(x2), int(y2)],
                    \"center\": [int((x1 + x2) / 2), int((y1 + y2) / 2)],
                    \"width\": int(x2 - x1),
                    \"height\": int(y2 - y1)
                })
        
        return detections
