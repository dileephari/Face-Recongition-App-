from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import UploadedImage, FaceAnalysis
from deepface import DeepFace
from facedetection.form import CustomUserForm
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
import numpy as np
import os
from django.core.files.base import ContentFile
from .models import ClassVideo
from django.contrib.auth.decorators import login_required
from django.conf import settings
import base64
from .models import Profile
import face_recognition
from django.http import HttpResponse
import cv2
from django.conf import settings
import os
from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array
import winsound
from django.http import StreamingHttpResponse




def index(request):
    return render(request, 'index.html')


def analyze_face(request):
    if request.method == "POST" and request.FILES["image"]:
        image = request.FILES["image"]
        uploaded = UploadedImage.objects.create(image=image)

        result_data = DeepFace.analyze(img_path=uploaded.image.path, actions=['age', 'gender', 'race', 'emotion'])

        return render(request, "analyze_face.html", {"result_data": result_data[0]})
    return render(request, "analyze_face.html")


def login_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('home')  # Replace 'home' with your desired redirect URL
        else:
            messages.error(request, 'Incorrect username or password.')
    
    return render(request, 'login.html')    



def register(request):
    if request.method == "POST":
        form = CustomUserForm(request.POST, request.FILES)
        captured_image = request.POST.get("captured_image")

        if form.is_valid():
            user = form.save(commit=True)  # creates user + profile in save()
            
            # Double check profile exists (failsafe)
            profile, created = Profile.objects.get_or_create(user=user)

            # If webcam used
            if captured_image:
                format, imgstr = captured_image.split(';base64,') 
                ext = format.split('/')[-1]
                profile.face_image.save(
                    f"{user.username}_face.{ext}",
                    ContentFile(base64.b64decode(imgstr)),
                    save=True
                )

            profile.save()
            return redirect("login")
    else:
        form = CustomUserForm()
    return render(request, "register.html", {"form": form})

def logout_view(request):
  if request.user.is_authenticated:
    logout(request)
    messages.success(request,"Loged out Successfully")
  return redirect("/")

@login_required
def watch_videos(request):
    if request.method == "POST":
        face_image = request.FILES.get("face_image")
        if face_image:
            # Save temporary captured image
            captured_path = os.path.join(settings.MEDIA_ROOT, "faces", "captured.png")
            os.makedirs(os.path.dirname(captured_path), exist_ok=True)
            with open(captured_path, "wb+") as f:
                for chunk in face_image.chunks():
                    f.write(chunk)

            # ✅ Load stored user face (from signup)
            try:
                user_profile = Profile.objects.get(user=request.user)
            except Profile.DoesNotExist:
                return render(request, "watch_videos.html", {"error": "User profile not found."})

            if not user_profile.face_image:
                return render(request, "watch_videos.html", {"error": "No face registered for this user."})

            registered_path = user_profile.face_image.path

            # ✅ Compare faces
            try:
                # Registered face encodings
                reg_image = face_recognition.load_image_file(registered_path)
                reg_encodings = face_recognition.face_encodings(reg_image)

                if len(reg_encodings) == 0:
                    return render(request, "watch_videos.html", {"error": "No face found in registered image."})

                # Average encoding (if multiple faces are detected)
                reg_encoding = np.mean(reg_encodings, axis=0)

                # Captured face encoding
                cap_image = face_recognition.load_image_file(captured_path)
                cap_encodings = face_recognition.face_encodings(cap_image)

                if len(cap_encodings) == 0:
                    return render(request, "watch_videos.html", {"error": "Face not detected properly. Try again."})

                cap_encoding = cap_encodings[0]

                # ✅ Use face distance (more reliable than compare_faces)
                face_distance = face_recognition.face_distance([reg_encoding], cap_encoding)[0]

                # Adjust tolerance (default=0.6 → make stricter, e.g. 0.45)
                if face_distance < 0.45:
                    return redirect("video_list")  # ✅ Success
                else:
                    return render(
                        request,
                        "watch_videos.html",
                        {"error": "Face did not match! Access Denied."}
                    )

            except Exception as e:
                return render(request, "watch_videos.html", {"error": f"Error: {str(e)}"})

    return render(request, "watch_videos.html")

