from transformers import pipeline
import numpy as np

class TextMoodDetector:
    def __init__(self):
        self.sentiment_analyzer = pipeline("sentiment-analysis", model="cardiffnlp/twitter-roberta-base-sentiment")

    def detect_mood(self,text):
        result = self.sentiment_analyzer(text)[0]
        mood_mapping = {
            'LABEL_0': {'mood': 'negative', 'tempo': 60, 'key':'minor'},
            'LABEL_1': {'mood': 'neutral', 'tempo': 90, 'key': 'major'},  
            'LABEL_2': {'mood': 'positive', 'tempo': 120, 'key': 'major'}
        }
        return mood_mapping.get(result['label'], mood_mapping['LABEL_1'])