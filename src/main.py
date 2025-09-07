from mood_detection.text_analysis import EnhancedTextMoodDetector
from mood_detection.facial_recognition import FacialMoodDetector
from music_generation.melody_generator import EnhancedMelodyGenerator
import os
import time

# Your phone camera URL - update this if your IP changes
PHONE_CAMERA_URL = 'http://10.0.0.164:8080/video'

def print_header():
    print("🎵" + "="*70 + "🎵")
    print("    🎭 AI MOOD-BASED MUSIC GENERATOR - PHASE 3 COMPLETE 🎭")
    print("     📱 Phone Camera + Enhanced Text Analysis + Music AI")
    print("🎵" + "="*70 + "🎵")

def test_phone_connection():
    """Test if phone camera is accessible"""
    import cv2
    try:
        cap = cv2.VideoCapture(PHONE_CAMERA_URL)
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            return ret and frame is not None
        return False
    except:
        return False

def get_mood_via_text():
    """Get mood through enhanced text analysis"""
    print("\n📝 ENHANCED TEXT MOOD DETECTION")
    print("-" * 35)
    
    detector = EnhancedTextMoodDetector()
    
    print("💡 Choose your input style:")
    print("   1. 🚀 Quick input - Single description")
    print("   2. 🎭 Interactive - Multiple inputs for detailed analysis")
    
    choice = input("Choose (1-2): ").strip()
    
    if choice == '2':
        return detector.interactive_mood_session()
    else:
        text = input("🗣️  Describe how you're feeling: ")
        result = detector.detect_mood(text, detailed=True)
        
        mood_params = result['mood_params']
        details = result['analysis_details']
        
        print(f"\n🎯 Analysis Results:")
        print(f"   Detected Mood: {mood_params['mood'].upper()}")
        print(f"   Confidence: {mood_params['confidence']}%")
        print(f"   Music Tempo: {mood_params['tempo']} BPM")
        print(f"   Musical Key: {mood_params['key']}")
        
        if details['keyword_matches']:
            key_words = [match[0] for match in details['keyword_matches'][:3]]
            print(f"   Key Words: {', '.join(key_words)}")
        
        return mood_params

def get_mood_via_camera():
    """Get mood through facial recognition using phone camera"""
    print("\n📱 PHONE CAMERA MOOD DETECTION")
    print("-" * 35)
    
    # Test phone connection first
    if not test_phone_connection():
        print("❌ Cannot connect to phone camera")
        print(f"📱 Make sure IP Webcam is running on your phone")
        print(f"🔗 Expected URL: {PHONE_CAMERA_URL}")
        print("💡 Check your phone's IP address in the IP Webcam app")
        return None
    
    print("✅ Phone camera connected!")
    
    facial_detector = FacialMoodDetector()
    
    print("\n🎯 CALIBRATION PHASE")
    print("📱 Position your phone so your face is clearly visible")
    print("💡 Ensure good lighting for best results")
    
    input("Press Enter when ready for calibration...")
    
    if not facial_detector.calibrate_neutral_face(duration=5, camera_url=PHONE_CAMERA_URL):
        print("❌ Calibration failed. Try:")
        print("   • Better lighting")
        print("   • Face directly visible in camera") 
        print("   • Stable phone position")
        return None
    
    print("\n🎭 MOOD DETECTION PHASE")
    print("📱 Express your current emotions clearly!")
    print("💡 Tips for better detection:")
    print("   😊 Smile genuinely for positive mood")
    print("   😢 Frown and look down for negative mood")
    print("   😐 Keep neutral expression for baseline")
    
    input("Press Enter to start mood detection...")
    
    mood_result = facial_detector.detect_mood_realtime(duration=10, camera_url=PHONE_CAMERA_URL)
    
    if mood_result:
        mood_params = facial_detector.convert_to_music_params(mood_result)
        
        print(f"\n🎯 Facial Analysis Results:")
        print(f"   Detected Mood: {mood_result['mood'].upper()}")
        print(f"   Confidence: {mood_result['confidence']:.1f}%")
        print(f"   Samples Analyzed: {mood_result['samples']}")
        print(f"   Music Tempo: {mood_params['tempo']} BPM")
        print(f"   Musical Key: {mood_params['key']}")
        
        return mood_params
    
    print("❌ Facial detection failed")
    return None

