# -*- coding: utf-8 -*-
\"\"\"
Вспомогательные функции и утилиты
\"\"\"

import os
import json
import yaml
import cv2
import numpy as np
from typing import Dict, Any, List, Tuple

def ensure_dir(path: str) -> None:
    \"\"\"Создает директорию, если она не существует\"\"\"
    os.makedirs(path, exist_ok=True)

def load_config(config_path: str) -> Dict[str, Any]:
    \"\"\"Загружает конфигурацию из YAML файла\"\"\"
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    except Exception as e:
        raise Exception(f\"Ошибка загрузки конфигурации: {e}\")

def save_config(config: Dict[str, Any], config_path: str) -> None:
    \"\"\"Сохраняет конфигурацию в YAML файл\"\"\"
    try:
        ensure_dir(os.path.dirname(config_path))
        with open(config_path, 'w', encoding='utf-8') as f:
            yaml.dump(config, f, allow_unicode=True)
    except Exception as e:
        raise Exception(f\"Ошибка сохранения конфигурации: {e}\")

def load_json(file_path: str) -> Dict[str, Any]:
    \"\"\"Загружает данные из JSON файла\"\"\"
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        raise Exception(f\"Ошибка загрузки JSON: {e}\")

def save_json(data: Dict[str, Any], file_path: str) -> None:
    \"\"\"Сохраняет данные в JSON файл\"\"\"
    try:
        ensure_dir(os.path.dirname(file_path))
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except Exception as e:
        raise Exception(f\"Ошибка сохранения JSON: {e}\")
