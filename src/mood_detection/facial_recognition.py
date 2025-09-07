import cv2
import numpy as np
import time
from collections import deque, Counter

class FacialMoodDetector:
    def __init__(self):
        # Load OpenCV face detection (no MediaPipe needed)
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        self.smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
        
        # For smoothing mood detection over time
        self.mood_history = deque(maxlen=30)
        self.last_stable_mood = 'neutral'
        
        # Calibration baseline
        self.neutral_baseline = None
        self.calibrated = False
        
        print("✅ Simple face detector initialized (no MediaPipe required)")
    
    def detect_face_features(self, image):
        """Detect face and basic features using OpenCV"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            return None
        
        # Use the largest face
        face = max(faces, key=lambda x: x[2] * x[3])
        x, y, w, h = face
        
        # Extract face region
        face_gray = gray[y:y+h, x:x+w]
        face_color = image[y:y+h, x:x+w]
        
        # Detect eyes in face region
        eyes = self.eye_cascade.detectMultiScale(face_gray)
        
        # Detect smile in lower half of face
        smile_region = face_gray[int(h/2):h, :]
        smiles = self.smile_cascade.detectMultiScale(smile_region, 1.8, 20)
        
        return {
            'face_rect': face,
            'face_region': face_color,
            'eyes': eyes,
            'smiles': smiles,
            'eye_count': len(eyes),
            'smile_count': len(smiles)
        }
    
    def analyze_facial_expression(self, features):
        """Analyze facial expression for mood"""
        if not features:
            return 'neutral'
        
        eye_count = features['eye_count']
        smile_count = features['smile_count']
        
        # Simple rule-based emotion detection
        mood_score = 0
        
        # Smile detection (positive indicator)
        if smile_count > 0:
            mood_score += 2
        
        # Eye detection (engagement indicator)
        if eye_count >= 2:
            mood_score += 0.5
        elif eye_count == 1:
            mood_score -= 0.5  # Might indicate squinting or tiredness
        
        if mood_score >= 1.5:
            return 'positive'
        elif mood_score <= -0.5:
            return 'negative'
        else:
            return 'neutral'
    
    def smooth_mood_detection(self, current_mood):
        """Smooth mood detection over time"""
        self.mood_history.append(current_mood)
        
        if len(self.mood_history) >= 10:
            mood_counts = Counter(list(self.mood_history)[-10:])
            most_common_mood = mood_counts.most_common(1)[0][0]
            
            # Only change if consistent for several frames
            if mood_counts[most_common_mood] >= 6:  # 60% majority
                self.last_stable_mood = most_common_mood
        
        return self.last_stable_mood
    
    def calibrate_neutral_face(self, duration=3, camera_url='http://10.0.0.164:8080/video'):
        """Simple calibration - just ensure face detection works"""
        print(f"🎯 Calibration: Testing face detection for {duration} seconds...")
        print("Look directly at the camera")
        
        cap = cv2.VideoCapture(camera_url)
        if not cap.isOpened():
            print("❌ Cannot open camera")
            return False
        
        successful_detections = 0
        total_attempts = 0
        start_time = time.time()
        
        while time.time() - start_time < duration:
            ret, frame = cap.read()
            if not ret:
                continue
            
            # Flip frame horizontally (mirror effect)
            frame = cv2.flip(frame, 1)
            
            features = self.detect_face_features(frame)
            total_attempts += 1
            
            if features:
                successful_detections += 1
                
                # Draw face rectangle for feedback
                x, y, w, h = features['face_rect']
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                # Draw eyes
                for (ex, ey, ew, eh) in features['eyes']:
                    cv2.rectangle(frame, (x+ex, y+ey), (x+ex+ew, y+ey+eh), (255, 0, 0), 2)
            
            # Show countdown and detection status
            remaining = int(duration - (time.time() - start_time))
            status = "✅ Face detected" if features else "❌ No face"
            
            cv2.putText(frame, f"Calibrating... {remaining}s", (50, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, status, (50, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            cv2.imshow('Calibration', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        detection_rate = successful_detections / max(total_attempts, 1) * 100
        
        if detection_rate > 50:  # At least 50% detection rate
            self.calibrated = True
            print(f"✅ Calibration successful! Detection rate: {detection_rate:.1f}%")
            return True
        else:
            print(f"❌ Calibration failed. Detection rate: {detection_rate:.1f}%")
            print("💡 Try:")
            print("   - Better lighting")
            print("   - Position face directly in front of camera")
            print("   - Remove glasses or face coverings")
            return False
    
    def detect_mood_realtime(self, duration=10, camera_url='http://10.0.0.164:8080/video'):
        """Real-time mood detection"""
        if not self.calibrated:
            print("❌ Please calibrate first")
            return None
        
        print(f"🎥 Starting mood detection for {duration} seconds...")
        print("Express your emotions clearly!")
        
        cap = cv2.VideoCapture(camera_url)
        if not cap.isOpened():
            print("❌ Cannot open camera")
            return None
        
        mood_samples = []
        start_time = time.time()
        
        while time.time() - start_time < duration:
            ret, frame = cap.read()
            if not ret:
                continue
            
            # Flip frame horizontally (mirror effect)
            frame = cv2.flip(frame, 1)
            
            features = self.detect_face_features(frame)
            current_mood = 'neutral'
            
            if features:
                detected_mood = self.analyze_facial_expression(features)
                current_mood = self.smooth_mood_detection(detected_mood)
                mood_samples.append(current_mood)
                
                # Draw face rectangle and features
                x, y, w, h = features['face_rect']
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                
                # Draw mood indicator
                mood_color = {
                    'positive': (0, 255, 0),
                    'negative': (0, 0, 255), 
                    'neutral': (255, 255, 0)
                }
                color = mood_color.get(current_mood, (255, 255, 255))
                
                cv2.putText(frame, f"Raw: {detected_mood}", (x, y-40), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            
            # Display current mood and countdown
            remaining = int(duration - (time.time() - start_time))
            cv2.putText(frame, f"Mood: {current_mood.upper()}", (50, 50), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
            cv2.putText(frame, f"Time: {remaining}s", (50, 100), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'q' to finish", (50, 130), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Instruction text
            cv2.putText(frame, "😊 Smile for positive  😢 Frown for negative", (50, frame.shape[0]-30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
            
            cv2.imshow('Mood Detection', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        if mood_samples:
            final_mood = Counter(mood_samples).most_common(1)[0][0]
            confidence = mood_samples.count(final_mood) / len(mood_samples) * 100
            
            print(f"✅ Detection complete!")
            print(f"🎭 Final mood: {final_mood} (confidence: {confidence:.1f}%)")
            
            return {
                'mood': final_mood,
                'confidence': confidence,
                'samples': len(mood_samples),
                'mood_distribution': dict(Counter(mood_samples))
            }
        
        return None
    
    def convert_to_music_params(self, mood_result):
        """Convert mood to music parameters"""
        if not mood_result:
            return {'mood': 'neutral', 'tempo': 90, 'key': 'major'}
        
        mood = mood_result['mood']
        confidence = mood_result.get('confidence', 50)
        
        mood_mapping = {
            'positive': {
                'mood': 'positive',
                'tempo': min(130, 90 + int(confidence * 0.4)),
                'key': 'major'
            },
            'negative': {
                'mood': 'negative', 
                'tempo': max(60, 90 - int(confidence * 0.3)),
                'key': 'minor'
            },
            'neutral': {
                'mood': 'neutral',
                'tempo': 90,
                'key': 'major'
            }
        }
        
        return mood_mapping.get(mood, mood_mapping['neutral'])