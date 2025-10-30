from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from pathlib import Path

app = Flask(__name__)
DB_PATH = Path("notas.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS notas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                contenido TEXT NOT NULL
            )
        """)
        conn.commit()

init_db()

@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html')

@app.route('/crear_nota', methods=['GET', 'POST'])
def crear_nota():
    if request.method == 'POST':
        titulo = request.form['titulo']
        contenido = request.form['contenido']
        with get_conn() as conn:
            conn.execute("INSERT INTO notas (titulo, contenido) VALUES (?, ?)", (titulo, contenido))
            conn.commit()
        return redirect(url_for('listar_notas'))
    return render_template('crear_nota.html')

@app.route('/listar_notas')
def listar_notas():
    with get_conn() as conn:
        notas = conn.execute("SELECT * FROM notas ORDER BY id DESC").fetchall()
    return render_template('listar_notas.html', notas=notas)

@app.route('/modificar/<int:id>', methods=['GET', 'POST'])
def modificar_nota(id):
    with get_conn() as conn:
        nota = conn.execute("SELECT * FROM notas WHERE id = ?", (id,)).fetchone()
        if request.method == 'POST':
            nuevo_titulo = request.form['titulo']
            nuevo_contenido = request.form['contenido']
            conn.execute("UPDATE notas SET titulo=?, contenido=? WHERE id=?", (nuevo_titulo, nuevo_contenido, id))
            conn.commit()
            return redirect(url_for('listar_notas'))
    return render_template('modificar_nota.html', nota=nota)

@app.route('/eliminar/<int:id>')
def eliminar_nota(id):
    with get_conn() as conn:
        conn.execute("DELETE FROM notas WHERE id=?", (id,))
        conn.commit()
    return redirect(url_for('listar_notas'))

if __name__ == '__main__':
    app.run(debug=True)
