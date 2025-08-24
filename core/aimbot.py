# -*- coding: utf-8 -*-
\"\"\"
Модуль логики наведения и управления прицелом
\"\"\"

import math
from typing import List, Dict, Tuple, Optional

class Aimbot:
    def __init__(self, fov_radius: int = 200, smooth_factor: float = 1.5, 
                 head_bias: float = 0.2):
        self.fov_radius = fov_radius
        self.smooth_factor = smooth_factor
        self.head_bias = head_bias
        self.enabled = True
        
    def select_target(self, detections: List[Dict], team_filter: str = \"ALL\") -> Optional[Dict]:
        \"\"\"Выбирает наиболее подходящую цель для наведения\"\"\"
        if not detections:
            return None
        
        # Фильтрация по команде
        filtered_detections = self._filter_by_team(detections, team_filter)
        if not filtered_detections:
            return None
        
        # Выбор цели по близости к центру и уверенности
        center_x, center_y = 960, 540  # Предполагаемый центр экрана
        best_score = float('-inf')
        best_target = None
        
        for detection in filtered_detections:
            cx, cy = detection[\"center\"]
            distance = math.sqrt((cx - center_x)**2 + (cy - center_y)**2)
            
            if distance > self.fov_radius:
                continue  # Вне зоны наведения
            
            # Балльная система: выше уверенность и ближе к центру = выше балл
            confidence = detection[\"confidence\"]
            score = confidence * (1 - distance / self.fov_radius)
            
            if score > best_score:
                best_score = score
                best_target = detection
        
        return best_target
    
    def _filter_by_team(self, detections: List[Dict], team_filter: str) -> List[Dict]:
        \"\"\"Фильтрует detection по команде\"\"\"
        if team_filter == \"ALL\":
            return detections
        
        team_map = {
            \"CT\": [0, 1],  # CT body and head
            \"T\": [2, 3]    # T body and head
        }
        
        allowed_classes = team_map.get(team_filter, [])
        return [d for d in detections if d[\"class\"] in allowed_classes]
    
    def calculate_aim_offset(self, target: Dict, screen_center: Tuple[int, int]) -> Tuple[int, int]:
        \"\"\"Вычисляет смещение для наведения на цель\"\"\"
        if not target:
            return 0, 0
        
        target_x, target_y = target[\"center\"]
        center_x, center_y = screen_center
        
        # Смещение к голове (если это тело)
        if target[\"class\"] in [0, 2]:  # CT body or T body
            target_y -= int(target[\"height\"] * self.head_bias)
        
        # Вычисление разницы
        dx = target_x - center_x
        dy = target_y - center_y
        
        # Сглаживание перемещения
        dx = int(dx / self.smooth_factor)
        dy = int(dy / self.smooth_factor)
        
        return dx, dy
    
    def toggle(self):
        \"\"\"Переключает состояние aimbot'а\"\"\"
        self.enabled = not self.enabled
        return self.enabled
