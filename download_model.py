import urllib.request
import os

print("Descargando modelo de hand tracking...")

# URL del modelo
model_url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
model_path = "hand_landmarker.task"

# Descargar el modelo si no existe
if not os.path.exists(model_path):
    print("Descargando... esto puede tardar un momento")
    urllib.request.urlretrieve(model_url, model_path)
    print(f"✓ Modelo descargado: {model_path}")
else:
    print(f"✓ El modelo ya existe: {model_path}")

print("\nAhora puedes ejecutar: python hand_tracking.py")
