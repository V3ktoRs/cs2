# -*- coding: utf-8 -*-
\"\"\"
Модуль управления отдачей и компенсации
\"\"\"

import json
import os
import time
from typing import Tuple

class RecoilControl:
    def __init__(self, profile_path: str, weapon: str = \"ak47\", 
                 horizontal_factor: float = 1.0, vertical_factor: float = 1.0):
        self.profile_path = profile_path
        self.weapon = weapon.lower()
        self.horizontal_factor = horizontal_factor
        self.vertical_factor = vertical_factor
        self.profiles = self._load_profiles()
        self.shot_start_time = 0
        self.is_firing = False
        
    def _load_profiles(self):
        \"\"\"Загружает профили отдачи из файла\"\"\"
        if os.path.exists(self.profile_path):
            try:
                with open(self.profile_path, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def get_recoil_offset(self, time_since_shot: float) -> Tuple[float, float]:
        \"\"\"Возвращает смещение отдачи для текущего времени\"\"\"
        if self.weapon not in self.profiles or not self.is_firing:
            return 0, 0
        
        profile = self.profiles[self.weapon]
        
        # Находим ближайшую точку во времени
        closest_point = None
        for point in profile:
            if time_since_shot >= point[\"time\"]:
                closest_point = point
            else:
                break
        
        if not closest_point:
            return 0, 0
        
        # Применяем коэффициенты
        dx = closest_point[\"dx\"] * self.horizontal_factor
        dy = closest_point[\"dy\"] * self.vertical_factor
        
        return dx, dy
    
    def start_firing(self):
        \"\"\"Начинает отсчет времени для отдачи\"\"\"
        self.shot_start_time = time.time()
        self.is_firing = True
    
    def stop_firing(self):
        \"\"\"Останавливает отсчет времени для отдачи\"\"\"
        self.is_firing = False
    
    def update_weapon(self, new_weapon: str):
        \"\"\"Обновляет текущее оружие\"\"\"
        self.weapon = new_weapon.lower()
