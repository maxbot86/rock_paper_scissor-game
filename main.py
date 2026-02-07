#!/usr/bin/env python3
"""
Juego de Piedra, Papel o Tijera con detección de gestos por webcam
Requisitos: pip install opencv-python mediapipe --break-system-packages
Usa MediaPipe Tasks API (compatible con versiones recientes de mediapipe).
"""

import os
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
import random
import time
import numpy as np
import pyttsx3
from robotHand import *
import gestures
import random
from model_train import *


# Ruta al modelo de manos (mismo que en core.py)
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_MODEL_PATH = os.path.join(_SCRIPT_DIR, "hand_landmarker.task")

#Algunas constantes
piedra_pos = [80,170,170,170,170]
papel_pos = [0,0,0,0,0]
tijera_pos = [80,0,0,170,170]
relax_pos = [40,40,40,40,40]
ok_pos = [80,170,0,0,0]
bad_pos = [80,170,0,170,170]


# Configurar voz en español (depende de las voces instaladas en el sistema)
engine = pyttsx3.init()

voices = engine.getProperty('voices')
for voice in voices:
    if "spanish" in voice.name.lower():
        engine.setProperty('voice', voice.id)
        break
#=======================================================

#Mano Robotica==========================================
#Instanciamos la clase de la mano robotica
mano = robotHand('10.200.0.196',80)
#INIT POS
mano.setEachPos(relax_pos)
#=======================================================

#Clase para deteccion de gestos con sus eventos correspondientes
class GestureDetector:
    """Detecta gestos de mano usando MediaPipe Tasks API"""

    def __init__(self):
        base_options = python.BaseOptions(model_asset_path=_MODEL_PATH)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=1,
            min_hand_detection_confidence=0.7,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.detector = vision.HandLandmarker.create_from_options(options)
        self.mp_hands = mp.tasks.vision.HandLandmarksConnections
        self.mp_drawing = mp.tasks.vision.drawing_utils
        self.mp_drawing_styles = mp.tasks.vision.drawing_styles

    def count_fingers(self, hand_landmarks, handedness_str):
        """Cuenta los dedos extendidos. hand_landmarks es lista de 21 puntos con .x, .y"""
        finger_tips = [8, 12, 16, 20]
        thumb_tip = 4

        fingers_up = 0
        is_right_hand = handedness_str == "Right"

        thumb_tip_x = hand_landmarks[thumb_tip].x
        thumb_ip_x = hand_landmarks[thumb_tip - 1].x

        if is_right_hand:
            if thumb_tip_x < thumb_ip_x:
                fingers_up += 1
        else:
            if thumb_tip_x > thumb_ip_x:
                fingers_up += 1

        for tip in finger_tips:
            if hand_landmarks[tip].y < hand_landmarks[tip - 2].y:
                fingers_up += 1

        return fingers_up

    def detect_gesture(self, frame):
        """
        Detecta el gesto en el frame
        Retorna: 'piedra', 'papel', 'tijera' o None
        """
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame_rgb)
        detection_result = self.detector.detect(mp_image)

        gesture = None
        annotated_rgb = np.copy(frame_rgb)

        if detection_result.hand_landmarks and detection_result.handedness:
            for hand_landmarks, handedness in zip(
                detection_result.hand_landmarks, detection_result.handedness
            ):
                handedness_str = handedness[0].category_name
                self.mp_drawing.draw_landmarks(
                    annotated_rgb,
                    hand_landmarks,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_drawing_styles.get_default_hand_landmarks_style(),
                    self.mp_drawing_styles.get_default_hand_connections_style(),
                )

                fingers = self.count_fingers(hand_landmarks, handedness_str)

                if fingers == 0:
                    gesture = "piedra"
                elif fingers == 5:
                    gesture = "papel"
                elif fingers == 2:
                    gesture = "tijera"

        frame_bgr = cv2.cvtColor(annotated_rgb, cv2.COLOR_RGB2BGR)
        return gesture, frame_bgr

    def close(self):
        """Libera el detector."""
        self.detector.close()

