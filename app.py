from flask import Flask, render_template, request, jsonify
import sqlite3
import json
from datetime import datetime

app = Flask(__name__)
DATABASE = 'objetivos.db'

# ==================== CONFIGURACIÓN DE BASE DE DATOS ====================

def init_db():
    """Inicializa la base de datos y crea la tabla si no existe"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS objetivos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            categoria TEXT NOT NULL,
            objetivo TEXT NOT NULL,
            metaQ1 TEXT,
            metaQ2 TEXT,
            metaQ3 TEXT,
            metaQ4 TEXT,
            responsable TEXT,
            progreso INTEGER DEFAULT 0,
            estado TEXT DEFAULT 'verde',
            fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            fecha_actualizacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✓ Base de datos inicializada")

# ==================== FUNCIONES DE BASE DE DATOS ====================

def get_db_connection():
    """Obtiene una conexión a la base de datos"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row  # Permite acceder a las columnas por nombre
    return conn

def obtener_todos_objetivos():
    """Obtiene todos los objetivos de la base de datos"""
    conn = get_db_connection()
    objetivos = conn.execute('SELECT * FROM objetivos ORDER BY id').fetchall()
    conn.close()
    
    # Convertir a lista de diccionarios
    return [dict(obj) for obj in objetivos]

def crear_objetivo(datos):
    """Crea un nuevo objetivo en la base de datos"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO objetivos (categoria, objetivo, metaQ1, metaQ2, metaQ3, metaQ4, responsable, progreso, estado)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        datos['categoria'],
        datos['objetivo'],
        datos.get('metaQ1', ''),
        datos.get('metaQ2', ''),
        datos.get('metaQ3', ''),
        datos.get('metaQ4', ''),
        datos.get('responsable', 'Ambos'),
        datos.get('progreso', 0),
        datos.get('estado', 'verde')
    ))
    
    conn.commit()
    objetivo_id = cursor.lastrowid
    conn.close()
    
    return objetivo_id

def actualizar_objetivo(objetivo_id, datos):
    """Actualiza un objetivo existente"""
    conn = get_db_connection()
    
    # Construir la consulta dinámicamente según los campos que se envíen
    campos = []
    valores = []
    
    for campo in ['categoria', 'objetivo', 'metaQ1', 'metaQ2', 'metaQ3', 'metaQ4', 'responsable', 'progreso', 'estado']:
        if campo in datos:
            campos.append(f"{campo} = ?")
            valores.append(datos[campo])
    
    # Agregar fecha de actualización
    campos.append("fecha_actualizacion = CURRENT_TIMESTAMP")
    valores.append(objetivo_id)
    
    query = f"UPDATE objetivos SET {', '.join(campos)} WHERE id = ?"
    
    conn.execute(query, valores)
    conn.commit()
    conn.close()

def eliminar_objetivo(objetivo_id):
    """Elimina un objetivo de la base de datos"""
    conn = get_db_connection()
    conn.execute('DELETE FROM objetivos WHERE id = ?', (objetivo_id,))
    conn.commit()
    conn.close()

# ==================== RUTAS DE LA APLICACIÓN ====================

@app.route('/')
def index():
    """Página principal"""
    return render_template('index.html')

@app.route('/api/objetivos', methods=['GET'])
def get_objetivos():
    """Obtiene todos los objetivos"""
    try:
        objetivos = obtener_todos_objetivos()
        return jsonify({
            'success': True,
            'data': objetivos
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/objetivos', methods=['POST'])
def add_objetivo():
    """Agrega un nuevo objetivo"""
    try:
        datos = request.json
        objetivo_id = crear_objetivo(datos)
        
        return jsonify({
            'success': True,
            'id': objetivo_id,
            'message': 'Objetivo creado exitosamente'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/objetivos/<int:objetivo_id>', methods=['PUT'])
def update_objetivo(objetivo_id):
    """Actualiza un objetivo existente"""
    try:
        datos = request.json
        actualizar_objetivo(objetivo_id, datos)
        
        return jsonify({
            'success': True,
            'message': 'Objetivo actualizado exitosamente'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/objetivos/<int:objetivo_id>', methods=['DELETE'])
def delete_objetivo(objetivo_id):
    """Elimina un objetivo"""
    try:
        eliminar_objetivo(objetivo_id)
        
        return jsonify({
            'success': True,
            'message': 'Objetivo eliminado exitosamente'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/estadisticas', methods=['GET'])
def get_estadisticas():
    """Obtiene estadísticas de los objetivos"""
    try:
        conn = get_db_connection()
        
        total = conn.execute('SELECT COUNT(*) as count FROM objetivos').fetchone()['count']
        en_camino = conn.execute("SELECT COUNT(*) as count FROM objetivos WHERE estado = 'verde'").fetchone()['count']
        atencion = conn.execute("SELECT COUNT(*) as count FROM objetivos WHERE estado = 'amarillo'").fetchone()['count']
        urgente = conn.execute("SELECT COUNT(*) as count FROM objetivos WHERE estado = 'rojo'").fetchone()['count']
        
        promedio = 0
        if total > 0:
            promedio_result = conn.execute('SELECT AVG(progreso) as promedio FROM objetivos').fetchone()
            promedio = round(promedio_result['promedio']) if promedio_result['promedio'] else 0
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': {
                'total': total,
                'enCamino': en_camino,
                'atencion': atencion,
                'urgente': urgente,
                'promedioProgreso': promedio
            }
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ==================== INICIAR APLICACIÓN ====================

if __name__ == '__main__':
    init_db()
    print("=" * 50)
    print("🚀 Servidor iniciado")
    print("📱 Abre en tu navegador: http://localhost:5000")
    print("💾 Base de datos: objetivos.db")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)