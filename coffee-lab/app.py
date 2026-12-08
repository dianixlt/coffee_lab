from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'coffeelab-dev-only')
DB = os.path.join(os.path.dirname(__file__), 'coffeelab.db')


def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    con = db()
    con.executescript("""
        CREATE TABLE IF NOT EXISTS cafes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            roaster TEXT,
            pais_origen TEXT,
            proceso TEXT,
            varietal TEXT,
            gramaje REAL,
            perfil_taza TEXT,
            notas_adicionales TEXT,
            fecha_tostado TEXT,
            estado TEXT DEFAULT 'en_stock',
            puntuacion REAL,
            nivel_tostado TEXT,
            gramos_restantes REAL
        );
        CREATE TABLE IF NOT EXISTS equipo (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            marca TEXT,
            tipo TEXT,
            fecha_adquisicion TEXT,
            notas TEXT
        );
        CREATE TABLE IF NOT EXISTS sesiones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cafe_id INTEGER,
            metodo TEXT,
            fecha TEXT,
            dosis_cafe REAL,
            agua_ml INTEGER,
            temperatura INTEGER,
            tiempo_total TEXT,
            es_receta_afinada INTEGER DEFAULT 0,
            notas TEXT,
            puntuacion REAL,
            tipo TEXT,
            ratio TEXT,
            molino TEXT,
            molienda TEXT,
            bloom TEXT,
            vertido TEXT,
            FOREIGN KEY (cafe_id) REFERENCES cafes(id)
        );
    """)
    # Migración: agrega/renombra columnas en bases de datos ya existentes
    # (CREATE TABLE IF NOT EXISTS no altera tablas que ya existen).
    for stmt in (
        'ALTER TABLE cafes ADD COLUMN varietal TEXT',
        'ALTER TABLE cafes ADD COLUMN gramaje REAL',
        'ALTER TABLE cafes ADD COLUMN notas_adicionales TEXT',
        'ALTER TABLE cafes RENAME COLUMN fecha_compra TO fecha_tostado',
        'ALTER TABLE cafes ADD COLUMN nivel_tostado TEXT',
        'ALTER TABLE cafes ADD COLUMN gramos_restantes REAL',
        'ALTER TABLE sesiones ADD COLUMN dosis_cafe REAL',
        'ALTER TABLE sesiones ADD COLUMN agua_ml INTEGER',
        'ALTER TABLE sesiones ADD COLUMN temperatura INTEGER',
        'ALTER TABLE sesiones ADD COLUMN tiempo_total TEXT',
        'ALTER TABLE sesiones ADD COLUMN es_receta_afinada INTEGER DEFAULT 0',
        'ALTER TABLE sesiones ADD COLUMN tipo TEXT',
        'ALTER TABLE sesiones ADD COLUMN ratio TEXT',
        'ALTER TABLE sesiones ADD COLUMN molino TEXT',
        'ALTER TABLE sesiones ADD COLUMN molienda TEXT',
        'ALTER TABLE sesiones ADD COLUMN bloom TEXT',
        'ALTER TABLE sesiones ADD COLUMN vertido TEXT',
    ):
        try:
            con.execute(stmt)
        except sqlite3.OperationalError:
            pass
    # Fusión Recetas → Sesiones: la sección "Recetas" se elimina porque
    # duplicaba estos mismos campos. Sus filas pasan a sesiones marcadas
    # como receta afinada (sin fecha propia). Se ejecuta una sola vez: tras
    # migrar, se elimina la tabla recetas, así que en runs futuros el SELECT
    # falla con OperationalError y el bloque no hace nada.
    try:
        con.execute("""
            INSERT INTO sesiones (cafe_id,metodo,dosis_cafe,agua_ml,temperatura,tiempo_total,notas,es_receta_afinada)
            SELECT cafe_id,metodo,dosis_cafe,agua_ml,temperatura,tiempo_total,notas,1 FROM recetas
        """)
        con.execute('DROP TABLE recetas')
    except sqlite3.OperationalError:
        pass
    con.commit()
    con.close()


def resolve_proceso(form):
    """El select de proceso incluye una opción 'otro' que revela un campo de
    texto libre; si se eligió, usamos ese texto como el proceso real."""
    proceso = form.get('proceso', '')
    if proceso == 'otro':
        return form.get('proceso_otro', '').strip() or 'otro'
    return proceso


