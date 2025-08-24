# -*- coding: utf-8 -*-
\"\"\"
Модуль оценки качества изображения и фильтрации
\"\"\"

import cv2
import numpy as np

class QualityMetrics:
    @staticmethod
    def calculate_sharpness(image):
        \"\"\"Вычисляет резкость изображения с помощью дисперсии лапласиана\"\"\"
        if image is None or image.size == 0:
            return 0
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return cv2.Laplacian(gray, cv2.CV_64F).var()
    
    @staticmethod
    def calculate_brightness(image):
        \"\"\"Вычисляет среднюю яркость изображения\"\"\"
        if image is None or image.size == 0:
            return 0
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return np.mean(gray)
    
    @staticmethod
    def calculate_dhash(image, hash_size=8):
        \"\"\"Вычисляет perceptual hash изображения\"\"\"
        if image is None or image.size == 0:
            return 0
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        resized = cv2.resize(gray, (hash_size + 1, hash_size))
        diff = resized[:, 1:] > resized[:, :-1]
        return sum([2 ** i for (i, v) in enumerate(diff.flatten()) if v])
    
    @staticmethod
    def hamming_distance(hash1, hash2):
        \"\"\"Вычисляет расстояние Хэмминга между двумя хэшами\"\"\"
        return bin(hash1 ^ hash2).count(\"1\")
