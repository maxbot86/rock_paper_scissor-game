# 🪨✋✌️ Piedra, Papel o Tijera con IA y Visión por Computadora

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green?logo=opencv)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Hand%20Tracking-orange)
![AI](https://img.shields.io/badge/AI-Predictive%20Model-purple)
![Robotics](https://img.shields.io/badge/Robotics-WebSocket%20Control-red)
![Status](https://img.shields.io/badge/Status-Proof%20of%20Concept-yellow)
![Built with Love](https://img.shields.io/badge/Built%20with-Passion-%23ff69b4)
![Learning Project](https://img.shields.io/badge/Focus-Learning%20%26%20Exploration-lightgrey)

Un proyecto experimental que combina **Computer Vision**, **IA predictiva**, **robótica** e **interacción en tiempo real** para llevar el clásico *Piedra, Papel o Tijera* a un entorno físico–digital.

Este repositorio es una **Prueba de Concepto (PoC)** orientada a explorar integración de tecnologías más que a un producto final.


![Portada del proyecto](assets/portada.png)
---

## 🚀 ¿Qué hace este proyecto?

- Detecta gestos de la mano en tiempo real usando **OpenCV + MediaPipe**
- Interpreta los gestos del usuario: ✊ piedra, ✋ papel, ✌️ tijera
- Ejecuta el gesto de la computadora mediante una **mano robótica física**
- Mantiene un marcador visual en pantalla
- Incluye feedback por voz
- Utiliza un **modelo predictivo simple** que aprende de las jugadas del usuario para **aumentar su tasa de victoria**

---

## 🧠 Modelo Predictivo

El sistema incorpora un predictor basado en una **matriz de transición**:

- Aprende del gesto anterior del usuario
- Registra frecuencias de transición entre gestos
- Predice el próximo movimiento más probable
- Ajusta su comportamiento ronda a ronda

> No es un modelo de Deep Learning, sino un enfoque ligero, explicable y muy efectivo para este tipo de juego.

---

## 🗂️ Estructura del Proyecto

```
📁 proyecto/
│
├── main.py              # Juego principal y loop de ejecución
├── model_train.py       # Modelo predictivo (entrenamiento + predicción)
├── gestures.py          # Posiciones de la mano robótica por gesto
├── robotHand.py         # Control de la mano robótica vía WebSocket
├── download_model.py    # Descarga automática del modelo MediaPipe
├── hand_landmarker.task # Modelo de detección de manos (se descarga)
```

---

## ⚙️ Requisitos

### Software

- Python 3.9+
- Webcam

### Librerías

```bash
pip install opencv-python mediapipe numpy pyttsx3 websockets
```

> ⚠️ En algunos sistemas puede ser necesario usar `--break-system-packages`

---

## 📥 Descarga del modelo de Hand Tracking

Antes de ejecutar el juego por primera vez:

```bash
python download_model.py
```

Esto descargará el modelo oficial de **MediaPipe Hand Landmarker**.

---

## ▶️ Ejecución

```bash
python main.py
```

### Controles

- Mostrá tu gesto frente a la cámara
- Presioná **Q** para salir en cualquier momento

---

## 🤖 Mano Robótica

La mano robótica se controla mediante **WebSockets**, enviando ángulos individuales a cada servo.

Las posiciones están definidas en `gestures.py`:

- `piedra_pos`
- `papel_pos`
- `tijera_pos`
- `relax_pos`
- `ok_pos` / `bad_pos`

> El proyecto puede ejecutarse sin la mano robótica comentando esas líneas.

---

## 🎯 Estado del Proyecto

- ✔ Prueba de concepto funcional
- ✔ Integración CV + IA + Robótica
- ⚠️ No optimizado para producción
- ⚠️ Manejo de errores y estados mejorables

---

## 🔮 Posibles Extensiones

- Modelos predictivos más avanzados (Markov de orden superior, ML)
- Estadísticas de partidas
- Modo educativo / entrenamiento de gestos
- Interfaz gráfica separada
- Soporte multiusuario

---

## 📌 Nota Final

Este proyecto nació como una exploración técnica con tiempo limitado, priorizando **aprendizaje, integración y experimentación**.

Si bien es simple en concepto, sirve como base sólida para sistemas más complejos de **interacción hombre–máquina**.

---

🤖 *A veces el problema no es perder… es que la máquina aprende demasiado rápido.* 😅

