"""
Importación puntual de datos rescatados del Project de claude.ai
(documento coffee_project_context de mayo 2026) que nunca se sembraron
en la app. Es aditivo: solo hace INSERT de cafés que no existen y UPDATE
de varietal/gramaje en cafés que ya existen. No borra ni toca sesiones.
Seguro de correr más de una vez — cada INSERT verifica que el nombre no
exista todavía antes de insertar.

Uso: colocar en el mismo directorio que coffeelab.db y correr:
    python3 import_extra.py
"""
import sqlite3, os

DB = os.path.join(os.path.dirname(__file__), 'coffeelab.db')


def run():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row

    # ── Cafés terminados que faltaban (Mutante y otros tostadores) ─────────
    nuevos = [
        # (nombre, roaster, pais_origen, proceso, notas_adicionales)
        ('Tropical Weather',                                    'Onyx',       'Etiopía',       'Washed + Natural',             'Método recomendado: V60, UFO'),
        ('Alo',                                                 'La Cabra',   'Etiopía',       'Washed',                       'Método recomendado: V60, Chemex'),
        ('Hendra Maulizar',                                     'Onyx',       'Indonesia',     'Anaerobic natural',            'Método recomendado: Aeropress, UFO'),
        ('Estrellas de Cajamarca',                              'Rogue Wave', 'Perú',          'Washed',                       'Método recomendado: V60, UFO'),
        ('Latin Geisha (Washed)',                                'Mutante',    'Veracruz, MX',  'Washed',                       'Método recomendado: V60'),
        ('Latin Geisha (Natural)',                               'Mutante',    'Veracruz, MX',  'Natural',                      'Método recomendado: V60, Aeropress'),
        ('Runner Buddy',                                        'Mutante',    None,            None,                           None),
        ('Macro Data',                                          'Mutante',    None,            None,                           None),
        ('Sueño Lúcido',                                        'Mutante',    'Veracruz-Chiapas, MX', 'Natural',               'Método recomendado: UFO, French Press'),
        ('Reto Burundis',                                       'Mutante',    None,            None,                           None),
        ('Latin Disco',                                         'Mutante',    None,            None,                           None),
        ('Rompe Tormenta',                                      'Mutante',    'Puebla-Veracruz, MX',  'Natural',              'Método recomendado: UFO, French Press'),
        ('Ghost Runner',                                        'Mutante',    'Oaxaca-Chiapas, MX',   'Lavado',               'Método recomendado: V60, UFO'),
        ('Larry la Langosta',                                   'Mutante',    'Veracruz, MX',  'Semi lavado doble fermentación', 'Método recomendado: V60, UFO'),
        ('Black Cherry Soda',                                   'Mutante',    'Veracruz, MX',  'Semi lavado doble',            'Método recomendado: V60, UFO'),
        ('Ninja Metal',                                         'Mutante',    'Puebla, MX',    'Natural',                      'Método recomendado: V60, Aeropress'),
        ('Diva Virtual',                                        'Mutante',    'Oaxaca, MX',    'Natural',                      'Método recomendado: UFO, Aeropress'),
        ('Amigo Infiel',                                        'Mutante',    'Oaxaca, MX',    'Natural',                      'Método recomendado: UFO, French Press'),
        ('Señor Obscuro',                                       'Mutante',    'Chiapas-Oaxaca, MX', 'Natural',                'Método recomendado: UFO, Aeropress'),
        ('Peggy Mystery',                                       'Mutante',    'Puebla-Oaxaca, MX', 'Natural',                 'Método recomendado: UFO, French Press'),
        ('Barbie Barista',                                      'Mutante',    'Veracruz, MX',  'Honey',                        'Método recomendado: UFO, French Press'),
        ('Ternurin y el ataque de las chicas cocodrilo',        'Mutante',    'Puebla-Nayarit, MX', 'Natural',                'Método recomendado: UFO, French Press'),
        ('Perros Salvajes',                                     'Mutante',    'Puebla, MX',    'Natural hyper fermentado',     'Método recomendado: UFO, French Press'),
        ('Long Miles Lunar Station',                            'Onyx',       'Uganda',        'Natural',                      'Método recomendado: UFO, French Press'),
        ('Chinese New Year Red Dragon',                         'Tanat',      'Yunnan, China',  'Anaerobic natural',           'Método recomendado: V60, Aeropress'),
    ]
    insertados = 0
    for nombre, roaster, pais, proceso, notas in nuevos:
        existe = con.execute('SELECT 1 FROM cafes WHERE nombre=?', (nombre,)).fetchone()
        if existe:
            continue
        con.execute(
            'INSERT INTO cafes (nombre,roaster,pais_origen,proceso,notas_adicionales,estado) VALUES (?,?,?,?,?,?)',
            (nombre, roaster, pais, proceso, notas, 'terminado')
        )
        insertados += 1
    print(f'  ✓ {insertados} cafés nuevos insertados (de {len(nuevos)} candidatos)')

    # ── Enriquecer cafés existentes con varietal / gramaje ──────────────────
    enriquecer = [
        # (nombre exacto en DB, varietal, gramaje en g)
        ('Javier Salas El Renacer',        'Gesha',                          150),
        ('Mutana',                          'Bourbon',                        250),
        ('Dabid Berrio La Casita',          'Chiroso',                        250),
        ('Lovely Day',                      None,                             250),
        ('Ninga',                           'Red Bourbon',                    250),
        ('Las Margaritas',                  'H3',                             250),
        ('El Oasis Fernando Bocanegra',     'Gesha',                          125),
        ('El Burro Lot F',                  'Gesha',                          100),
        ('Echemo',                          'Ethiopian Heirloom',             250),
        ('Sumava',                          'SL28 Typica',                    250),
        ('Habtamu Fekadu Aga Landrace',     'Landrace (kurume, dega)',        227),
        ('Melese Wolde Anaerobic Natural',  'Landrace (74158)',               227),
        ('Yunyun Nannan',                   'Catimor',                        200),
        ('Daniel Tunsisa',                  'Heirloom',                       225),
        ('Sidra Prime',                     None,                             250),
        ('Las Perlitas Lot 7',              'Pink Bourbon, Caturra & Gesha',  250),
        ('Elida Estate Catuai',             None,                             240),
    ]
    actualizados = 0
    for nombre, varietal, gramaje in enriquecer:
        row = con.execute('SELECT id, varietal, gramaje FROM cafes WHERE nombre=?', (nombre,)).fetchone()
        if not row:
            print(f'  ⚠ no encontrado, se omite: {nombre}')
            continue
        nuevo_varietal = varietal if varietal else row['varietal']
        nuevo_gramaje = gramaje if gramaje else row['gramaje']
        con.execute('UPDATE cafes SET varietal=?, gramaje=? WHERE id=?', (nuevo_varietal, nuevo_gramaje, row['id']))
        actualizados += 1
    print(f'  ✓ {actualizados} cafés actualizados con varietal/gramaje')

    con.commit()
    con.close()
    print('\nImportación completada.')


if __name__ == '__main__':
    run()
