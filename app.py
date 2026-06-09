from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import sqlite3
from datetime import datetime


app = Flask(__name__, template_folder='.', static_folder='.', static_url_path='')
CORS(app)

DB_NAME = 'hotel.db'

# دالة مساعدة لفتح الاتصال بقاعدة البيانات
def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # عشان ترجع البيانات في شكل ديكشنري سهل القراءة
    return conn

# 1. إنشاء الجدول لو مش موجود أول ما السيرفر يشتغل
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            guest_name TEXT NOT NULL,
            phone_number TEXT NOT NULL,
            room_type TEXT NOT NULL,
            arrival_date TEXT NOT NULL,
            departure_date TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# 2. الراوت الرئيسي لعرض الموقع
@app.route('/')
def index():
    return render_template('index.html')

# 3. راوت استقبال الحجوزات (بصيغة JSON عشان يناسب الـ jsonify)
@app.route('/book', methods=['POST'])
def book_room():
    try:
        # هنا بنستقبل البيانات سواء مبعوتة كـ Form عادية أو كـ JSON عن طريق الـ JS
        if request.is_json:
            data = request.get_json()
            name = data.get('name')
            phone = data.get('phone')
            room = data.get('room_type')
            arrival = data.get('arrival_date')
            departure = data.get('departure_date')
        else:
            name = request.form.get('name')
            phone = request.form.get('phone')
            room = request.form.get('room_type')
            arrival = request.form.get('arrival_date')
            departure = request.form.get('departure_date')

        # التأكد من إن البيانات مش فاضية
        if not all([name, phone, room, arrival, departure]):
            return jsonify({"status": "error", "message": "جميع الحقول مطلوبة"}), 400

        # حفظ البيانات في قاعدة البيانات باستخدام sqlite3
        conn = get_db_connection()
        cursor = conn.cursor()
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            INSERT INTO bookings (guest_name, phone_number, room_type, arrival_date, departure_date, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, phone, room, arrival, departure, current_time))
        
        conn.commit()
        conn.close()

        # الرد باستخدام jsonify اللى إنت طلبتها
        return jsonify({
            "status": "success", 
            "message": f"تم استلام طلب حجزك بنجاح ! سنتواصل معك قريباً على رقم {phone}."
        }), 201

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == '__main__':
    init_db()  
    app.run(debug=True)