import pickle
import numpy as np

model = pickle.load(open("model.pkl", "rb"))

def predict_crop(features):
    prediction = model.predict([features])[0]
    probabilities = model.predict_proba([features])[0]
    confidence = round(max(probabilities) * 100, 2)

    return prediction, confidence
