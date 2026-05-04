import face_recognition
from PIL import Image
import numpy as np
import os

def encode_face(image_path):
    """
    Takes an image path, encodes the face, and returns the encoding array as text.
    """
    img = face_recognition.load_image_file(image_path)
    encodings = face_recognition.face_encodings(img)

    if len(encodings) > 0:
        # Convert to string to store in DB
        return np.array2string(encodings[0], separator=',')
    else:
        return None