def compare_detection_methods():
    """Compare text and facial mood detection"""
    print("\n🔍 DUAL METHOD COMPARISON")
    print("-" * 30)
    
    print("First, let's get your text-based mood...")
    text_mood = get_mood_via_text()
    
    if not text_mood:
        return None
    
    print(f"\n📝 Text Result: {text_mood['mood']} mood")
    
    print("\nNow let's see what your face says...")
    camera_mood = get_mood_via_camera()
    
    if not camera_mood:
        print("📱 Camera detection failed, using text result")
        return text_mood
    
    print(f"📱 Camera Result: {camera_mood['mood']} mood")
    
    # Compare results
    print(f"\n📊 COMPARISON RESULTS:")
    print(f"   📝 Text Detection:   {text_mood['mood']:<8} | {text_mood['tempo']:>3} BPM | {text_mood['key']}")
    print(f"   📱 Facial Detection: {camera_mood['mood']:<8} | {camera_mood['tempo']:>3} BPM | {camera_mood['key']}")
    
    if text_mood['mood'] == camera_mood['mood']:
        print("✅ Both methods agree! This gives us high confidence.")
        # Use camera result as it has more detailed confidence info
        return camera_mood
    else:
        print("🤔 Methods disagree. This is interesting!")
        print("   This could mean:")
        print("   • Your expressed emotions differ from felt emotions")
        print("   • Mixed or complex emotional state")
        print("   • One method was more accurate")
        
        print(f"\n🎯 Which feels more accurate to you?")
        print(f"   1. Text result: {text_mood['mood']} mood")
        print(f"   2. Camera result: {camera_mood['mood']} mood") 
        print(f"   3. Let me choose the best")
        
        choice = input("Choose (1-3): ").strip()
        
        if choice == '1':
            return text_mood
        elif choice == '2':
            return camera_mood
        else:
            # Use the one with higher confidence
            text_conf = text_mood.get('confidence', 50)
            camera_conf = camera_mood.get('confidence', 50)
            
            if camera_conf > text_conf:
                print(f"📱 Using camera result (higher confidence: {camera_conf:.1f}%)")
                return camera_mood
            else:
                print(f"📝 Using text result (higher confidence: {text_conf:.1f}%)")
                return text_mood

def get_music_preferences():
    """Get user preferences for music generation"""
    print(f"\n🎛️  MUSIC GENERATION SETUP")
    print("-" * 30)
    
    print("🎼 Composition Length:")
    print("   1. Preview (8s) - Quick mood sample")
    print("   2. Short (16s) - Single verse") 
    print("   3. Medium (32s) - Full song structure")
    print("   4. Extended (48s) - Complete composition")
    
    try:
        length_choice = input("Choose length (1-4): ").strip()
        duration_map = {'1': 8, '2': 16, '3': 32, '4': 48}
        duration = duration_map.get(length_choice, 16)
    except:
        duration = 16
    
    print("\n🥁 Instrumentation:")
    print("   1. 🎹 Piano only - Pure and simple")
    print("   2. 🎼 Rich arrangement - Piano + bass + chords")
    print("   3. 🥁 Full band - Everything + drums")
    
    try:
        style_choice = input("Choose style (1-3): ").strip()
        add_drums = style_choice == '3'
        complexity = {'1': 'simple', '2': 'rich', '3': 'full'}.get(style_choice, 'rich')
    except:
        add_drums = False
        complexity = 'rich'
    
    return duration, add_drums, complexity

