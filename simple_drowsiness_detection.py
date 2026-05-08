"""
Driver Drowsiness Detection - Simple Version
=============================================
A simpler implementation using OpenCV's built-in Haar Cascade classifiers.
No external model download required!

This version is recommended for beginners and easier to set up.
"""

import cv2
import numpy as np
import time
import pygame
import os


class SimpleDrowsinessDetector:
    """
    Simplified drowsiness detection using Haar Cascade classifiers.
    """
    
    def __init__(self):
        # Load Haar Cascade classifiers
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )
        
        # Check if cascades loaded successfully
        if self.face_cascade.empty() or self.eye_cascade.empty():
            raise RuntimeError("Error loading Haar Cascade classifiers")
        
        # Detection parameters
        self.EYE_CLOSED_FRAMES = 30    # Frames eye must be closed to trigger alert
        self.EYE_OPEN_THRESHOLD = 0.5  # Ratio of eye width to face width
        self.COOLDOWN_TIME = 10        # Seconds between alerts
        
        self.closed_counter = 0
        self.last_alert_time = 0
        self.is_drowsy = False
        self.frame_count = 0
        
        # Camera setup
        self.camera = cv2.VideoCapture(0)
        if not self.camera.isOpened():
            raise RuntimeError("Could not access camera")
        
        # Initialize sound
        self.setup_alert_sound()
        
        print("=" * 50)
        print("  SIMPLE DROWSINESS DETECTION SYSTEM")
        print("=" * 50)
        print("\nUsing: Haar Cascade Classifiers")
        print("Camera: Active")
        print("\nPress 'Q' to quit\n")
    
    def setup_alert_sound(self):
        """Create a simple alert beep."""
        try:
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
        except Exception as e:
            print(f"Sound setup note: {e}")
    
    def trigger_alert(self):
        """Sound the drowsiness alarm."""
        current_time = time.time()
        
        if current_time - self.last_alert_time < self.COOLDOWN_TIME:
            return
        
        self.last_alert_time = current_time
        self.is_drowsy = True
        
        print("\n" + "!" * 40)
        print("  *** DROWSINESS DETECTED! ***")
        print("  Take a break immediately!")
        print("!" * 40 + "\n")
        
        # Play alert sound
        try:
            pygame.mixer.init()
            pygame.mixer.music.load("alert.wav")
            pygame.mixer.music.play()
        except:
            pass  # Continue even if sound fails
    
    def detect_drowsiness(self, frame):
        """
        Detect drowsiness by analyzing eyes in the frame.
        
        Args:
            frame: Video frame from camera
        
        Returns:
            Processed frame with detection overlay
        """
        # Convert to grayscale
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(
            gray, 1.3, 5
        )
        
        eyes_detected = False
        eyes_closed = False
        
        for (x, y, w, h) in faces:
            # Draw face rectangle
            cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            # Region of interest for eyes (upper part of face)
            roi_gray = gray[y:y+int(h/2), x:x+w]
            roi_color = frame[y:y+int(h/2), x:x+w]
            
            # Detect eyes
            eyes = self.eye_cascade.detectMultiScale(roi_gray)
            
            if len(eyes) >= 2:
                eyes_detected = True
                eyes_closed = False
                
                # Check eye sizes
                eye_widths = []
                for (ex, ey, ew, eh) in eyes:
                    eye_widths.append(ew)
                    cv2.rectangle(roi_color, (ex, ey), 
                                (ex+ew, ey+eh), (0, 255, 0), 2)
                
                # If eyes are small, they might be closed
                avg_eye_width = np.mean(eye_widths)
                if avg_eye_width < w * self.EYE_OPEN_THRESHOLD:
                    eyes_closed = True
                    self.closed_counter += 1
                else:
                    self.closed_counter = max(0, self.closed_counter - 2)
            else:
                # Fewer than 2 eyes detected - likely closed
                self.closed_counter += 2
                eyes_closed = True
        
        # Check for drowsiness
        if self.closed_counter >= self.EYE_CLOSED_FRAMES:
            self.trigger_alert()
        
        # Reset if no face detected
        if len(faces) == 0:
            self.closed_counter = max(0, self.closed_counter - 1)
        
        # Update display status
        status = "DROWSY!" if self.is_drowsy else "ALERT"
        color = (0, 0, 255) if self.is_drowsy else (0, 255, 0)
        
        cv2.putText(frame, f"Status: {status}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        cv2.putText(frame, f"Eye Counter: {self.closed_counter}/{self.EYE_CLOSED_FRAMES}", 
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, "Press 'Q' to quit", 
                   (frame.shape[1] - 150, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
        return frame
    
    def run(self):
        """Main detection loop."""
        try:
            while True:
                ret, frame = self.camera.read()
                
                if not ret:
                    print("Error reading camera")
                    break
                
                # Flip horizontally
                frame = cv2.flip(frame, 1)
                
                # Process frame
                processed = self.detect_drowsiness(frame)
                
                # Add red border if drowsy
                if self.is_drowsy:
                    frame = cv2.copyMakeBorder(frame, 10, 10, 10, 10,
                                             cv2.BORDER_CONSTANT, value=(0, 0, 255))
                    self.is_drowsy = False
                
                # Display
                cv2.imshow("Drowsiness Detection", processed)
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                
                self.frame_count += 1
        
        except KeyboardInterrupt:
            print("\nStopping...")
        
        finally:
            self.camera.release()
            cv2.destroyAllWindows()
            print("System stopped.")


if __name__ == "__main__":
    print("Starting Simple Drowsiness Detection...")
    print("(This version uses OpenCV Haar Cascades - no extra downloads needed!)\n")
    
    detector = SimpleDrowsinessDetector()
    detector.run()
