import sys
import os
sys.path.append('src')

from mood_detection.facial_recognition import FacialMoodDetector

def test_phone_camera():
    print("📱 Testing Facial Recognition with Phone Camera")
    print("=" * 50)
    
    detector = FacialMoodDetector()
    
    # Test with your phone IP
    print("🔍 Step 1: Calibrating with neutral face...")
    success = detector.calibrate_neutral_face(duration=3, camera_url='http://10.0.0.164:8080/video')
    
    if not success:
        print("❌ Calibration failed")
        return
    
    print("\n🎭 Step 2: Detecting mood...")
    print("💡 Try different expressions:")
    print("   - Smile for positive mood")
    print("   - Frown for negative mood") 
    print("   - Neutral face for baseline")
    
    mood_result = detector.detect_mood_realtime(duration=10, camera_url='http://10.0.0.164:8080/video')
    
    if mood_result:
        print(f"\n✅ Mood Detection Results:")
        print(f"🎭 Detected Mood: {mood_result['mood'].upper()}")
        print(f"🎯 Confidence: {mood_result['confidence']:.1f}%")
        print(f"📊 Sample Count: {mood_result['samples']}")
        print(f"📈 Distribution: {mood_result['mood_distribution']}")
        
        # Convert to music parameters
        music_params = detector.convert_to_music_params(mood_result)
        print(f"\n🎵 Music Parameters:")
        print(f"   🎼 Mood: {music_params['mood']}")
        print(f"   🥁 Tempo: {music_params['tempo']} BPM")
        print(f"   🎹 Key: {music_params['key']}")
        
        return music_params
    else:
        print("❌ Mood detection failed")
        return None

if __name__ == "__main__":
    test_phone_camera()

    