#Clase principal del juevo
class PiedraPapelTijera:
    """Juego principal de Piedra, Papel o Tijera"""
    
    def __init__(self):
        self.gestos = ['piedra', 'papel', 'tijera']
        self.puntos_usuario = 0
        self.puntos_pc = 0
        self.detector = GestureDetector()
        self.cap = None
        
        # Emojis para gestos
        self.emoji_gestos = {
            'piedra': 'O',
            'papel': 'E',
            'tijera': 'V'
        }
    
    def iniciar_camara(self):
        """Inicializa la cámara"""
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise Exception("No se pudo abrir la cámara")
        
        # Configurar resolución
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    
    def determinar_ganador(self, gesto_usuario, gesto_pc):
        """Determina quién ganó la ronda"""
        if gesto_usuario == gesto_pc:
            return 'empate'
        elif (gesto_usuario == 'piedra' and gesto_pc == 'tijera') or \
             (gesto_usuario == 'papel' and gesto_pc == 'piedra') or \
             (gesto_usuario == 'tijera' and gesto_pc == 'papel'):
            return 'usuario'
        else:
            return 'pc'
    
    def mostrar_interfaz(self, frame, texto, color=(255, 255, 255), 
                         pos_y=50, tamaño_fuente=1.5, grosor=3):
        """Muestra texto en el frame"""
        # Fondo semi-transparente para mejor legibilidad
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, pos_y - 40), (frame.shape[1], pos_y + 20), 
                     (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Texto
        cv2.putText(frame, texto, (50, pos_y), 
                   cv2.FONT_HERSHEY_DUPLEX, tamaño_fuente, color, grosor)
    
    def mostrar_marcador(self, frame):
        """Muestra el marcador en pantalla"""
        texto = f"Usuario: {self.puntos_usuario}  |  PC: {self.puntos_pc}"
        h, w = frame.shape[:2]
        
        # Fondo para el marcador
        overlay = frame.copy()
        cv2.rectangle(overlay, (0, 0), (w, 60), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
        
        cv2.putText(frame, texto, (w // 2 - 250, 40), 
                   cv2.FONT_HERSHEY_DUPLEX, 1.2, (0, 255, 255), 3)
    
    def cuenta_regresiva(self):
        """Realiza la cuenta regresiva de 3 segundos con visualización fluida"""
        mano.setEachPos(relax_pos)
        for i in range(3, 0, -1):
            inicio_num = time.perf_counter()
            while (time.perf_counter() - inicio_num) < 1.0:
                ret, frame = self.cap.read()
                if not ret:
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        return False
                    continue

                frame = cv2.flip(frame, 1)

                gesto, frame = self.detector.detect_gesture(frame)

                self.mostrar_marcador(frame)
                self.mostrar_interfaz(frame, "Prepara tu gesto...",
                                     (255, 255, 0), 150, 1.2)

                h, w = frame.shape[:2]
                cv2.putText(frame, str(i), (w // 2 - 50, h // 2),
                           cv2.FONT_HERSHEY_DUPLEX, 8, (0, 255, 255), 15)

                if gesto:
                    emoji = ''
                    cv2.putText(frame, f"Detectando: {gesto} {emoji}",
                               (50, h - 50), cv2.FONT_HERSHEY_DUPLEX, 1,
                               (255, 255, 255), 2)

                cv2.imshow('Piedra, Papel o Tijera', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    return False
            # Pequeña pausa entre números para que se vea el cambio
            if cv2.waitKey(50) & 0xFF == ord('q'):
                return False
        return True
    
    def capturar_gesto_usuario(self):
        """Captura el gesto del usuario. Espera hasta que se muestre un gesto válido (o 'Q' para salir)."""
        while True:
            ret, frame = self.cap.read()
            if not ret:
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    return None
                continue

            frame = cv2.flip(frame, 1)
            gesto, frame = self.detector.detect_gesture(frame)

            self.mostrar_marcador(frame)
            self.mostrar_interfaz(frame, "MUESTRA TU GESTO! (Piedra, Papel o Tijera)",
                                 (0, 255, 0), 150, 1.5)

            h, w = frame.shape[:2]
            if gesto:
                emoji = ''
                cv2.putText(frame, f"{gesto.upper()} {emoji}",
                           (w // 2 - 150, h // 2),
                           cv2.FONT_HERSHEY_DUPLEX, 2, (0, 255, 0), 4)
                cv2.imshow('Piedra, Papel o Tijera', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    return None
                return gesto

            cv2.imshow('Piedra, Papel o Tijera', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                return None
    
    def mostrar_resultado(self, gesto_usuario, gesto_pc, ganador):
        """Muestra el resultado de la ronda"""
        duracion = 3000  # 3 segundos
        inicio = cv2.getTickCount()
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]
            
            # Fondo oscuro
            overlay = frame.copy()
            cv2.rectangle(overlay, (0, 0), (w, h), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.7, frame, 0.3, 0, frame)
            
            # Marcador
            self.mostrar_marcador(frame)
            
            # Gestos realizados
            emoji_usuario = ''
            emoji_pc = ''
            
            cv2.putText(frame, f"Tu: {gesto_usuario} {emoji_usuario}", 
                       (50, 200), cv2.FONT_HERSHEY_DUPLEX, 1.5, 
                       (255, 255, 255), 3)
            cv2.putText(frame, f"PC: {gesto_pc} {emoji_pc}", 
                       (50, 260), cv2.FONT_HERSHEY_DUPLEX, 1.5, 
                       (255, 255, 255), 3)
            
            # Resultado
            if ganador == 'empate':
                texto_resultado = "Empate!"
                color_resultado = (255, 255, 0)
            elif ganador == 'usuario':
                texto_resultado = "Ganaste!"
                color_resultado = (0, 255, 0)
            else:
                texto_resultado = "Perdiste!"
                color_resultado = (0, 0, 255)
            
            cv2.putText(frame, texto_resultado, (w // 2 - 200, h // 2), 
                       cv2.FONT_HERSHEY_DUPLEX, 2.5, color_resultado, 5)
            
            cv2.imshow('Piedra, Papel o Tijera', frame)
            
            # Verificar si pasaron 3 segundos
            tiempo_transcurrido = (cv2.getTickCount() - inicio) / cv2.getTickFrequency() * 1000
            if tiempo_transcurrido >= duracion:
                break
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                return False

        return True

    def mostrar_mensaje_reinicio(self):
        """Muestra mensaje de reinicio"""
        duracion = 1500  # 1.5 segundos
        inicio = cv2.getTickCount()
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            h, w = frame.shape[:2]
            
            self.mostrar_marcador(frame)
            self.mostrar_interfaz(frame, "Vamos otra vez!", 
                                 (0, 255, 255), h // 2, 2)
            
            cv2.imshow('Piedra, Papel o Tijera', frame)
            
            tiempo_transcurrido = (cv2.getTickCount() - inicio) / cv2.getTickFrequency() * 1000
            if tiempo_transcurrido >= duracion:
                break
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                return False

        return True

    def jugar(self):
        """Bucle principal del juego"""
        try:
            self.iniciar_camara()
            print("Juego iniciado. Presiona 'Q' para salir.")
            
            # Mensaje inicial
            time.sleep(1)
            
            while True:
                # Cuenta regresiva
                if not self.cuenta_regresiva():
                    print("Saliste con 'Q' durante la cuenta regresiva.")
                    break

                # Capturar gesto del usuario (espera hasta que muestres un gesto válido)
                gesto_usuario = self.capturar_gesto_usuario()

                if gesto_usuario is None:
                    print("Saliste con 'Q'.")
                    break
                
                
                # Gesto aleatorio de la PC
                prediction = model.predict()
                print(f"🔮 Predicción del próximo gesto: {prediction}")
                gesto_pc = prediction
                #gesto_pc = random.choice(self.gestos)

                if gesto_pc == "piedra":
                    mano.setEachPos(gestures.piedra_pos)
                elif gesto_pc == "tijera":
                    mano.setEachPos(gestures.tijera_pos)
                elif gesto_pc == "papel":
                    mano.setEachPos(gestures.papel_pos)
                
                # Determinar ganador
                ganador = self.determinar_ganador(gesto_usuario, gesto_pc)
                
                # Actualizar puntos
                if ganador == 'usuario':
                    self.puntos_usuario += 1
                elif ganador == 'pc':
                    self.puntos_pc += 1
                
                # Mostrar resultado
                continuar = self.mostrar_resultado(gesto_usuario, gesto_pc, ganador)
                if ganador == 'usuario':
                    engine.say("Ganaste!")                
                elif ganador == 'pc':
                    engine.say("Perdiste!")
                engine.runAndWait()
                
                if not continuar:
                    break
                
                if ganador == 'usuario':
                    mano.setEachPos(gestures.bad_pos)
                elif ganador == 'pc':
                    mano.setEachPos(gestures.ok_pos)

                # Mensaje de reinicio
                continuar = self.mostrar_mensaje_reinicio()
                if not continuar:
                    break
                
                # Verificar tecla 'Q'
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                
                model.train(gesto_usuario)
                mano.setEachPos(gestures.relax_pos)

        finally:
            # Liberar recursos
            self.detector.close()
            if self.cap:
                self.cap.release()
            cv2.destroyAllWindows()
            
            print(f"\n¡Juego terminado!")
            print(f"Puntuación final - Usuario: {self.puntos_usuario} | PC: {self.puntos_pc}")


if __name__ == "__main__":

    print("=" * 60)
    print("PIEDRA, PAPEL O TIJERA - Detección por Webcam")
    print("=" * 60)
    print("\nInstrucciones:")
    print("- Piedra: Puño cerrado (0 dedos)")
    print("- Papel: Mano abierta (5 dedos)")
    print("- Tijera: Dos dedos extendidos (índice y medio)")
    print("\n- Presiona 'Q' en cualquier momento para salir")
    print("=" * 60)
    print("\nIniciando juego...\n")
    juego = PiedraPapelTijera()
    juego.jugar()
