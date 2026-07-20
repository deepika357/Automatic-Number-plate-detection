from flask import Flask, render_template, request, redirect, url_for, jsonify
import qrcode
import os
import sqlite3

app = Flask(__name__)


# Database setup
db_path = os.path.join(os.path.dirname(__file__), 'vehicles.db')

def init_db():
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vehicle_number TEXT NOT NULL,
            payment_time TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()
init_db()

# Route to render the payment page
@app.route('/')
def index():
    return render_template('index.html')

# Route to generate and display QR code for payment
@app.route('/pay', methods=['POST'])
def pay():
    vehicle_number = request.form['vehicle_number'].upper().strip()
    if not vehicle_number:
        return "Vehicle number is required.", 400

    # Generate QR code with vehicle number as data
    qr_data = f"Payment for vehicle: {vehicle_number}"
    qr_img = qrcode.make(qr_data)
    qr_path = os.path.join('static', 'qrcode.png')
    qr_img.save(qr_path)

    return render_template('payment.html', vehicle_number=vehicle_number, qr_path=qr_path)

# Route to verify payment and store the vehicle number in the database
@app.route('/verify', methods=['POST'])
def verify():
    vehicle_number = request.form['vehicle_number'].upper().strip()
    if not vehicle_number:
        return "Vehicle number is required.", 400


    # Simulate payment verification (in real scenarios, integrate with payment gateway API)
    payment_verified = True  # Assume payment is successful for demonstration

    if payment_verified:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO vehicles (vehicle_number, payment_time) VALUES (?, datetime('now'))", (vehicle_number,))

            conn.commit()
        return render_template('success.html', vehicle_number=vehicle_number)
    else:
        return "Payment verification failed.", 400

@app.route('/registered_vehicles')
def registered_vehicles():
    # Fetch registered vehicles from your database
    conn = sqlite3.connect('vehicles.db')
    cursor = conn.cursor()
    cursor.execute('SELECT vehicle_number, payment_time FROM vehicles')
    vehicles = cursor.fetchall()
    conn.close()
    
    return render_template('registered_vehicles.html', vehicles=vehicles)

if __name__ == '__main__':
    app.run(debug=True)
