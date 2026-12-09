import os
import time
import mysql.connector
from flask import Flask, request, jsonify

app = Flask(__name__)

MOTOS_INICIALES = [
    (
        "Yamaha MT-09",
        "Yamaha",
        "MT-09 SP 2025",
        "890cc",
        "Motor tricilíndrico CP3, modos de manejo deportivos, quickshifter bidireccional y suspensión KYB.",
        ""
    ),
    (
        "Benelli TNT 600i",
        "Benelli",
        "TNT 600i ABS",
        "600cc",
        "Motor tetracilíndrico en línea, sonido deportivo, horquilla invertida y doble disco delantero.",
        ""
    ),
    (
        "Ducati Monster",
        "Ducati",
        "Monster 937",
        "937cc",
        "Motor Testastretta 11°, chasis monocasco ligero, control de tracción y pantalla TFT a color.",
        ""
    ),
    (
        "Suzuki GN 125F",
        "Suzuki",
        "GN 125F",
        "125cc",
        "Clásica urbana de bajo consumo, tablero con indicador de marcha y mantenimiento económico.",
        ""
    )
]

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
                    nombre VARCHAR(120) NOT NULL,
                    marca VARCHAR(80) NOT NULL,
                    modelo VARCHAR(100) NOT NULL,
                    cilindraje VARCHAR(50) NOT NULL,
                    detalle VARCHAR(255) NOT NULL,
                    foto LONGTEXT,
                    creado_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cursor.execute("SELECT COUNT(*) FROM motos")
            total = cursor.fetchone()[0]
            if total == 0:
                cursor.executemany("""
                    INSERT INTO motos (nombre, marca, modelo, cilindraje, detalle, foto)
                    VALUES (%s, %s, %s, %s, %s, %s)
                """, MOTOS_INICIALES)
            conn.commit()
            cursor.close()
            conn.close()
            print("Tabla 'motos' lista y catalogo inicial verificado.")
            return
        except Exception as e:
            print("Esperando a MariaDB...", e)
            time.sleep(2)

@app.route("/api/motos", methods=["GET"])
def listar_motos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT id, nombre, marca, modelo, cilindraje, detalle, foto, creado_en
        FROM motos ORDER BY id DESC
    """)
    datos = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(datos)

@app.route("/api/motos", methods=["POST"])
def crear_moto():
    body = request.get_json() or {}
    nombre = str(body.get("nombre", "")).strip()
    marca = str(body.get("marca", "")).strip()
    modelo = str(body.get("modelo", "")).strip()
    cilindraje = str(body.get("cilindraje", "")).strip()
    detalle = str(body.get("detalle", "Sin observaciones")).strip()
    foto = str(body.get("foto", "")).strip()

    if not nombre or not marca or not modelo or not cilindraje:
        return jsonify({"error": "Nombre, marca, modelo y cilindraje son obligatorios"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO motos (nombre, marca, modelo, cilindraje, detalle, foto)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (nombre, marca, modelo, cilindraje, detalle, foto))
    conn.commit()
    nuevo_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"id": nuevo_id, "nombre": nombre}), 201

@app.route("/api/motos/<int:moto_id>", methods=["PUT"])
def actualizar_moto(moto_id):
    body = request.get_json() or {}
    nombre = str(body.get("nombre", "")).strip()
    marca = str(body.get("marca", "")).strip()
    modelo = str(body.get("modelo", "")).strip()
    cilindraje = str(body.get("cilindraje", "")).strip()
    detalle = str(body.get("detalle", "Sin observaciones")).strip()
    foto = body.get("foto", None)

    if not nombre or not marca or not modelo or not cilindraje:
        return jsonify({"error": "Nombre, marca, modelo y cilindraje son obligatorios"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    if foto is not None and foto != "":
        cursor.execute("""
            UPDATE motos
            SET nombre=%s, marca=%s, modelo=%s, cilindraje=%s, detalle=%s, foto=%s
            WHERE id=%s
        """, (nombre, marca, modelo, cilindraje, detalle, foto, moto_id))
    else:
        cursor.execute("""
            UPDATE motos
            SET nombre=%s, marca=%s, modelo=%s, cilindraje=%s, detalle=%s
            WHERE id=%s
        """, (nombre, marca, modelo, cilindraje, detalle, moto_id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"actualizado": moto_id})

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