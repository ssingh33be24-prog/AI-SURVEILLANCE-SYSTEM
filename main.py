import tkinter as tk
from tkinter import messagebox

def check_login():
    if user_entry.get() == "admin" and pass_entry.get() == "1234":
        login_window.destroy()
        open_main_app()
    else:
        messagebox.showerror("Error", "Invalid Credentials")

login_window = tk.Tk()
login_window.title("Login")
login_window.geometry("300x220")

tk.Label(login_window, text="AI Surveillance Login", font=("Arial", 14, "bold")).pack(pady=10)

tk.Label(login_window, text="Username").pack()
user_entry = tk.Entry(login_window)
user_entry.pack()

tk.Label(login_window, text="Password").pack()
pass_entry = tk.Entry(login_window, show="*")
pass_entry.pack()

tk.Button(login_window, text="Login", command=check_login, bg="blue", fg="white").pack(pady=15)

def open_main_app():
    import cv2
    from ultralytics import YOLO
    import time
    import winsound
    import smtplib
    from email.message import EmailMessage
    from threading import Thread
    from PIL import Image, ImageTk
    import math
    import mediapipe as mp

    USE_MOBILE = False
    running = False
    prev_gray = None
    persist_counter = 0

    prev_positions = {}
    person_id_counter = 0
    fight_frame_count = 0

    mp_pose = mp.solutions.pose
    pose = mp_pose.Pose()
    prev_arm_length = None

    def get_all_cameras():
        cams = []
        for i in range(5):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                cams.append(i)
                cap.release()
        return cams

    def send_email(frame):
        msg = EmailMessage()
        msg['Subject'] = 'Alert: Danger Detected'
        msg['From'] = 'singhsahilpreet2580@gmail.com'
        msg['To'] = 'itachiop567@gmail.com'
        msg.set_content('Violence or fight detected!')

        cv2.imwrite('alert.jpg', frame)

        with open('alert.jpg', 'rb') as f:
            msg.add_attachment(f.read(), maintype='image', subtype='jpeg', filename='alert.jpg')

        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
            smtp.login('singhsahilpreet2580@gmail.com', 'ecnj szyz xnfq hwyj')
            smtp.send_message(msg)

    violence_model = YOLO('models/violence.pt')
    person_model = YOLO('yolov8n.pt')
    weapon_model = YOLO('models/weapon.pt')

    def get_center(box):
        x1, y1, x2, y2 = box
        return ((x1 + x2) // 2, (y1 + y2) // 2)

    def distance(p1, p2):
        return math.sqrt((p1[0] - p2[0]) ** 2 + (p1[1] - p2[1]) ** 2)

    def get_angle(a, b, c):
        ang = math.degrees(
            math.atan2(c[1] - b[1], c[0] - b[0]) - math.atan2(a[1] - b[1], a[0] - b[0])
        )
        return abs(ang)

    def show_frame(frame):
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = ImageTk.PhotoImage(Image.fromarray(rgb))
        video_label.imgtk = img
        video_label.configure(image=img)

    def run_camera():
        nonlocal running, prev_gray, persist_counter, prev_positions
        nonlocal person_id_counter, fight_frame_count, prev_arm_length

        cameras = get_all_cameras()
        if not cameras:
            messagebox.showerror('Error', 'No camera found!')
            return

        cam_index = cameras[1] if (USE_MOBILE and len(cameras) > 1) else cameras[0]
        cap = cv2.VideoCapture(cam_index)
        cap.set(3, 640)
        cap.set(4, 480)

        last_alert_time = 0

        while running:
            ret, frame = cap.read()
            if not ret:
                break

            
            current_conf = conf_var.get()

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            motion_score = cv2.absdiff(prev_gray, gray).mean() if prev_gray is not None else 0
            prev_gray = gray

            weapon_detected = False
            allowed_weapons = [
                'knife',
                'pistol',
                'rifle',
                'shotgun',
                'machine gun',
                'smg',
                'sniper rifle',
            ]

           
            weapon_results = weapon_model(frame, conf=current_conf)
            for r in weapon_results:
                for box in r.boxes:
                    label = weapon_model.names[int(box.cls[0])].lower()
                    if label in allowed_weapons:
                        weapon_detected = True
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
                        cv2.putText(
                            frame,
                            label.upper(),
                            (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.6,
                            (0, 0, 255),
                            2,
                        )

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pose_result = pose.process(rgb_frame)
            pose_punch = False

            if pose_result.pose_landmarks:
                lm = pose_result.pose_landmarks.landmark
                h, w, _ = frame.shape

                right_wrist = lm[mp_pose.PoseLandmark.RIGHT_WRIST]
                right_elbow = lm[mp_pose.PoseLandmark.RIGHT_ELBOW]
                right_shoulder = lm[mp_pose.PoseLandmark.RIGHT_SHOULDER]
                left_wrist = lm[mp_pose.PoseLandmark.LEFT_WRIST]
                left_shoulder = lm[mp_pose.PoseLandmark.LEFT_SHOULDER]

                right_wrist_pt = (int(right_wrist.x * w), int(right_wrist.y * h))
                right_elbow_pt = (int(right_elbow.x * w), int(right_elbow.y * h))
                right_shoulder_pt = (int(right_shoulder.x * w), int(right_shoulder.y * h))
                left_wrist_pt = (int(left_wrist.x * w), int(left_wrist.y * h))
                left_shoulder_pt = (int(left_shoulder.x * w), int(left_shoulder.y * h))

                right_arm = distance(right_wrist_pt, right_shoulder_pt)
                left_arm = distance(left_wrist_pt, left_shoulder_pt)
                right_angle = get_angle(right_wrist_pt, right_elbow_pt, right_shoulder_pt)

                if prev_arm_length is not None:
                    if (
                        (right_arm - prev_arm_length > 25 or left_arm - prev_arm_length > 25)
                        and right_angle > 140
                        and motion_score < 30
                    ):
                        pose_punch = True

                prev_arm_length = max(right_arm, left_arm)

            person_results = person_model(frame, conf=current_conf)
            person_count = 0
            current_positions = {}
            person_boxes = []

            for r in person_results:
                for box in r.boxes:
                    if person_model.names[int(box.cls[0])] == 'person':
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        center = get_center((x1, y1, x2, y2))
                        person_boxes.append((x1, y1, x2, y2, center))
                        person_count += 1

            for x1, y1, x2, y2, center in person_boxes:
                matched_id = None
                for pid, prev_center in prev_positions.items():
                    if distance(center, prev_center) < 50:
                        matched_id = pid
                        break
                if matched_id is None:
                    matched_id = person_id_counter
                    person_id_counter += 1
                current_positions[matched_id] = center
                cv2.putText(
                    frame,
                    f'ID {matched_id}',
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),
                    2,
                )

            punch_detected = False
            for pid, center in current_positions.items():
                if pid in prev_positions:
                    move_dist = distance(center, prev_positions[pid])
                    if move_dist > 50 and motion_score < 40:
                        for other_pid, other_center in current_positions.items():
                            if pid != other_pid and distance(center, other_center) < 70:
                                if pose_punch:
                                    punch_detected = True
                                    cv2.putText(
                                        frame,
                                        f'PUNCH by ID {pid}',
                                        center,
                                        cv2.FONT_HERSHEY_SIMPLEX,
                                        0.7,
                                        (0, 0, 255),
                                        2,
                                    )
                                    for x1, y1, x2, y2, c in person_boxes:
                                        if c == center:
                                            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)

            prev_positions = current_positions
            frame_small = cv2.resize(frame, (320, 320))

            violence_results = violence_model(frame_small, conf=current_conf)

            violence_detected = False
            for r in violence_results:
                for box in r.boxes:
                    if violence_model.names[int(box.cls[0])] == 'violence':
                        violence_detected = True

            motion_fight = person_count >= 2 and motion_score > 40
            combined_detect = weapon_detected or violence_detected or motion_fight or punch_detected

            for x1, y1, x2, y2, center in person_boxes:
                color = (0, 255, 0)
                if weapon_detected:
                    color = (0, 0, 255)
                elif violence_detected:
                    color = (0, 0, 255)
                elif punch_detected:
                    color = (0, 165, 255)
                elif motion_fight:
                    color = (0, 255, 255)
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)

            if weapon_detected:
                cv2.putText(frame, 'WEAPON DETECTED', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 3)
            elif violence_detected:
                cv2.putText(frame, 'HIGH VIOLENCE', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 3)
            elif punch_detected:
                cv2.putText(frame, 'FIGHT', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 165, 255), 3)
            elif motion_fight:
                cv2.putText(frame, 'SUSPICIOUS', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 3)

            if violence_detected:
                persist_counter = 10
                fight_frame_count = 4

            if combined_detect:
                fight_frame_count += 1
            else:
                fight_frame_count = max(0, fight_frame_count - 1)

            if fight_frame_count > 3:
                persist_counter = 10
            else:
                persist_counter = max(0, persist_counter - 1)

            final_detect = persist_counter > 0

            def update_status():
                if weapon_detected:
                    status_label.config(text='WEAPON DETECTED', fg='red')
                elif violence_detected:
                    status_label.config(text='HIGH VIOLENCE', fg='orange')
                elif punch_detected:
                    status_label.config(text='FIGHT DETECTED', fg='red')
                elif motion_fight:
                    status_label.config(text='SUSPICIOUS ACTIVITY', fg='yellow')
                else:
                    status_label.config(text='SAFE', fg='green')

            root.after(0, update_status)

            if final_detect:
                current_time = time.time()
                if current_time - last_alert_time > 10:
                    winsound.Beep(1000, 500)
                    Thread(target=send_email, args=(frame,), daemon=True).start()
                    last_alert_time = current_time

            root.after(0, lambda f=frame: show_frame(f))

        cap.release()

    def start_camera():
        nonlocal running
        if not running:
            running = True
            Thread(target=run_camera, daemon=True).start()

    def stop_camera():
        nonlocal running
        running = False

    def toggle_camera():
        nonlocal USE_MOBILE, running
        running = False
        USE_MOBILE = not USE_MOBILE
        messagebox.showinfo('Camera', 'Camera switched')

    root = tk.Tk()
    root.title('AI Surveillance System')
    root.geometry('900x800')
    root.configure(bg='#1e1e1e')

    tk.Label(root, text='AI Surveillance System', font=('Arial', 22, 'bold'), bg='#1e1e1e', fg='white').pack(pady=15)

    status_label = tk.Label(root, text='SAFE', font=('Arial', 18, 'bold'), bg='#1e1e1e', fg='green')
    status_label.pack(pady=5)

    video_label = tk.Label(root, bg='#1e1e1e')
    video_label.pack(pady=5)

    btn_frame = tk.Frame(root, bg='#1e1e1e')
    btn_frame.pack(pady=10)

    tk.Button(btn_frame, text='Start', command=start_camera, bg='green', fg='white', font=('Arial', 12, 'bold'), width=10, height=1).grid(row=0, column=0, padx=15, pady=5)
    tk.Button(btn_frame, text='Stop', command=stop_camera, bg='red', fg='white', font=('Arial', 12, 'bold'), width=10, height=1).grid(row=0, column=1, padx=15, pady=5)
    tk.Button(btn_frame, text='Switch Camera', command=toggle_camera, bg='orange', fg='black', font=('Arial', 12, 'bold'), width=18, height=1).grid(row=1, column=0, columnspan=2, pady=8)

    slider_frame = tk.Frame(root, bg='#1e1e1e')
    slider_frame.pack(pady=8)

    tk.Label(slider_frame, text='Detection Confidence:', bg='#1e1e1e',
             fg='white', font=('Arial', 11)).grid(row=0, column=0, padx=10)

    conf_var = tk.DoubleVar(value=0.4)

    conf_slider = tk.Scale(
        slider_frame,
        from_=0.1, to=0.9,
        resolution=0.05,
        orient=tk.HORIZONTAL,
        variable=conf_var,
        bg='#1e1e1e', fg='white',
        highlightthickness=0,
        troughcolor='#444',
        activebackground='#00bfff',
        length=220,
    )
    conf_slider.grid(row=0, column=1, padx=10)

    tk.Label(slider_frame, textvariable=conf_var, bg='#1e1e1e',
             fg='yellow', font=('Arial', 11, 'bold'), width=4).grid(row=0, column=2, padx=5)

    conf_hint_label = tk.Label(root, text='Balanced', bg='#1e1e1e',
                                fg='gray', font=('Arial', 9, 'italic'))
    conf_hint_label.pack()

    def update_conf_hint(val):
        conf = float(val)
        if conf < 0.3:
            hint, color = 'Very Sensitive  (more false alarms)', '#ff9966'
        elif conf < 0.5:
            hint, color = 'Balanced', 'gray'
        elif conf < 0.7:
            hint, color = 'Strict', '#66ccff'
        else:
            hint, color = 'Very Strict  (may miss threats)', '#ff4444'
        conf_hint_label.config(text=hint, fg=color)

    conf_slider.config(command=update_conf_hint)
    

    root.mainloop()

login_window.mainloop()