def generate_mood_music(mood_params, duration, add_drums, complexity):
    """Generate music based on detected mood"""
    print(f"\n🎵 MUSIC COMPOSITION")
    print("-" * 20)
    
    print(f"🎭 Composing {complexity} arrangement for {mood_params['mood']} mood...")
    print(f"🎼 Musical parameters:")
    print(f"   • Tempo: {mood_params['tempo']} BPM")
    print(f"   • Key: {mood_params['key']}")
    print(f"   • Duration: {duration} seconds")
    if mood_params.get('confidence'):
        print(f"   • Confidence: {mood_params['confidence']:.1f}%")
    
    generator = EnhancedMelodyGenerator()
    
    print("🔄 Generating musical composition...")
    music = generator.generate_music(mood_params, duration=duration)
    
    if add_drums:
        print("🥁 Adding rhythmic elements...")
        music = generator.add_drums(music, mood_params, duration)
    
    # Create descriptive filename
    timestamp = int(time.time())
    mood_name = mood_params['mood']
    method = "phone" if 'confidence' in mood_params else "text"
    drums_suffix = "_drums" if add_drums else ""
    
    filename = f'output/{method}_{mood_name}_{duration}s{drums_suffix}_{timestamp}.mid'
    
    # Ensure output directory exists
    os.makedirs('output', exist_ok=True)
    
    # Save composition
    music.write(filename)
    
    # Show results
    total_notes = sum(len(instrument.notes) for instrument in music.instruments)
    num_instruments = len(music.instruments)
    
    print("✅ Composition complete!")
    print(f"📁 Saved as: {filename}")
    print(f"📊 Musical stats: {total_notes} notes across {num_instruments} tracks")
    
    return filename

def main():
    print_header()
    
    try:
        # Show detection options
        print("\n🎯 MOOD DETECTION OPTIONS")
        print("-" * 30)
        print("1. 📝 Enhanced text analysis - Detailed text-based mood detection")
        print("2. 📱 Phone camera analysis - Facial emotion recognition")
        print("3. 🔍 Dual method comparison - Compare both approaches")
        print("4. ℹ️  Show camera setup info")
        
        choice = input("\nChoose detection method (1-4): ").strip()
        
        if choice == '4':
            print(f"\n📱 PHONE CAMERA SETUP:")
            print(f"   Current URL: {PHONE_CAMERA_URL}")
            print(f"   📋 Instructions:")
            print(f"      1. Install 'IP Webcam' app on your phone")
            print(f"      2. Start IP Webcam server")
            print(f"      3. Note the IP address shown in the app")
            print(f"      4. Update PHONE_CAMERA_URL in this script if needed")
            print(f"      5. Ensure phone and computer are on same WiFi")
            
            connection_ok = test_phone_connection()
            print(f"\n📶 Current connection: {'✅ Working' if connection_ok else '❌ Not accessible'}")
            
            choice = input("\nNow choose detection method (1-3): ").strip()
        
        mood_params = None
        
        if choice == '1':
            mood_params = get_mood_via_text()
        elif choice == '2':
            mood_params = get_mood_via_camera()
        elif choice == '3':
            mood_params = compare_detection_methods()
        else:
            print("🔄 Invalid choice, using enhanced text analysis...")
            mood_params = get_mood_via_text()
        
        if not mood_params:
            print("❌ Mood detection failed. Please try again.")
            return
        
        # Get music preferences
        duration, add_drums, complexity = get_music_preferences()
        
        # Generate music
        filename = generate_mood_music(mood_params, duration, add_drums, complexity)
        
        # Playback instructions
        print(f"\n🎧 ENJOY YOUR PERSONALIZED MUSIC!")
        print("-" * 40)
        print(f"🐧 Linux: timidity {filename}")
        print(f"🪟 Windows: Double-click the file or use Windows Media Player")
        print(f"🍎 Mac: Open in GarageBand or QuickTime Player")
        print(f"🎹 Music Software: Import MIDI for editing and enhancement")
        
        print(f"\n✨ Your mood-based music is ready! ✨")
        print(f"🔄 Run again to experiment with different moods and settings")
        
    except KeyboardInterrupt:
        print(f"\n\n👋 Session interrupted. Thanks for using the mood music generator!")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        print("💡 Try restarting or check your phone camera connection")

if __name__ == "__main__":
    main()