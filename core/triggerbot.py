# -*- coding: utf-8 -*-
\"\"\"
Модуль логики стрельбы и управления огнем
\"\"\"

import time
from enum import Enum
from typing import Tuple

class FireMode(Enum):
    AUTO = \"auto\"
    BURST = \"burst\"
    SEMI = \"semi\"

class Triggerbot:
    def __init__(self, fire_mode: FireMode = FireMode.AUTO, 
                 shoot_threshold: int = 20, burst_shots: int = 3,
                 shot_delay: float = 0.1, enabled: bool = False):
        self.fire_mode = fire_mode
        self.shoot_threshold = shoot_threshold
        self.burst_shots = burst_shots
        self.shot_delay = shot_delay
        self.enabled = enabled
        self.last_shot_time = 0
        
    def should_shoot(self, aim_offset: Tuple[int, int]) -> bool:
        \"\"\"Определяет, нужно ли стрелять в данный момент\"\"\"
        if not self.enabled:
            return False
        
        dx, dy = aim_offset
        distance = (dx**2 + dy**2)**0.5
        
        # Проверка, находится ли цель достаточно близко к центру
        if distance > self.shoot_threshold:
            return False
        
        # Проверка задержки между выстрелами
        current_time = time.time()
        if current_time - self.last_shot_time < self.shot_delay:
            return False
        
        self.last_shot_time = current_time
        return True
    
    def toggle(self):
        \"\"\"Переключает состояние triggerbot'а\"\"\"
        self.enabled = not self.enabled
        return self.enabled
    
    def set_fire_mode(self, mode: FireMode):
        \"\"\"Устанавливает режим стрельбы\"\"\"
        self.fire_mode = mode
