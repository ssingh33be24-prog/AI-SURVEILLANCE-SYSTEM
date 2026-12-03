# AI Surveillance System

## Overview

This project is a real time AI based surveillance system that detects dangerous situations using computer vision. It combines multiple detection techniques to identify weapons, violence, and suspicious human actions from a live camera feed.

The system is designed to improve safety by providing instant alerts through sound and email when a threat is detected.

---

## Features

* Weapon detection using a custom trained YOLO model
* Violence detection using a trained deep learning model
* Punch detection using pose estimation (MediaPipe)
* Motion based suspicious activity detection
* Person detection and tracking with IDs
* Real time alerts using sound and email
* Graphical user interface using Tkinter
* Multi layer decision system for better accuracy

---

## Technologies Used

* Python
* OpenCV
* Ultralytics YOLOv8
* MediaPipe
* Tkinter
* SMTP (for email alerts)

---

## System Architecture

The system uses multiple models working together:

1. Weapon detection model
2. Violence detection model
3. Person detection model
4. Pose based punch detection
5. Motion analysis

Final decision is made using combined logic:

* Weapon detection has highest priority
* Then violence detection
* Then punch detection
* Then motion based suspicion

---

## Project Structure

AI-Surveillance-System/
│
├── main.py
├── README.md
├── requirements.txt
├── .gitignore

---

## Installation

1. Clone the repository:

git clone https://github.com/ssingh33be24-prog/AI-SURVEILLANCE-SYSTEM.git 
cd AI-Surveillance-System

2. Create a virtual environment:

python -m venv yolo_env  
yolo_env\Scripts\activate  

3. Install dependencies:

pip install -r requirements.txt  

---

## Model Files

Download models from:

Violence Model:  
https://drive.google.com/file/d/19tTnhySOJjfoFZSEfFCgVhc2Vq-5H0Cz/view?usp=drive_link  

Weapon Model:  
https://drive.google.com/file/d/1OsuodTaPgsuYNAuCByvNp6-ED9lWKdnE/view?usp=drive_link  

Place both files inside the models folder.

---

## How to Run

python main.py  

Login credentials:

Username: admin  
Password: 1234  

---

## Results

Precision: 0.59  
Recall: 0.39  
mAP50: 0.38  

---

## Limitations

* Runs on CPU so performance may be slower
* Dataset contains some irrelevant classes which can affect accuracy
* Model may miss small or unclear objects

---

## Future Improvements

* Improve dataset quality and retrain model
* Add GPU support for faster processing
* Reduce false positives using advanced filtering
* Deploy on edge devices or cloud

---

## Author

Surya & Sahil

---

## License

This project is for educational purposes.
