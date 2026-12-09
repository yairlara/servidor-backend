import os
import time
import mysql.connector
from flask import Flask, request, jsonify

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "db"),
        user=os.getenv("DB_USER", "usuario"),
        password=os.getenv("DB_PASSWORD", "clave123"),
        database=os.getenv("DB_NAME", "motos_db")
    )

def init_db():
    for _ in range(15):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS motos (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    modelo VARCHAR(120) NOT NULL,
                    detalle VARCHAR(200) NOT NULL,
                    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            cursor.close()
            conn.close()
            print("Tabla 'motos' lista.")
            return
        except Exception as e:
            print("Esperando a MariaDB...", e)
            time.sleep(2)

@app.route("/api/motos", methods=["GET"])
def listar_motos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, modelo, detalle, creado_en FROM motos ORDER BY id DESC")
    datos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(datos)

@app.route("/api/motos", methods=["POST"])
def crear_moto():
    body = request.get_json() or {}
    modelo = body.get("modelo", "").strip()
    detalle = body.get("detalle", "").strip()
    if not modelo or not detalle:
        return jsonify({"error": "Modelo y detalle son obligatorios"}), 400
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO motos (modelo, detalle) VALUES (%s, %s)", (modelo, detalle))
    conn.commit()
    nuevo_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"id": nuevo_id, "modelo": modelo, "detalle": detalle}), 201

@app.route("/api/motos/<int:moto_id>", methods=["DELETE"])
def eliminar_moto(moto_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM motos WHERE id = %s", (moto_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"eliminado": moto_id})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)