def video_list(request):
    videos = ClassVideo.objects.all()   # show all, since only admin uploads
    return render(request, "video_list.html", {"videos": videos})

# ----------------------------
# Watch a single video
# ----------------------------

def video_detail(request, video_id):
    video = get_object_or_404(ClassVideo, id=video_id)
    return render(request, "video_detail.html", {"video": video})

def door_open(request):
    status = None

    if request.method == "POST":
        face_image = request.FILES.get("face_image")
        if face_image:
            captured_path = os.path.join(settings.MEDIA_ROOT, "faces", "captured.png")
            os.makedirs(os.path.dirname(captured_path), exist_ok=True)
            with open(captured_path, "wb+") as f:
                for chunk in face_image.chunks():
                    f.write(chunk)

            try:
                user_profile = Profile.objects.get(user=request.user)
            except Profile.DoesNotExist:
                return render(request, "door_open.html", {"status": "❌ User profile not found."})

            if not user_profile.face_image:   # ✅ field name ശരിയാക്കി
                return render(request, "door_open.html", {"status": "❌ No registered face for this user."})

            registered_path = user_profile.face_image.path  # ✅ ശരിയായ field

            try:
                reg_image = face_recognition.load_image_file(registered_path)
                reg_encodings = face_recognition.face_encodings(reg_image)

                if len(reg_encodings) == 0:
                    return render(request, "door_open.html", {"status": "❌ No face found in registered image."})

                reg_encoding = np.mean(reg_encodings, axis=0)

                cap_image = face_recognition.load_image_file(captured_path)
                cap_encodings = face_recognition.face_encodings(cap_image)

                if len(cap_encodings) == 0:
                    return render(request, "door_open.html", {"status": "⚠️ No face detected. Try again."})

                cap_encoding = cap_encodings[0]

                face_distance = face_recognition.face_distance([reg_encoding], cap_encoding)[0]

                if face_distance < 0.45:
                    status = "Door Open 🚪✅"
                else:
                    status = "Access Denied ❌"

            except Exception as e:
                status = f"⚠️ Error: {str(e)}"

    return render(request, "door_open.html", {"status": status})




BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model = load_model(os.path.join(settings.MODEL_DIR, "mask_detector.h5"), compile=False)



face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

def mask_page(request):
    return render(request, "mask_page.html")

def generate_frames():
    # Load the trained mask detection model (loads only when this function runs)
    model = load_model(os.path.join(BASE_DIR, "models", "mask_detector.h5"), compile=False)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

    cap = cv2.VideoCapture(0)

    while True:
        success, frame = cap.read()
        if not success:
            break

        # Convert to grayscale for face detection
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)

        for (x, y, w, h) in faces:
            # Extract the face ROI
            face = frame[y:y+h, x:x+w]
            face = cv2.resize(face, (100, 100))
            face = img_to_array(face) / 255.0
            face = np.expand_dims(face, axis=0)

            # Predict mask / no mask
            (mask, withoutMask) = model.predict(face)[0]

            # If "No Mask", beep
            if withoutMask > mask:
                winsound.Beep(1000, 200)

            # Label
            label = "Mask" if mask > withoutMask else "No Mask"
            color = (0, 255, 0) if label == "Mask" else (0, 0, 255)

            # Draw label + rectangle
            cv2.putText(frame, label, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

        # Encode the frame for streaming
        _, buffer = cv2.imencode('.jpg', frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

    cap.release()

def video_feed(request):
    return StreamingHttpResponse(generate_frames(),
        content_type='multipart/x-mixed-replace; boundary=frame')