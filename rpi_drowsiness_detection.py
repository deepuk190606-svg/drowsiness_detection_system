"""
Raspberry Pi Version - Driver Drowsiness Detection with GPIO Buzzer
====================================================================
This version runs directly on Raspberry Pi and controls a physical buzzer
through GPIO pins.

Hardware Setup:
---------------
  • Raspberry Pi (3B+ or later recommended)
  • Pi Camera Module or USB webcam
  • Active Buzzer Module (5V)
  • Jumper wires

Connections:
------------
    Raspberry Pi              Buzzer Module
    ┌───────────┐             ┌──────────────┐
    │ GPIO 17   │────────────▶│  Signal (SIG)│
    │           │             │              │
    │ 5V        │────────────▶│  VCC         │
    │           │             │              │
    │ GND       │────────────▶│  GND         │
    └───────────┘             └──────────────┘

Installation on Raspberry Pi:
------------------------------
    sudo apt update
    sudo apt install python3-opencv
    pip3 install numpy dlib pygame
    Enable camera: sudo raspi-config → Interface Options → Camera
"""

import cv2
import dlib
import numpy as np
import time
import pygame
import os
import RPi.GPIO as GPIO


class RPiDrowsinessDetector:
    """Drowsiness detector with Raspberry Pi GPIO buzzer control."""
    
    def __init__(self):
        # GPIO Setup
        self.BUZZER_PIN = 17
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(self.BUZZER_PIN, GPIO.OUT)
        GPIO.output(self.BUZZER_PIN, GPIO.LOW)
        
        # Initialize dlib
        self.detector = dlib.get_frontal_face_detector()
        self.predictor = dlib.shape_predictor(
            "shape_predictor_68_face_landmarks.dat"
        )
        
        # Eye landmarks
        self.LEFT_EYE = [42, 43, 44, 45, 46, 47]
        self.RIGHT_EYE = [36, 37, 38, 39, 40, 41]
        
        # Parameters
        self.EAR_THRESHOLD = 0.21
        self.EYE_CLOSED_FRAMES = 3
        self.COUNTER = 0
        self.COOLDOWN_TIME = 5.0
        self.last_alert_time = 0
        self.is_drowsy = False
        
        # Camera
        self.camera = cv2.VideoCapture(0)
        if not self.camera.isOpened():
            raise RuntimeError("Camera not accessible")
        
        # Sound setup
        self.setup_sound()
        
        print("=" * 50)
        print("  RASPBERRY PI DROWSINESS DETECTION")
        print("=" * 50)
        print(f"GPIO Pin {self.BUZZER_PIN}: BUZZER ACTIVE")
        print("Press 'Q' to quit\n")
    
    def setup_sound(self):
        """Create alert sound."""
        if not os.path.exists("alert.wav"):
            import wave
            sample_rate = 22050
            duration = 0.5
            frequency = 880
            
            t = np.linspace(0, duration, int(sample_rate * duration))
            beep = np.sin(2 * np.pi * frequency * t)
            beep = (beep * 32767).astype(np.int16)
            beep = np.column_stack((beep, beep))
            
            with wave.open("alert.wav", 'w') as wav_file:
                wav_file.setnchannels(2)
                wav_file.setsampwidth(2)
                wav_file.setframerate(sample_rate)
                wav_file.writeframes(beep.tobytes())
            
            pygame.mixer.init()
    
    def calculate_ear(self, eye_points):
        """Calculate Eye Aspect Ratio."""
        A = np.linalg.norm(eye_points[1] - eye_points[5])
        B = np.linalg.norm(eye_points[2] - eye_points[4])
        C = np.linalg.norm(eye_points[0] - eye_points[3])
        return (A + B) / (2.0 * C)
    
    def activate_buzzer(self, duration=2.0):
        """Activate physical buzzer through GPIO."""
        current_time = time.time()
        
        if current_time - self.last_alert_time < self.COOLDOWN_TIME:
            return
        
        self.last_alert_time = current_time
        self.is_drowsy = True
        
        print("\n" + "!" * 40)
        print("  *** DROWSINESS DETECTED! ***")
        print("  Buzzer activated!")
        print("!" * 40 + "\n")
        
        # Pulse buzzer pattern
        end_time = time.time() + duration
        
        while time.time() < end_time:
            GPIO.output(self.BUZZER_PIN, GPIO.HIGH)
            time.sleep(0.3)
            GPIO.output(self.BUZZER_PIN, GPIO.LOW)
            time.sleep(0.2)
        
        # Try to play sound too
        try:
            pygame.mixer.music.load("alert.wav")
            pygame.mixer.music.play()
        except:
            pass
    
    def get_eye_points(self, shape, indices):
        """Extract eye landmark points."""
        points = []
        for idx in indices:
            point = shape.part(idx)
            points.append(np.array([point.x, point.y]))
        return np.array(points, dtype=np.int64)
    
    def run(self):
        """Main detection loop."""
        try:
            while True:
                ret, frame = self.camera.read()
                if not ret:
                    break
                
                frame = cv2.flip(frame, 1)
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                faces = self.detector(gray, 0)
                
                for face in faces:
                    shape = self.predictor(gray, face)
                    
                    left_eye = self.get_eye_points(shape, self.LEFT_EYE)
                    right_eye = self.get_eye_points(shape, self.RIGHT_EYE)
                    
                    left_ear = self.calculate_ear(left_eye)
                    right_ear = self.calculate_ear(right_eye)
                    ear = (left_ear + right_ear) / 2.0
                    
                    if ear < self.EAR_THRESHOLD:
                        self.COUNTER += 1
                        if self.COUNTER >= self.EYE_CLOSED_FRAMES:
                            self.activate_buzzer()
                    else:
                        self.COUNTER = 0
                        self.is_drowsy = False
                    
                    # Draw eyes
                    color = (0, 0, 255) if self.is_drowsy else (0, 255, 0)
                    for pt in left_eye:
                        cv2.circle(frame, tuple(pt), 2, color, -1)
                    for pt in right_eye:
                        cv2.circle(frame, tuple(pt), 2, color, -1)
                    
                    status = "DROWSY!" if self.is_drowsy else "AWAKE"
                    cv = (0, 0, 255) if self.is_drowsy else (0, 255, 0)
                    cv2.putText(frame, f"EAR: {ear:.2f}", (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                    cv2.putText(frame, f"Status: {status}", (10, 60),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.7, cv, 2)
                
                cv2.imshow("Raspberry Pi Drowsiness Detection", frame)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
        
        except KeyboardInterrupt:
            print("\nStopping...")
        
        finally:
            GPIO.output(self.BUZZER_PIN, GPIO.LOW)
            GPIO.cleanup()
            self.camera.release()
            cv2.destroyAllWindows()
            print("System stopped. GPIO cleaned up.")


if __name__ == "__main__":
    print("Raspberry Pi Drowsiness Detection System")
    print("Ensure you have root permissions for GPIO access:")
    print("Run with: sudo python3 rpi_drowsiness_detection.py\n")
    
    try:
        detector = RPiDrowsinessDetector()
        detector.run()
    except PermissionError:
        print("ERROR: Run with sudo!")
    except Exception as e:
        print(f"Error: {e}")
        GPIO.cleanup()
