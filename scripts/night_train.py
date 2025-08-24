# -*- coding: utf-8 -*-
"""
Скрипт для ночного обучения модели на собранных данных
"""

import os
import argparse
import shutil
from pathlib import Path
from ultralytics import YOLO
from utils.helpers import ensure_dir, load_config
from utils.logger import setup_logger

# Настройка логирования
logger = setup_logger("night_train")


def prepare_dataset(dataset_root: str, val_ratio: float = 0.2) -> None:
    """
    Подготавливает датасет для обучения, создавая train/val разделение
    """
    # Пути к данным
    images_dir = os.path.join(dataset_root, "images")
    labels_dir = os.path.join(dataset_root, "labels")

    # Создаем временные директории для train/val
    train_images_dir = os.path.join(dataset_root, "train_images")
    train_labels_dir = os.path.join(dataset_root, "train_labels")
    val_images_dir = os.path.join(dataset_root, "val_images")
    val_labels_dir = os.path.join(dataset_root, "val_labels")

    ensure_dir(train_images_dir)
    ensure_dir(train_labels_dir)
    ensure_dir(val_images_dir)
    ensure_dir(val_labels_dir)

    # Получаем список всех изображений
    image_files = [f for f in os.listdir(images_dir) if f.endswith(('.jpg', '.png'))]

    # Разделяем на train/val
    split_idx = int(len(image_files) * (1 - val_ratio))
    train_files = image_files[:split_idx]
    val_files = image_files[split_idx:]

    # Копируем файлы в соответствующие директории
    for file in train_files:
        # Копируем изображение
        src_image = os.path.join(images_dir, file)
        dst_image = os.path.join(train_images_dir, file)
        shutil.copy2(src_image, dst_image)

        # Копируем соответствующий файл разметки
        label_file = os.path.splitext(file)[0] + '.txt'
        src_label = os.path.join(labels_dir, label_file)
        dst_label = os.path.join(train_labels_dir, label_file)
        if os.path.exists(src_label):
            shutil.copy2(src_label, dst_label)

    for file in val_files:
        # Копируем изображение
        src_image = os.path.join(images_dir, file)
        dst_image = os.path.join(val_images_dir, file)
        shutil.copy2(src_image, dst_image)

        # Копируем соответствующий файл разметки
        label_file = os.path.splitext(file)[0] + '.txt'
        src_label = os.path.join(labels_dir, label_file)
        dst_label = os.path.join(val_labels_dir, label_file)
        if os.path.exists(src_label):
            shutil.copy2(src_label, dst_label)

    logger.info(f"Датасет подготовлен: {len(train_files)} train, {len(val_files)} val")


def train_model(config_path: str, dataset_root: str) -> None:
    """
    Обучает модель YOLO на подготовленном датасете
    """
    # Загружаем конфигурацию
    config = load_config(config_path)
    train_config = config.get("training", {})

    # Пути к данным
    data_yaml = {
        "train": os.path.join(dataset_root, "train_images"),
        "val": os.path.join(dataset_root, "val_images"),
        "nc": 4,  # количество классов
        "names": ["c", "ch", "t", "th"]  # имена классов
    }

    # Сохраняем временный YAML файл с описанием данных
    data_yaml_path = os.path.join(dataset_root, "dataset.yaml")
    with open(data_yaml_path, 'w') as f:
        yaml.dump(data_yaml, f)

    # Загружаем модель
    model_path = config.get("detector", {}).get("model_path", "data/models/best.pt")
    model = YOLO(model_path)

    # Параметры обучения
    epochs = train_config.get("epochs", 50)
    batch_size = train_config.get("batch_size", 8)
    imgsz = train_config.get("imgsz", 640)
    learning_rate = train_config.get("learning_rate", 0.001)

    # Обучаем модель
    model.train(
        data=data_yaml_path,
        epochs=epochs,
        batch=batch_size,
        imgsz=imgsz,
        lr0=learning_rate,
        resume=False,
        save=True,
        save_period=10,
        project="runs/train",
        name="night_train"
    )

    logger.info("Обучение завершено")


def main():
    """
    Основная функция скрипта ночного обучения
    """
    parser = argparse.ArgumentParser(description="Ночное обучение модели")
    parser.add_argument("--config", type=str, default="configs/default.yaml",
                        help="Путь к файлу конфигурации")
    parser.add_argument("--dataset-root", type=str, default="data/dataset/train",
                        help="Корневая директория датасета")
    parser.add_argument("--val-ratio", type=float, default=0.2,
                        help="Доля данных для валидации")

    args = parser.parse_args()

    try:
        # Подготавливаем датасет
        logger.info("Подготовка датасета...")
        prepare_dataset(args.dataset_root, args.val_ratio)

        # Обучаем модель
        logger.info("Запуск обучения...")
        train_model(args.config, args.dataset_root)

        logger.info("Ночное обучение завершено успешно")

    except Exception as e:
        logger.error(f"Ошибка во время ночного обучения: {e}")
        raise


if __name__ == "__main__":
    main()