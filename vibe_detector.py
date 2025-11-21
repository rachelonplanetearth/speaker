"""
Vibe detector module for extracting room atmosphere signals from webcam frames.
"""

import cv2
import numpy as np
import mediapipe as mp
from typing import Dict, Optional, Tuple


class VibeDetector:
    """Detects vibe signals from webcam frames."""
    
    def __init__(self, camera_index: int = 0):
        """
        Initialize the vibe detector.
        
        Args:
            camera_index: Index of the camera to use
        """
        self.camera_index = camera_index
        self.cap = None
        self.prev_frame = None
        
        # Initialize MediaPipe Face Detection
        self.mp_face_detection = mp.solutions.face_detection
        self.face_detection = self.mp_face_detection.FaceDetection(
            model_selection=0,  # 0 for short-range, 1 for full-range
            min_detection_confidence=0.5
        )
        
        # Initialize MediaPipe Face Mesh for emotion estimation
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=10,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
    def start(self) -> bool:
        """Initialize and start the webcam."""
        try:
            # Try the specified camera index first
            self.cap = cv2.VideoCapture(self.camera_index)
            
            # If that fails or we want to find the best camera, try multiple indices
            if not self.cap.isOpened() or self.camera_index == 0:
                # Try to find a working camera, preferring built-in over external
                # On macOS, Continuity Camera (iPhone) might be 0, built-in might be 1
                for idx in [1, 0, 2, 3]:
                    if idx == self.camera_index and self.cap.isOpened():
                        break  # Already have the requested camera
                    
                    # Try this camera index
                    test_cap = cv2.VideoCapture(idx)
                    if test_cap.isOpened():
                        # Test if we can actually read from it
                        ret, frame = test_cap.read()
                        if ret and frame is not None:
                            # Close the test and use this one
                            test_cap.release()
                            if self.cap.isOpened():
                                self.cap.release()
                            self.cap = cv2.VideoCapture(idx)
                            self.camera_index = idx
                            print(f"Using camera index {idx}")
                            break
                        test_cap.release()
            
            if not self.cap.isOpened():
                return False
            
            # Set a reasonable resolution
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            return True
        except Exception as e:
            print(f"Error starting camera: {e}")
            return False
    
    def stop(self):
        """Stop the webcam and release resources."""
        if self.cap is not None:
            self.cap.release()
        self.face_detection.close()
        self.face_mesh.close()
    
    def capture_frame(self) -> Optional[np.ndarray]:
        """
        Capture a single frame from the webcam.
        
        Returns:
            Frame as numpy array, or None if capture failed
        """
        if self.cap is None or not self.cap.isOpened():
            return None
        
        ret, frame = self.cap.read()
        if not ret:
            return None
        
        return frame
    
    def calculate_brightness(self, frame: np.ndarray) -> float:
        """
        Calculate average brightness of the frame.
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            Brightness value (0-255)
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return float(np.mean(gray))
    
    def detect_faces(self, frame: np.ndarray) -> int:
        """
        Detect faces in the frame.
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            Number of faces detected
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_detection.process(rgb_frame)
        
        if results.detections:
            return len(results.detections)
        return 0
    
    def estimate_emotion(self, frame: np.ndarray) -> float:
        """
        Estimate emotion score from faces (simple heuristic).
        Returns a score from -1 (sad) to 1 (happy).
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            Emotion score between -1 and 1
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if not results.multi_face_landmarks:
            return 0.0  # Neutral if no faces
        
        emotion_scores = []
        
        for face_landmarks in results.multi_face_landmarks:
            # Simple heuristic: measure mouth curvature and eye openness
            # This is a very basic approximation
            landmarks = face_landmarks.landmark
            
            # Get key points (indices from MediaPipe Face Mesh)
            # Left eye top: 159, bottom: 145
            # Right eye top: 386, bottom: 374
            # Mouth corners: 61, 291
            # Mouth center top: 13, bottom: 14
            
            # Calculate eye openness (simplified)
            left_eye_top = landmarks[159]
            left_eye_bottom = landmarks[145]
            right_eye_top = landmarks[386]
            right_eye_bottom = landmarks[374]
            
            left_eye_open = abs(left_eye_top.y - left_eye_bottom.y)
            right_eye_open = abs(right_eye_top.y - right_eye_bottom.y)
            avg_eye_open = (left_eye_open + right_eye_open) / 2
            
            # Calculate mouth curvature
            mouth_left = landmarks[61]
            mouth_right = landmarks[291]
            mouth_top = landmarks[13]
            mouth_bottom = landmarks[14]
            
            # If mouth corners are higher than center, it's a smile
            mouth_center_y = (mouth_top.y + mouth_bottom.y) / 2
            corner_avg_y = (mouth_left.y + mouth_right.y) / 2
            
            # Smile indicator: corners higher than center
            smile_score = max(0, (mouth_center_y - corner_avg_y) * 10)
            
            # Combine eye openness and smile
            emotion = (avg_eye_open * 2 + smile_score) / 3
            emotion_scores.append(emotion)
        
        if emotion_scores:
            avg_emotion = np.mean(emotion_scores)
            # Normalize to -1 to 1 range (rough approximation)
            normalized = (avg_emotion - 0.02) * 20  # Rough scaling
            return np.clip(normalized, -1.0, 1.0)
        
        return 0.0
    
    def calculate_motion(self, frame: np.ndarray) -> float:
        """
        Calculate motion score by comparing with previous frame.
        
        Args:
            frame: Current frame (BGR format)
            
        Returns:
            Motion score (higher = more motion)
        """
        if self.prev_frame is None:
            self.prev_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            return 0.0
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Calculate frame difference
        diff = cv2.absdiff(self.prev_frame, gray)
        motion_score = float(np.sum(diff))
        
        # Update previous frame
        self.prev_frame = gray
        
        return motion_score
    
    def extract_vibe(self, frame: np.ndarray) -> Dict[str, float]:
        """
        Extract all vibe signals from a frame.
        
        Args:
            frame: Input frame (BGR format)
            
        Returns:
            Dictionary with vibe signals:
            - brightness: 0-255
            - face_count: number of faces
            - emotion_score: -1 (sad) to 1 (happy)
            - motion_score: motion amount
        """
        brightness = self.calculate_brightness(frame)
        face_count = self.detect_faces(frame)
        emotion_score = self.estimate_emotion(frame)
        motion_score = self.calculate_motion(frame)
        
        return {
            'brightness': brightness,
            'face_count': float(face_count),
            'emotion_score': emotion_score,
            'motion_score': motion_score
        }
    
    def vibe_changed(self, old_vibe: Dict[str, float], 
                     new_vibe: Dict[str, float], 
                     threshold: float = 0.3) -> bool:
        """
        Check if vibe has changed significantly.
        
        Args:
            old_vibe: Previous vibe dictionary
            new_vibe: Current vibe dictionary
            threshold: Minimum change to consider significant
            
        Returns:
            True if vibe changed significantly
        """
        if old_vibe is None:
            return True
        
        # Normalize values for comparison
        # Brightness: 0-255 -> 0-1
        # Face count: assume max 10 -> 0-1
        # Emotion: already -1 to 1 -> normalize to 0-1
        # Motion: normalize by a reasonable max (e.g., 100000)
        
        old_normalized = {
            'brightness': old_vibe['brightness'] / 255.0,
            'face_count': min(old_vibe['face_count'] / 10.0, 1.0),
            'emotion_score': (old_vibe['emotion_score'] + 1) / 2.0,
            'motion_score': min(old_vibe['motion_score'] / 100000.0, 1.0)
        }
        
        new_normalized = {
            'brightness': new_vibe['brightness'] / 255.0,
            'face_count': min(new_vibe['face_count'] / 10.0, 1.0),
            'emotion_score': (new_vibe['emotion_score'] + 1) / 2.0,
            'motion_score': min(new_vibe['motion_score'] / 100000.0, 1.0)
        }
        
        # Calculate Euclidean distance
        diff = sum((new_normalized[k] - old_normalized[k]) ** 2 
                   for k in old_normalized.keys())
        distance = np.sqrt(diff)
        
        return distance >= threshold

