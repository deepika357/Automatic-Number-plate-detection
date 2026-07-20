import sys
import glob
import os
import numpy as np
import cv2
from PIL import Image
import pytesseract
import re
import sqlite3
import time

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

arduino = None
serial_module = None
SerialException = Exception

try:
    import serial
    serial_module = serial
    from serial import SerialException
except ImportError:
    print("Warning: pyserial is not installed. Arduino gate control is disabled.")

if serial_module is not None:
    try:
        arduino = serial_module.Serial(port='COM4', baudrate=9600, timeout=2)
        time.sleep(2)  # Allow Arduino time to reset after connection
    except Exception as e:
        print(f"Warning: Could not open Arduino serial port COM4: {e}")
        arduino = None

db_path = os.path.join(os.path.dirname(__file__), "vehicles.db")

def open_toll_gate():
    if arduino is None:
        print("Arduino gate control is unavailable. Skipping gate operation.")
        return

    arduino.write(b"OPEN\n")  # Send the OPEN command
    print("🚦 Sent OPEN command to Arduino. Waiting for confirmations...")

    while True:
        if arduino.in_waiting > 0:
            response = arduino.readline().decode().strip()
            print(f"Arduino response: {response}")

            if response == "GATE_OPENED":
                print("✅ Gate is now open.")
            elif response == "GATE_CLOSED":
                print("✅ Gate has been closed.")
                break  # Exit loop after gate closes


# Quick sort
def partition(arr, low, high):
    i = low - 1
    pivot = arr[high]
    for j in range(low, high):
        if arr[j] < pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i+1], arr[high] = arr[high], arr[i+1]
    return i+1

def quickSort(arr, low, high):
    if low < high:
        pi = partition(arr, low, high)
        quickSort(arr, low, pi-1)
        quickSort(arr, pi+1, high)
    return arr

def ensure_db():
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vehicle_number TEXT NOT NULL,
                payment_time TEXT NOT NULL
            )
        ''')
        conn.commit()


def load_db_vehicle_numbers():
    ensure_db()
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT vehicle_number FROM vehicles")
        rows = [row[0].upper() for row in cursor.fetchall()]
    return quickSort(rows, 0, len(rows) - 1) if rows else []

def number_plate_detection(img):
    def clean2_plate(plate):
        gray_img = cv2.cvtColor(plate, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray_img, 110, 255, cv2.THRESH_BINARY)
        num_contours, hierarchy = cv2.findContours(thresh.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        if num_contours:
            contour_area = [cv2.contourArea(c) for c in num_contours]
            max_cntr_index = np.argmax(contour_area)
            max_cnt = num_contours[max_cntr_index]
            max_cntArea = contour_area[max_cntr_index]
            x, y, w, h = cv2.boundingRect(max_cnt)
            if not ratioCheck(max_cntArea, w, h):
                return plate, None
            final_img = thresh[y:y+h, x:x+w]
            return final_img, [x, y, w, h]
        else:
            return plate, None

    def ratioCheck(area, width, height):
        ratio = float(width) / float(height)
        if ratio < 1:
            ratio = 1 / ratio
        if (area < 1063.62 or area > 73862.5) or (ratio < 3 or ratio > 6):
            return False
        return True

    def isMaxWhite(plate):
        avg = np.mean(plate)
        return avg >= 115

    def ratio_and_rotation(rect):
        (x, y), (width, height), rect_angle = rect
        if width > height:
            angle = -rect_angle
        else:
            angle = 90 + rect_angle
        if angle > 15:
            return False
        if height == 0 or width == 0:
            return False
        area = height * width
        return ratioCheck(area, width, height)

    img2 = cv2.GaussianBlur(img, (5, 5), 0)
    img2 = cv2.cvtColor(img2, cv2.COLOR_BGR2GRAY)
    img2 = cv2.Sobel(img2, cv2.CV_8U, 1, 0, ksize=3)
    _, img2 = cv2.threshold(img2, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    element = cv2.getStructuringElement(shape=cv2.MORPH_RECT, ksize=(17, 3))
    morph_img_threshold = img2.copy()
    cv2.morphologyEx(src=img2, op=cv2.MORPH_CLOSE, kernel=element, dst=morph_img_threshold)
    num_contours, hierarchy = cv2.findContours(morph_img_threshold, mode=cv2.RETR_EXTERNAL, method=cv2.CHAIN_APPROX_NONE)
    for i, cnt in enumerate(num_contours):
        min_rect = cv2.minAreaRect(cnt)
        if ratio_and_rotation(min_rect):
            x, y, w, h = cv2.boundingRect(cnt)
            plate_img = img[y:y+h, x:x+w]
            if isMaxWhite(plate_img):
                clean_plate, rect = clean2_plate(plate_img)
                if rect:
                    x1, y1, w1, h1 = rect
                    x, y, w, h = x + x1, y + y1, w1, h1
                    plate_im = Image.fromarray(clean_plate)
                    text = pytesseract.image_to_string(plate_im, lang='eng')
                    return text
    return None



def main():
    print("HELLO!!")
    print("Welcome to the Number Plate Detection System.\n")

    array = []
    root_dir = os.path.dirname(__file__)
    dataset_patterns = ["Dataset/*.jpeg", "Dataset/*.jpg"]
    search_patterns = ["Search_Image/*.jpeg", "Search_Image/*.jpg"]

    for pattern in dataset_patterns:
        for img_path in glob.glob(os.path.join(root_dir, pattern)):
            img = cv2.imread(img_path)
            if img is None:
                print(f"Warning: Could not read image {img_path}. Skipping.")
                continue
            img2 = cv2.resize(img, (600, 600))
            cv2.imshow("Image of car", img2)
            cv2.waitKey(1000)
            cv2.destroyAllWindows()
            number_plate = number_plate_detection(img)
            if number_plate:
                res2 = str("".join(re.split("[^a-zA-Z0-9]*", number_plate))).upper()
                print(res2)
                array.append(res2)
            else:
                print("Number plate could not be detected.")

    array = quickSort(array, 0, len(array) - 1)
    print("\n\nThe Vehicle numbers registered are:")
    for plate in array:
        print(plate)
    print("\n\n")

    ensure_db()
    with sqlite3.connect(db_path) as conn:
        cursor = conn.cursor()
        for pattern in search_patterns:
            for img_path in glob.glob(os.path.join(root_dir, pattern)):
                img = cv2.imread(img_path)
                if img is None:
                    print(f"Warning: Could not read image {img_path}. Skipping.")
                    continue
                number_plate = number_plate_detection(img)
                if number_plate:
                    detected_plate = "".join(re.split("[^a-zA-Z0-9]*", number_plate)).upper()
                    print("The car number to search is:", detected_plate)

                    cursor.execute("SELECT * FROM vehicles WHERE vehicle_number = ?", (detected_plate,))
                    result = cursor.fetchone()

                    if result:
                        print("\n\nThe Vehicle is allowed to visit.")
                        open_toll_gate()
                    else:
                        print("\n\nThe Vehicle is not allowed to visit.")
                else:
                    print("\n\nNo valid car number found to search.")

if __name__ == '__main__':
    main()

