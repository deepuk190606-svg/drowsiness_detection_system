"""
Driver Drowsiness Detection System
===================================
A simple AI-based system to detect driver drowsiness using computer vision.
Monitors driver's eye closure patterns and triggers an alert when drowsiness is detected.

Author: ECE Project
Date: 2026
"""

import cv2
import dlib
import numpy as np
from scipy.spatial import distance
import time
import pygame
import os

# Initialize pygame for alert sound
pygame.mixer.init()
ALERT_SOUND = "alert.wav"


def calculate_eye_aspect_ratio(eye_points):
    """
    Calculate Eye Aspect Ratio (EAR) to detect eye closure.
    
    EAR = (vertical_distance) / (horizontal_distance)
    
    Args:
        eye_points: List of 6 landmark points for one eye
    
    Returns:
        float: Eye Aspect Ratio value
    """
    # Vertical distances
    A = distance.euclidean(eye_points[1], eye_points[5])  # P2-P6
    B = distance.euclidean(eye_points[2], eye_points[4])  # P3-P5
    
    # Horizontal distance
    C = distance.euclidean(eye_points[0], eye_points[3])  # P1-P4
    
    # Calculate EAR
    ear = (A + B) / (2.0 * C)
    return ear


def get_eye_landmarks(shape, eye_indices):
    """
    Extract eye landmark points from face shape.
    
    Args:
        shape: dlib full_object_detection object
        eye_indices: List of indices for eye landmarks
    
    Returns:
        numpy array of eye landmark coordinates
    """
    eye_points = []
    for index in eye_indices:
        point = shape.part(index)
        eye_points.append([point.x, point.y])
    return np.array(eye_points, dtype=np.int64)


