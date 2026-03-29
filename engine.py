import time
import winsound
import numpy as np
import cv2
import pyautogui
from mss import mss
from ultralytics import YOLO
import os
import threading

class HuntEngine:
    def __init__(self):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.model_path = os.path.join(script_dir, 'best.pt')
        self.model = YOLO(self.model_path)
        
        files_in_dir = os.listdir(script_dir)
        sound_file = next((f for f in files_in_dir if f.lower().endswith('.wav')), None)
        self.sound_path = os.path.join(script_dir, sound_file) if sound_file else None

        self.conf = 0.7
        self.speed = 0.6
        self.is_running = False
        self.on_found_callback = None
        
        # Настройки кликера
        self.clicker_enabled = False
        self.start_key = 'f3'
        self.stop_key = 'f1'

    def start(self, conf, speed, clicker_enabled, start_key, stop_key):
        self.conf = conf
        self.speed = speed
        self.clicker_enabled = clicker_enabled
        self.start_key = start_key.lower()
        self.stop_key = stop_key.lower()
        
        # Если кликер включен — нажимаем кнопку запуска
        if self.clicker_enabled:
            pyautogui.press(self.start_key)
            
        self.is_running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        """Принудительная остановка пользователем"""
        # Если кликер включен — нажимаем кнопку остановки
        if self.is_running and self.clicker_enabled:
            pyautogui.press(self.stop_key)
            
        self.is_running = False

    def _run(self):
        with mss() as sct:
            monitor = sct.monitors[1]
            while self.is_running:
                screenshot = np.array(sct.grab(monitor))
                frame = cv2.cvtColor(screenshot, cv2.COLOR_BGRA2BGR)
                
                results = self.model.predict(frame, conf=self.conf, imgsz=1280, verbose=False)

                for r in results:
                    if len(r.boxes) > 0:
                        # Нашли биржу — стоп кликер (если включен)
                        if self.clicker_enabled:
                            pyautogui.press(self.stop_key)
                        
                        if self.sound_path:
                            winsound.PlaySound(self.sound_path, winsound.SND_FILENAME | winsound.SND_ASYNC)
                        else:
                            winsound.Beep(1000, 500)
                        
                        if self.on_found_callback:
                            self.on_found_callback()
                        
                        return # Выходим из потока

                time.sleep(self.speed)