from collections import defaultdict

emotion_history = defaultdict(int)
last_emotion = None

def emotion_meme(show_meme=True):
    import cv2
    from fer import FER
    global last_emotion, emotion_history

    face_cascade = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")
    cap = cv2.VideoCapture(0)
    detector = FER(mtcnn=False)

    emotion_memes = {
        "happy": "memes/happy.jpg",
        "sad": "memes/sad.jpg",
        "angry": "memes/angry.jpg",
        "surprise": "memes/surprise.jpg",
        "neutral": "memes/neutral.jpg",
        "fear": "memes/fear.jpg"
    }

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            if w < 40 or h < 40:
                continue

            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            face_crop = frame[y:y + h, x:x + w]
            if face_crop.size == 0:
                continue

            result = detector.top_emotion(face_crop)
            if not result or result[0] is None:
                continue

            emotion, score = result
            if emotion != last_emotion:
                emotion_history[emotion] += 1
                last_emotion = emotion

            cv2.putText(
                frame,
                f"{emotion} ({score:.2f})",
                (x, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.9,
                (0, 255, 255),
                2
            )

            # Meme yalnız show_meme=True olarsa göstərilsin
            if show_meme and emotion in emotion_memes:
                meme = cv2.imread(emotion_memes[emotion])
                if meme is not None:
                    cv2.imshow("Meme", meme)

        cv2.imshow("Emotion Detection", frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