class DrowsinessDetector:
    """
    Main class for drowsiness detection system.
    Handles camera input, face detection, eye analysis, and alerts.
    """
    
    def __init__(self):
        # Initialize dlib's face detector and landmark predictor
        self.detector = dlib.get_frontal_face_detector()
        self.predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
        
        # Eye landmark indices (using dlib's 68-point model)
        # Left eye: points 42-47
        self.LEFT_EYE_INDICES = [42, 43, 44, 45, 46, 47]
        # Right eye: points 36-41
        self.RIGHT_EYE_INDICES = [36, 37, 38, 39, 40, 41]
        
        # Drowsiness detection parameters
        self.EAR_THRESHOLD = 0.21      # Threshold below which eyes are considered closed
        self.EYE_CLOSED_FRAMES = 3     # Number of consecutive frames eyes must be closed
        self.COUNTER = 0              # Counter for closed eye frames
        self.ALERT_DURATION = 2.0     # Alert sound duration in seconds
        self.COOLDOWN_TIME = 5.0      # Cooldown period between alerts
        
        # State variables
        self.is_drowsy = False
        self.alert_triggered = False
        self.last_alert_time = 0
        self.frame_count = 0
        
        # Camera setup
        self.camera = cv2.VideoCapture(0)
        if not self.camera.isOpened():
            raise RuntimeError("Could not open camera. Please check your camera connection.")
        
        # Create alert sound if it doesn't exist
        self.create_alert_sound()
        
        print("=" * 50)
        print("  DRIVER DROWSINESS DETECTION SYSTEM")
        print("=" * 50)
        print("\nSystem initialized successfully!")
        print("- Camera: Active")
        print("- Face Detection: Active")
        print("- Eye Tracking: Active")
        print("- Alert System: Active")
        print("\nPress 'Q' to quit the program\n")
        print("=" * 50)
    
    def create_alert_sound(self):
        """Generate a simple beep sound for the alert."""
        try:
            if not os.path.exists(ALERT_SOUND):
                # Generate a simple beep sound using numpy
                sample_rate = 22050
                duration = 0.5
                frequency = 880  # A5 note
                
                t = np.linspace(0, duration, int(sample_rate * duration))
                beep = np.sin(2 * np.pi * frequency * t)
                beep = (beep * 32767).astype(np.int16)
                beep = np.column_stack((beep, beep))
                
                # Save as WAV file
                import wave
                with wave.open(ALERT_SOUND, 'w') as wav_file:
                    wav_file.setnchannels(2)
                    wav_file.setsampwidth(2)
                    wav_file.setframerate(sample_rate)
                    wav_file.writeframes(beep.tobytes())
                
                print(f"Alert sound created: {ALERT_SOUND}")
        except Exception as e:
            print(f"Could not create alert sound: {e}")
    
    def trigger_alert(self):
        """Trigger the buzzer/sound alert."""
        current_time = time.time()
        
        # Check cooldown period
        if current_time - self.last_alert_time < self.COOLDOWN_TIME:
            return
        
        self.last_alert_time = current_time
        self.alert_triggered = True
        
        print("\n" + "!" * 40)
        print("  ⚠️  DROWSINESS DETECTED! ⚠️")
        print("  Please pull over safely and take a break!")
        print("!" * 40 + "\n")
        
        # Play alert sound
        try:
            pygame.mixer.music.load(ALERT_SOUND)
            pygame.mixer.music.play()
        except Exception as e:
            print(f"Alert sound error: {e}")
    
    def detect_face_and_eyes(self, frame):
        """
        Detect faces and analyze eye closure.
        
        Args:
            frame: Video frame from camera
        
        Returns:
            tuple: (processed_frame, drowsiness_detected)
        """
        # Convert frame to grayscale (face detection works better on grayscale)
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.detector(gray, 0)
        
        drowsiness_detected = False
        
        for face in faces:
            # Detect facial landmarks
            shape = self.predictor(gray, face)
            
            # Get eye landmarks for both eyes
            left_eye = get_eye_landmarks(shape, self.LEFT_EYE_INDICES)
            right_eye = get_eye_landmarks(shape, self.RIGHT_EYE_INDICES)
            
            # Calculate EAR for both eyes
            left_ear = calculate_eye_aspect_ratio(left_eye)
            right_ear = calculate_eye_aspect_ratio(right_eye)
            
            # Average EAR for both eyes
            ear = (left_ear + right_ear) / 2.0
            
            # Draw eye contours (for visualization)
            self.draw_eye_contours(frame, left_eye, right_ear < self.EAR_THRESHOLD)
            self.draw_eye_contours(frame, right_eye, left_ear < self.EAR_THRESHOLD)
            
            # Check if eyes are closed
            if ear < self.EAR_THRESHOLD:
                self.COUNTER += 1
                
                # drowsiness detected after consecutive closed frames
                if self.COUNTER >= self.EYE_CLOSED_FRAMES:
                    drowsiness_detected = True
                    self.trigger_alert()
                    self.is_drowsy = True
            else:
                self.COUNTER = 0
                self.is_drowsy = False
            
            # Display EAR value on screen
            status = "DROWSY!" if self.is_drowsy else "AWAKE"
            color = (0, 0, 255) if self.is_drowsy else (0, 255, 0)
            cv2.putText(frame, f"EAR: {ear:.2f}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Status: {status}", (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        return frame, drowsiness_detected
    
    def draw_eye_contours(self, frame, eye_points, is_closed):
        """Draw eye contours on the frame."""
        color = (0, 0, 255) if is_closed else (0, 255, 0)
        for i in range(len(eye_points)):
            cv2.circle(frame, tuple(eye_points[i]), 2, color, -1)
            if i < len(eye_points) - 1:
                cv2.line(frame, tuple(eye_points[i]), 
                        tuple(eye_points[i + 1]), color, 1)
        # Close the contour
        cv2.line(frame, tuple(eye_points[-1]), tuple(eye_points[0]), color, 1)
    
    def run(self):
        """Main loop to run the drowsiness detection system."""
        try:
            while True:
                # Capture frame from camera
                ret, frame = self.camera.read()
                
                if not ret:
                    print("Error: Failed to capture frame")
                    break
                
                # Flip frame horizontally (mirror effect)
                frame = cv2.flip(frame, 1)
                
                # Detect drowsiness
                processed_frame, drowsiness = self.detect_face_and_eyes(frame)
                
                # Add border if drowsiness detected (visual alert)
                if drowsiness:
                    frame = cv2.copyMakeBorder(frame, 10, 10, 10, 10,
                                             cv2.BORDER_CONSTANT, value=(0, 0, 255))
                
                # Display instructions
                cv2.putText(processed_frame, "Press 'Q' to quit", 
                           (processed_frame.shape[1] - 180, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
                
                # Show the video frame
                cv2.imshow("Driver Drowsiness Detection", processed_frame)
                
                self.frame_count += 1
                
                # Check for 'q' key to quit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\nSystem shutting down...")
                    break
        
        except KeyboardInterrupt:
            print("\nInterrupted by user")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Release resources and close windows."""
        self.camera.release()
        cv2.destroyAllWindows()
        pygame.mixer.quit()
        print("Camera and windows closed. Goodbye!")


def download_model():
    """
    Download the dlib face landmark predictor model.
    This model is required for accurate face landmark detection.
    """
    import urllib.request
    import tarfile
    
    url = "http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2"
    filename = "shape_predictor_68_face_landmarks.dat.bz2"
    output_file = "shape_predictor_68_face_landmarks.dat"
    
    if os.path.exists(output_file):
        print(f"Model file already exists: {output_file}")
        return
    
    print("Downloading face landmark model (this may take a few minutes)...")
    print("Model size: approximately 100MB")
    
    try:
        urllib.request.urlretrieve(url, filename)
        
        print("Extracting model file...")
        with tarfile.open(filename, 'rb') as tar:
            tar.extractall()
        
        os.remove(filename)
        print(f"Model downloaded successfully: {output_file}")
    
    except Exception as e:
        print(f"Error downloading model: {e}")
        print("\nPlease manually download from: http://dlib.net/files/shape_predictor_68_face_landmarks.dat.bz2")
        print("Extract the .dat file to the current directory.")


if __name__ == "__main__":
    # Check if model file exists
    if not os.path.exists("shape_predictor_68_face_landmarks.dat"):
        print("Face landmark model not found!")
        response = input("Would you like to download it now? (y/n): ")
        if response.lower() == 'y':
            download_model()
        else:
            print("Cannot run without the model file. Exiting...")
            exit(1)
    
    # Create and run the drowsiness detector
    detector = DrowsinessDetector()
    detector.run()
