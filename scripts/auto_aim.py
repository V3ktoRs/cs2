# -*- coding: utf-8 -*-
"""
Основной скрипт для автоматического наведения и стрельбы
"""

import time
import cv2
import numpy as np
from datetime import datetime
import os

# Импорт наших модулей
from core.capturer import FrameCapturer
from core.detector import Detector
from core.aimbot import Aimbot
from core.triggerbot import Triggerbot, FireMode
from core.recoil import RecoilControl
from core.quality import QualityMetrics
from utils.config import ConfigManager
from utils.hotkeys import HotkeyManager
from utils.logger import setup_logger

# Настройка логирования
logger = setup_logger("auto_aim")


class AutoAim:
    def __init__(self):
        # Загрузка конфигурации
        self.config = ConfigManager()

        # Инициализация компонентов
        self.capturer = FrameCapturer(
            source=self.config.get("capture.source"),
            region=self.config.get("capture.region"),
            camera_id=self.config.get("capture.camera_id")
        )

        self.detector = Detector(
            weights_path=self.config.get("detector.model_path"),
            device=self.config.get("detector.device"),
            conf=self.config.get("detector.confidence"),
            half=self.config.get("detector.half_precision")
        )

        self.aimbot = Aimbot(
            fov_radius=self.config.get("aimbot.fov_radius"),
            smooth_factor=self.config.get("aimbot.smooth_factor"),
            head_bias=self.config.get("aimbot.head_bias")
        )

        self.triggerbot = Triggerbot(
            fire_mode=FireMode[self.config.get("triggerbot.fire_mode").upper()],
            shoot_threshold=self.config.get("triggerbot.shoot_threshold"),
            burst_shots=self.config.get("triggerbot.burst_shots"),
            shot_delay=self.config.get("triggerbot.shot_delay"),
            enabled=self.config.get("triggerbot.enabled")
        )

        self.recoil = RecoilControl(
            profile_path=self.config.get("recoil.profile_path"),
            horizontal_factor=self.config.get("recoil.horizontal_factor"),
            vertical_factor=self.config.get("recoil.vertical_factor")
        )

        # Менеджер горячих клавиш
        self.hotkeys = HotkeyManager()
        self._setup_hotkeys()

        # Состояние
        self.running = False
        self.preview = True
        self.team_filter = "ALL"

        # Для сбора датасета
        self.dataset_enabled = False
        self.last_save_time = 0
        self.save_interval = 0.5  # секунды между сохранениями

    def _setup_hotkeys(self):
        """Настройка горячих клавиш"""
        self.hotkeys.register_hotkey("F6", self.toggle_aimbot, "Вкл/выкл aimbot")
        self.hotkeys.register_hotkey("F7", self.toggle_triggerbot, "Вкл/выкл triggerbot")
        self.hotkeys.register_hotkey("F8", self.toggle_master, "Вкл/выкл всё")
        self.hotkeys.register_hotkey("F9", self.cycle_team_filter, "Смена фильтра команды")
        self.hotkeys.register_hotkey("F10", self.cycle_fire_mode, "Смена режима стрельбы")
        self.hotkeys.register_hotkey("F11", self.toggle_dataset, "Вкл/выкл сбор датасета")
        self.hotkeys.register_hotkey("F12", self.force_screenshot, "Принудительный скриншот")

    def toggle_aimbot(self):
        """Переключает состояние aimbot"""
        state = self.aimbot.toggle()
        logger.info(f"Aimbot {'включен' if state else 'выключен'}")
        return state

    def toggle_triggerbot(self):
        """Переключает состояние triggerbot"""
        state = self.triggerbot.toggle()
        logger.info(f"Triggerbot {'включен' if state else 'выключен'}")
        return state

    def toggle_master(self):
        """Переключает общее состояние"""
        self.running = not self.running
        logger.info(f"Режим {'включен' if self.running else 'выключен'}")
        return self.running

    def cycle_team_filter(self):
        """Циклически меняет фильтр команды"""
        teams = ["ALL", "CT", "T"]
        current_index = teams.index(self.team_filter)
        self.team_filter = teams[(current_index + 1) % len(teams)]
        logger.info(f"Фильтр команды: {self.team_filter}")
        return self.team_filter

    def cycle_fire_mode(self):
        """Циклически меняет режим стрельбы"""
        modes = list(FireMode)
        current_index = modes.index(self.triggerbot.fire_mode)
        new_mode = modes[(current_index + 1) % len(modes)]
        self.triggerbot.set_fire_mode(new_mode)
        logger.info(f"Режим стрельбы: {new_mode.value}")
        return new_mode

    def toggle_dataset(self):
        """Переключает сбор датасета"""
        self.dataset_enabled = not self.dataset_enabled
        logger.info(f"Сбор датасета {'включен' if self.dataset_enabled else 'выключен'}")
        return self.dataset_enabled

    def force_screenshot(self):
        """Делает принудительный скриншот"""
        frame = self.capturer.get_frame()
        if frame is not None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            filename = f"data/dataset/screenshots/{timestamp}.jpg"
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            cv2.imwrite(filename, frame)
            logger.info(f"Скриншот сохранен: {filename}")

    def run(self):
        """Основной цикл программы"""
        logger.info("Запуск AutoAim...")
        logger.info(self.hotkeys.get_hotkey_info())

        self.hotkeys.start_listening()
        self.running = True

        try:
            while True:
                if not self.running:
                    time.sleep(0.1)
                    continue

                # Захват кадра
                frame = self.capturer.get_frame()
                if frame is None:
                    time.sleep(0.01)
                    continue

                # Детекция объектов
                detections = self.detector.detect(frame)

                # Выбор цели
                target = self.aimbot.select_target(detections, self.team_filter)

                # Вычисление смещения для наведения
                screen_center = (frame.shape[1] // 2, frame.shape[0] // 2)
                aim_offset = self.aimbot.calculate_aim_offset(target, screen_center)

                # Применение наведения
                if self.aimbot.enabled and aim_offset != (0, 0):
                    dx, dy = aim_offset
                    # Здесь будет код перемещения мыши
                    # mouse_move(dx, dy)

                # Проверка необходимости стрельбы
                if self.triggerbot.should_shoot(aim_offset):
                    # Начало стрельбы и учет отдачи
                    self.recoil.start_firing()
                    # Здесь будет код управления стрельбой
                    # shoot()
                else:
                    self.recoil.stop_firing()

                # Применение компенсации отдачи
                if self.recoil.is_firing:
                    time_since_shot = time.time() - self.recoil.shot_start_time
                    recoil_dx, recoil_dy = self.recoil.get_recoil_offset(time_since_shot)
                    # Здесь будет код компенсации отдачи
                    # mouse_move(recoil_dx, recoil_dy)

                # Сбор датасета (если включен)
                if self.dataset_enabled and time.time() - self.last_save_time > self.save_interval:
                    self._save_to_dataset(frame, detections)
                    self.last_save_time = time.time()

                # Превью (если включено)
                if self.preview:
                    preview_frame = self._draw_preview(frame, detections, target, aim_offset)
                    cv2.imshow("AutoAim Preview", preview_frame)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break

                time.sleep(0.01)  # Небольшая пауза для снижения нагрузки на CPU

        except KeyboardInterrupt:
            logger.info("Остановка по запросу пользователя")
        finally:
            self.cleanup()

    def _save_to_dataset(self, frame, detections):
        """Сохраняет данные в датасет"""
        # Проверка качества изображения
        sharpness = QualityMetrics.calculate_sharpness(frame)
        brightness = QualityMetrics.calculate_brightness(frame)

        if sharpness < 100 or brightness < 40 or brightness > 220:
            return  # Пропускаем кадры низкого качества

        # Сохранение изображения и разметки
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        img_filename = f"data/dataset/train/images/{timestamp}.jpg"
        label_filename = f"data/dataset/train/labels/{timestamp}.txt"

        # Создание директорий, если не существуют
        os.makedirs(os.path.dirname(img_filename), exist_ok=True)
        os.makedirs(os.path.dirname(label_filename), exist_ok=True)

        # Сохранение изображения
        cv2.imwrite(img_filename, frame)

        # Сохранение разметки в формате YOLO
        with open(label_filename, 'w') as f:
            for detection in detections:
                class_id = detection["class"]
                x_center = (detection["bbox"][0] + detection["bbox"][2]) / 2 / frame.shape[1]
                y_center = (detection["bbox"][1] + detection["bbox"][3]) / 2 / frame.shape[0]
                width = (detection["bbox"][2] - detection["bbox"][0]) / frame.shape[1]
                height = (detection["bbox"][3] - detection["bbox"][1]) / frame.shape[0]

                f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")

        logger.debug(f"Сохранено в датасет: {img_filename}")

    def _draw_preview(self, frame, detections, target, aim_offset):
        """Создает preview с визуализацией детекций и прицела"""
        preview = frame.copy()

        # Рисуем FOV круг
        cv2.circle(preview, (frame.shape[1] // 2, frame.shape[0] // 2),
                   self.aimbot.fov_radius, (0, 255, 255), 2)

        # Рисуем детекции
        for detection in detections:
            x1, y1, x2, y2 = detection["bbox"]
            color = (0, 255, 0) if detection == target else (0, 0, 255)
            cv2.rectangle(preview, (x1, y1), (x2, y2), color, 2)
            cv2.putText(preview, f"{detection['class']}: {detection['confidence']:.2f}",
                        (x1, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)

        # Рисуем прицел
        dx, dy = aim_offset
        center_x, center_y = frame.shape[1] // 2, frame.shape[0] // 2
        target_x, target_y = center_x + dx, center_y + dy

        cv2.line(preview, (center_x - 20, center_y), (center_x + 20, center_y), (0, 0, 255), 2)
        cv2.line(preview, (center_x, center_y - 20), (center_x, center_y + 20), (0, 0, 255), 2)

        if target:
            cv2.line(preview, (center_x, center_y), (target_x, target_y), (255, 0, 0), 2)
            cv2.circle(preview, (target_x, target_y), 5, (255, 0, 0), -1)

        # Добавляем информацию о состоянии
        status_text = [
            f"Aimbot: {'ON' if self.aimbot.enabled else 'OFF'}",
            f"Triggerbot: {'ON' if self.triggerbot.enabled else 'OFF'}",
            f"Team: {self.team_filter}",
            f"Fire mode: {self.triggerbot.fire_mode.value}",
            f"Dataset: {'ON' if self.dataset_enabled else 'OFF'}"
        ]

        for i, text in enumerate(status_text):
            cv2.putText(preview, text, (10, 30 + i * 25),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        return preview

    def cleanup(self):
        """Очистка ресурсов"""
        self.capturer.release()
        self.hotkeys.stop_listening()
        cv2.destroyAllWindows()
        logger.info("Ресурсы освобождены")


if __name__ == "__main__":
    aim = AutoAim()
    aim.run()
