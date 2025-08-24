# -*- coding: utf-8 -*-
\"\"\"
Модуль обработки горячих клавиш
\"\"\"

import keyboard
from typing import Dict, Callable

class HotkeyManager:
    def __init__(self):
        self.hotkeys = {}
        self.registered = False
    
    def register_hotkey(self, key: str, callback: Callable, description: str = \"\"):
        \"\"\"Регистрирует горячую клавишу\"\"\"
        self.hotkeys[key] = {
            \"callback\": callback,
            \"description\": description
        }
    
    def start_listening(self):
        \"\"\"Начинает прослушивание горячих клавиш\"\"\"
        if self.registered:
            return
        
        for key, info in self.hotkeys.items():
            keyboard.add_hotkey(key, info[\"callback\"])
        
        self.registered = True
    
    def stop_listening(self):
        \"\"\"Останавливает прослушивание горячих клавиш\"\"\"
        keyboard.unhook_all()
        self.registered = False
    
    def get_hotkey_info(self) -> str:
        \"\"\"Возвращает информацию о зарегистрированных горячих клавишах\"\"\"
        info = \"Горячие клавиши:\n\"
        for key, data in self.hotkeys.items():
            info += f\"  {key}: {data['description']}\n\"
        return info