# ── INDEX ──────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return redirect(url_for('cafes'))


# ── CAFES ──────────────────────────────────────────────────────────────────
@app.route('/cafes')
def cafes():
    con = db()
    rows = con.execute('SELECT * FROM cafes ORDER BY id DESC').fetchall()
    con.close()
    return render_template('cafes.html', cafes=rows, active='cafes')


@app.route('/cafes/add', methods=['POST'])
def add_cafe():
    con = db()
    con.execute(
        'INSERT INTO cafes (nombre,roaster,pais_origen,proceso,varietal,gramaje,perfil_taza,notas_adicionales,fecha_tostado,estado,puntuacion,nivel_tostado,gramos_restantes) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
        (request.form['nombre'], request.form['roaster'], request.form['pais_origen'],
         resolve_proceso(request.form), request.form.get('varietal', ''),
         request.form['gramaje'] or None,
         request.form['perfil_taza'], request.form.get('notas_adicionales', ''),
         request.form['fecha_tostado'],
         request.form['estado'], request.form['puntuacion'] or None,
         request.form.get('nivel_tostado', ''), request.form.get('gramos_restantes') or None)
    )
    con.commit(); con.close()
    flash('Café agregado.', 'success')
    return redirect(url_for('cafes'))


@app.route('/cafes/edit/<int:id>', methods=['GET', 'POST'])
def edit_cafe(id):
    con = db()
    if request.method == 'POST':
        con.execute(
            'UPDATE cafes SET nombre=?,roaster=?,pais_origen=?,proceso=?,varietal=?,gramaje=?,perfil_taza=?,notas_adicionales=?,fecha_tostado=?,estado=?,puntuacion=?,nivel_tostado=?,gramos_restantes=? WHERE id=?',
            (request.form['nombre'], request.form['roaster'], request.form['pais_origen'],
             resolve_proceso(request.form), request.form.get('varietal', ''),
             request.form['gramaje'] or None,
             request.form['perfil_taza'], request.form.get('notas_adicionales', ''),
             request.form['fecha_tostado'],
             request.form['estado'], request.form['puntuacion'] or None,
             request.form.get('nivel_tostado', ''), request.form.get('gramos_restantes') or None, id)
        )
        con.commit(); con.close()
        flash('Café actualizado.', 'success')
        return redirect(url_for('cafes'))
    cafe = con.execute('SELECT * FROM cafes WHERE id=?', (id,)).fetchone()
    con.close()
    return render_template('edit_cafe.html', cafe=cafe, active='cafes')


@app.route('/cafes/delete/<int:id>', methods=['POST'])
def delete_cafe(id):
    con = db()
    con.execute('DELETE FROM cafes WHERE id=?', (id,))
    con.commit(); con.close()
    flash('Café eliminado.', 'info')
    return redirect(url_for('cafes'))


# ── EQUIPO ─────────────────────────────────────────────────────────────────
@app.route('/equipo')
def equipo():
    con = db()
    rows = con.execute('SELECT * FROM equipo ORDER BY tipo, nombre').fetchall()
    con.close()
    return render_template('equipo.html', equipo=rows, active='equipo')


@app.route('/equipo/add', methods=['POST'])
def add_equipo():
    con = db()
    con.execute(
        'INSERT INTO equipo (nombre,marca,tipo,fecha_adquisicion,notas) VALUES (?,?,?,?,?)',
        (request.form['nombre'], request.form['marca'], request.form['tipo'],
         request.form['fecha_adquisicion'], request.form['notas'])
    )
    con.commit(); con.close()
    flash('Equipo agregado.', 'success')
    return redirect(url_for('equipo'))


@app.route('/equipo/edit/<int:id>', methods=['GET', 'POST'])
def edit_equipo(id):
    con = db()
    if request.method == 'POST':
        con.execute(
            'UPDATE equipo SET nombre=?,marca=?,tipo=?,fecha_adquisicion=?,notas=? WHERE id=?',
            (request.form['nombre'], request.form['marca'], request.form['tipo'],
             request.form['fecha_adquisicion'], request.form['notas'], id)
        )
        con.commit(); con.close()
        flash('Equipo actualizado.', 'success')
        return redirect(url_for('equipo'))
    item = con.execute('SELECT * FROM equipo WHERE id=?', (id,)).fetchone()
    con.close()
    return render_template('edit_equipo.html', item=item, active='equipo')


