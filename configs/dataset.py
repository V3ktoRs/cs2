@"
# Конфигурация датасета для обучения

# Пути к данным
train: data/dataset/train/images
val: data/dataset/val/images
test: data/dataset/test/images

# Количество классов
nc: 4

# Имена классов
names:
  0: c    # CT body
  1: ch   # CT head
  2: t    # T body
  3: th   # T head

# Параметры обучения
training:
  epochs: 100
  batch_size: 16
  imgsz: 640
  learning_rate: 0.01
  weight_decay: 0.0005
  momentum: 0.937

# Параметры аугментации
augmentation:
  hsv_h: 0.015
  hsv_s: 0.7
  hsv_v: 0.4
  degrees: 0.0
  translate: 0.1
  scale: 0.5
  shear: 0.0
  perspective: 0.0
  flipud: 0.0
  fliplr: 0.5
  mosaic: 1.0
  mixup: 0.0
"@ | Out-File -FilePath "configs/dataset.yaml" -Encoding UTF8