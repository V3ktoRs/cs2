# -*- coding: utf-8 -*-
"""
Скрипт для построения профилей отдачи оружия
"""

import argparse
import json
import time
import os
import cv2
import numpy as np
from utils.helpers import ensure_dir, save_json
from utils.logger import setup_logger

# Настройка логирования
logger = setup_logger("recoil_builder")


class RecoilProfiler:
    """
    Класс для построения профилей отдачи оружия
    """

    def __init__(self, output_dir: str = "data/profiles"):
        self.output_dir = output_dir
        ensure_dir(output_dir)

    def record_recoil_pattern(self, weapon_name: str, duration: float = 5.0) -> dict:
        """
        Записывает паттерн отдачи для указанного оружия
        """
        logger.info(f"Запись паттерна отдачи для {weapon_name}...")
        logger.info("Наведите прицел на точку и нажмите Enter для начала записи")
        input()

        # Инициализируем камеру для отслеживания движения
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            logger.error("Не удалось открыть камеру")
            return {}

        # Настройки камеры
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        # Переменные для отслеживания движения
        recoil_pattern = []
        prev_frame = None
        start_time = time.time()

        logger.info("Запись начата...")

        while time.time() - start_time < duration:
            ret, frame = cap.read()
            if not ret:
                continue

            # Преобразуем в оттенки серого
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            if prev_frame is not None:
                # Вычисляем оптический поток (движение)
                flow = cv2.calcOpticalFlowFarneback(
                    prev_frame, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0
                )

                # Вычисляем среднее движение
                mean_flow = np.mean(flow, axis=(0, 1))

                # Добавляем в паттерн отдачи
                current_time = time.time() - start_time
                recoil_pattern.append({
                    "time": current_time,
                    "dx": float(mean_flow[0]),
                    "dy": float(mean_flow[1])
                })

            prev_frame = gray

            # Отображаем preview
            cv2.imshow("Recoil Recording", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        # Освобождаем ресурсы
        cap.release()
        cv2.destroyAllWindows()

        logger.info("Запись завершена")
        return recoil_pattern

    def save_recoil_profile(self, weapon_name: str, recoil_pattern: dict) -> None:
        """
        Сохраняет профиль отдачи в файл
        """
        # Загружаем существующие профили, если есть
        profiles_path = os.path.join(self.output_dir, "recoil_profiles.json")
        if os.path.exists(profiles_path):
            with open(profiles_path, 'r') as f:
                profiles = json.load(f)
        else:
            profiles = {}

        # Добавляем новый профиль
        profiles[weapon_name] = recoil_pattern

        # Сохраняем обновленные профили
        save_json(profiles, profiles_path)
        logger.info(f"Профиль отдачи для {weapon_name} сохранен")

    def analyze_recoil(self, weapon_name: str) -> dict:
        """
        Анализирует записанный паттерн отдачи и возвращает параметры компенсации
        """
        # Загружаем профиль отдачи
        profiles_path = os.path.join(self.output_dir, "recoil_profiles.json")
        if not os.path.exists(profiles_path):
            logger.error("Файл с профилями отдачи не найден")
            return {}

        with open(profiles_path, 'r') as f:
            profiles = json.load(f)

        if weapon_name not in profiles:
            logger.error(f"Профиль отдачи для {weapon_name} не найден")
            return {}

        recoil_pattern = profiles[weapon_name]

        # Анализируем паттерн отдачи
        dx_values = [point["dx"] for point in recoil_pattern]
        dy_values = [point["dy"] for point in recoil_pattern]

        # Вычисляем средние значения и стандартные отклонения
        mean_dx = np.mean(dx_values)
        mean_dy = np.mean(dy_values)
        std_dx = np.std(dx_values)
        std_dy = np.std(dy_values)

        # Определяем коэффициенты компенсации
        compensation = {
            "horizontal_factor": -mean_dx * 0.8,  # Эмпирически подобранный коэффициент
            "vertical_factor": -mean_dy * 0.8,
            "stability": 1.0 / (std_dx + std_dy + 1e-6)  # Мера стабильности отдачи
        }

        logger.info(f"Анализ отдачи для {weapon_name}:")
        logger.info(f"  Горизонтальная компенсация: {compensation['horizontal_factor']:.3f}")
        logger.info(f"  Вертикальная компенсация: {compensation['vertical_factor']:.3f}")
        logger.info(f"  Стабильность: {compensation['stability']:.3f}")

        return compensation


def main():
    """
    Основная функция скрипта построения профилей отдачи
    """
    parser = argparse.ArgumentParser(description="Построение профилей отдачи оружия")
    parser.add_argument("--weapon", type=str, required=True,
                        help="Название оружия (например, ak47, m4a1)")
    parser.add_argument("--duration", type=float, default=5.0,
                        help="Длительность записи в секундах")
    parser.add_argument("--analyze", action="store_true",
                        help="Проанализировать существующий профиль")

    args = parser.parse_args()

    profiler = RecoilProfiler()

    if args.analyze:
        # Анализируем существующий профиль
        profiler.analyze_recoil(args.weapon)
    else:
        # Записываем новый профиль
        recoil_pattern = profiler.record_recoil_pattern(args.weapon, args.duration)
        if recoil_pattern:
            profiler.save_recoil_profile(args.weapon, recoil_pattern)
            profiler.analyze_recoil(args.weapon)


if __name__ == "__main__":
    main()