@app.route('/equipo/delete/<int:id>', methods=['POST'])
def delete_equipo(id):
    con = db()
    con.execute('DELETE FROM equipo WHERE id=?', (id,))
    con.commit(); con.close()
    flash('Equipo eliminado.', 'info')
    return redirect(url_for('equipo'))


# ── SESIONES (incluye recetas afinadas) ───────────────────────────────────
@app.route('/sesiones')
def sesiones():
    con = db()
    solo_afinadas = request.args.get('afinadas') == '1'
    query = 'SELECT s.*, c.nombre as cafe_nombre FROM sesiones s LEFT JOIN cafes c ON s.cafe_id=c.id'
    if solo_afinadas:
        query += ' WHERE s.es_receta_afinada=1'
    query += ' ORDER BY s.fecha DESC, s.id DESC'
    rows = con.execute(query).fetchall()
    cafes_list = con.execute('SELECT id, nombre FROM cafes ORDER BY nombre').fetchall()
    con.close()
    return render_template('sesiones.html', sesiones=rows, cafes=cafes_list, active='sesiones', solo_afinadas=solo_afinadas)


@app.route('/sesiones/add', methods=['POST'])
def add_sesion():
    con = db()
    con.execute(
        'INSERT INTO sesiones (cafe_id,metodo,fecha,dosis_cafe,agua_ml,temperatura,tiempo_total,es_receta_afinada,notas,puntuacion,tipo,ratio,molino,molienda,bloom,vertido) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
        (request.form['cafe_id'] or None, request.form['metodo'], request.form['fecha'],
         request.form['dosis_cafe'] or None, request.form['agua_ml'] or None,
         request.form['temperatura'] or None, request.form['tiempo_total'],
         1 if request.form.get('es_receta_afinada') else 0,
         request.form['notas'], request.form['puntuacion'] or None,
         request.form.get('tipo', ''), request.form.get('ratio', ''),
         request.form.get('molino', ''), request.form.get('molienda', ''),
         request.form.get('bloom', ''), request.form.get('vertido', ''))
    )
    con.commit(); con.close()
    flash('Sesión registrada.', 'success')
    return redirect(url_for('sesiones'))


@app.route('/sesiones/edit/<int:id>', methods=['GET', 'POST'])
def edit_sesion(id):
    con = db()
    if request.method == 'POST':
        con.execute(
            'UPDATE sesiones SET cafe_id=?,metodo=?,fecha=?,dosis_cafe=?,agua_ml=?,temperatura=?,tiempo_total=?,es_receta_afinada=?,notas=?,puntuacion=?,tipo=?,ratio=?,molino=?,molienda=?,bloom=?,vertido=? WHERE id=?',
            (request.form['cafe_id'] or None, request.form['metodo'], request.form['fecha'],
             request.form['dosis_cafe'] or None, request.form['agua_ml'] or None,
             request.form['temperatura'] or None, request.form['tiempo_total'],
             1 if request.form.get('es_receta_afinada') else 0,
             request.form['notas'], request.form['puntuacion'] or None,
             request.form.get('tipo', ''), request.form.get('ratio', ''),
             request.form.get('molino', ''), request.form.get('molienda', ''),
             request.form.get('bloom', ''), request.form.get('vertido', ''), id)
        )
        con.commit(); con.close()
        flash('Sesión actualizada.', 'success')
        return redirect(url_for('sesiones'))
    sesion = con.execute('SELECT * FROM sesiones WHERE id=?', (id,)).fetchone()
    cafes_list = con.execute('SELECT id, nombre FROM cafes ORDER BY nombre').fetchall()
    con.close()
    return render_template('edit_sesion.html', sesion=sesion, cafes=cafes_list, active='sesiones')


@app.route('/sesiones/delete/<int:id>', methods=['POST'])
def delete_sesion(id):
    con = db()
    con.execute('DELETE FROM sesiones WHERE id=?', (id,))
    con.commit(); con.close()
    flash('Sesión eliminada.', 'info')
    return redirect(url_for('sesiones'))


# ── LEARNING ───────────────────────────────────────────────────────────────
@app.route('/learning')
def learning():
    return render_template('learning.html', active='learning')


# La base de datos se inicializa también al importar (necesario para
# servidores WSGI como gunicorn/PythonAnywhere, que no ejecutan __main__)
init_db()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
