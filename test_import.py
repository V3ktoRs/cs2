import sys
import os

# Добавляем текущую директорию в путь
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

print(f\"Текущая директория: {current_dir}\")
print(\"Python path:\")
for p in sys.path:
    print(f\"  {p}\")

print(\"\\nПопытка импорта...\")
try:
    from core.capturer import FrameCapturer
    print(\"✓ Успешно импортирован FrameCapturer\")
except ImportError as e:
    print(f\"✗ Ошибка импорта FrameCapturer: {e}\")

try:
    from utils.logger import setup_logger
    print(\"✓ Успешно импортирован setup_logger\")
except ImportError as e:
    print(f\"✗ Ошибка импорта setup_logger: {e}\")
