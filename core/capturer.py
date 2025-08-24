# -*- coding: utf-8 -*-
\"\"\"
Модуль захвата изображения с экрана или камеры
\"\"\"

import cv2
import mss
import numpy as np
from typing import Optional, Tuple

class FrameCapturer:
    def __init__(self, source: str = \"screen\", region: Tuple[int, int, int, int] = None, 
                 camera_id: int = 0, resolution: Tuple[int, int] = (1920, 1080)):
        self.source = source
        self.region = region
        self.camera_id = camera_id
        self.resolution = resolution
        
        if source == \"screen\":
            self.sct = mss.mss()
            if region is None:
                # Полный экран по умолчанию
                monitor = self.sct.monitors[1]
                self.region = (monitor[\"left\"], monitor[\"top\"], 
                              monitor[\"width\"], monitor[\"height\"])
        else:
            self.cap = cv2.VideoCapture(camera_id)
            if resolution:
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, resolution[0])
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, resolution[1])
    
    def get_frame(self) -> Optional[np.ndarray]:
        \"\"\"Получает кадр из выбранного источника\"\"\"
        if self.source == \"screen\":
            # Захват с экрана
            screenshot = self.sct.grab({
                \"left\": self.region[0],
                \"top\": self.region[1],
                \"width\": self.region[2],
                \"height\": self.region[3]
            })
            frame = np.array(screenshot)
            return frame[:,:,:3]  # BGRA->BGR
        else:
            # Захват с камеры
            ret, frame = self.cap.read()
            return frame if ret else None
    
    def roi_size(self) -> Tuple[int, int]:
        \"\"\"Возвращает размер области захвата\"\"\"
        if self.source == \"screen\": 
            return self.region[2], self.region[3]
        w = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)) if hasattr(self, 'cap') else 0
        h = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)) if hasattr(self, 'cap') else 0
        return (w, h)
    
    def close(self):
        \"\"\"Освобождает ресурсы\"\"\"
        if hasattr(self, 'cap') and self.cap is not None:
            self.cap.release()
        if hasattr(self, 'sct') and self.sct is not None:
            self.sct.close()
