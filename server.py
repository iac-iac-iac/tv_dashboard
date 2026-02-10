import time
import csv
import os
import requests
from io import StringIO
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
app.config['JSON_AS_ASCII'] = False 

# ССЫЛКА НА ТВОЙ GOOGLE SHEET
GOOGLE_CSV_URL = 'https://docs.google.com/spreadsheets/d/e/2PACX-1vRgk74QUx2lxeDtoWVsdqZ75pA5HQejz2kUKahFEZTjftSNF-JnQHsc6T_paP6_DS1PGAh9MmegdGDf/pub?gid=301415434&single=true&output=csv'
CACHE_TIMEOUT = 30 

memory_store = {
    "data": [],
    "last_updated": 0
}

def fetch_google_data():
    try:
        print(f"[{time.strftime('%H:%M:%S')}] Запрос к Google Sheets...")
        response = requests.get(GOOGLE_CSV_URL, timeout=10)
        response.raise_for_status()
        response.encoding = 'utf-8' 
        
        csv_data = StringIO(response.text)
        reader = csv.reader(csv_data)
        rows = list(reader)
        
        managers_dict = {}

        for row in rows[1:]:
            if len(row) < 4: continue
            
            manager_name = row[1].strip()
            if not manager_name: continue

            pay_str = row[3].strip() if len(row) > 3 else "-"
            tests_str = row[2].strip()
            
            score = 0.0
            if pay_str and pay_str != '-':
                parts = pay_str.split('|')
                for part in parts:
                    try:
                        num_part = part.split('/')[0]
                        clean_num = "".join(c for c in num_part if c.isdigit() or c == '.')
                        if clean_num:
                            score += float(clean_num)
                    except:
                        pass

            if manager_name in managers_dict:
                managers_dict[manager_name]["score"] += score
                if pay_str != '-' and managers_dict[manager_name]["payments"] == '-':
                    managers_dict[manager_name]["payments"] = pay_str
                elif pay_str != '-' and managers_dict[manager_name]["payments"] != '-':
                    managers_dict[manager_name]["payments"] += " | " + pay_str
            else:
                managers_dict[manager_name] = {
                    "manager": manager_name,
                    "tests": tests_str,
                    "payments": pay_str,
                    "score": score
                }

        cleaned_data = list(managers_dict.values())
        cleaned_data.sort(key=lambda x: x["score"], reverse=True)
        return cleaned_data

    except Exception as e:
        print(f"ОШИБКА: {e}")
        return None

# --- НОВАЯ ЧАСТЬ: РАЗДАЧА ФАЙЛОВ ---
@app.route('/')
def index():
    # Отдаем index.html из текущей папки
    return send_from_directory('.', 'index.html')

# Раздаем остальные файлы (например, money.mp3 или картинки), если они понадобятся
@app.route('/<path:path>')
def send_static(path):
    return send_from_directory('.', path)
# -----------------------------------

@app.route('/api/sales')
def get_sales():
    now = time.time()
    
    if now - memory_store["last_updated"] > CACHE_TIMEOUT:
        new_data = fetch_google_data()
        if new_data is not None:
            memory_store["data"] = new_data
            memory_store["last_updated"] = now
        else:
            print("Используем старый кэш из-за ошибки сети")

    return jsonify({
        "status": "success",
        "timestamp": memory_store["last_updated"],
        "data": memory_store["data"]
    })

if __name__ == '__main__':
    print("🚀 СЕРВЕР ЗАПУЩЕН (WEB + API MODE)")
    # Убедись, что index.html лежит РЯДОМ с server.py
    app.run(debug=False, host='0.0.0.0', port=5000)