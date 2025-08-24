# -*- coding: utf-8 -*-
"""
Модуль управления конфигурацией
"""

import yaml
import os
from typing import Dict, Any


class ConfigManager:
    def __init__(self, config_path: str = "configs/default.yaml"):
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Загружает конфигурацию из YAML файла"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except Exception as e:
            return self._get_default_config()

    def _get_default_config(self) -> Dict[str, Any]:
        """Возвращает конфигурацию по умолчанию"""
        return {
            "aimbot": {"enabled": True, "fov_radius": 200, "smooth_factor": 1.5, "head_bias": 0.2},
            "triggerbot": {"enabled": False, "fire_mode": "auto", "shoot_threshold": 20},
            "recoil": {"enabled": True, "profile_path": "data/profiles/recoil_profiles.json"},
            "capture": {"source": "screen", "region": [0, 0, 1920, 1080]},
            "detector": {"model_path": "data/models/best.pt", "confidence": 0.3, "device": "cuda"}
        }

    def get(self, key: str, default: Any = None) -> Any:
        """Получает значение конфигурации по ключу"""
        keys = key.split('.')
        value = self.config
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        return value

    def set(self, key: str, value: Any):
        """Устанавливает значение конфигурации"""
        keys = key.split('.')
        config = self.config
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        config[keys[-1]] = value

    def save(self):
        """Сохраняет конфигурацию в файл"""
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.config, f, allow_unicode=True, default_flow_style=False)