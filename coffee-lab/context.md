# Coffee Lab — Contexto del Proyecto

## Qué es
App web para gestionar una colección de cafés de especialidad.
Construida con Python/Flask + SQLite + HTML/CSS. Tema oscuro café.
**En producción desde 2026-08-03:** https://dianixlt.pythonanywhere.com — ver `HANDOFF.md`
para el flujo de deploy completo y decisiones de producción.

## Cómo correrla en local
```bash
cd ~/Proyectos/experimentos/mi-primer-proyecto/coffee-lab
python3 app.py
# → http://localhost:5000
```
También hay un acceso directo en el Desktop: **Coffee Lab.app** (doble clic).

## Stack
- **Backend:** Python 3 + Flask
- **Base de datos:** SQLite (`coffeelab.db` — se crea automático, no está en el repo)
- **Frontend:** HTML/CSS/JS vanilla (sin frameworks)
- **Tema:** Dark warm coffee (#0f0c09 base, #c87540 accent)

## Estructura de archivos
```
coffee-lab/
├── app.py                  ← servidor Flask + todas las rutas CRUD
├── seed.py                 ← carga datos del coffee_project_context.md a la DB
├── coffee_project_context.md  ← documento maestro de cafés, recetas y equipo
├── .gitignore
├── static/
│   ├── style.css           ← tema completo: sidebar, cards, badges, tabla
│   └── script.js           ← toggle formulario agregar/cancelar, toggle "Otro" proceso
└── templates/
    ├── base.html           ← sidebar nav + flash messages
    ├── cafes.html          ← colección de cafés (cards)
    ├── equipo.html         ← inventario brewers/grinders
    ├── sesiones.html       ← "Recetas y Sesiones" — log unificado de preparaciones (tabla)
    ├── learning.html       ← 10 recursos curados con links externos
    ├── edit_cafe.html
    ├── edit_equipo.html
    └── edit_sesion.html
```
Nota: `recetas.html` / `edit_receta.html` existieron hasta 2026-08-07; la sección Recetas se
fusionó con Sesiones porque duplicaba los mismos campos (dosis/agua/temp/tiempo).

## Base de datos — tablas
| Tabla | Campos clave |
|---|---|
| `cafes` | nombre, roaster, pais_origen, proceso, varietal, gramaje, perfil_taza, notas_adicionales, fecha_tostado, estado (en_stock/terminado), puntuacion |
| `equipo` | nombre, marca, tipo (brewer/grinder/otro), fecha_adquisicion, notas |
| `sesiones` | cafe_id (FK), metodo, fecha, dosis_cafe, agua_ml, temperatura, tiempo_total, es_receta_afinada, notas, puntuacion |

No existe tabla `recetas` — se fusionó en `sesiones` el 2026-08-07 (columna `es_receta_afinada`
distingue una receta de referencia de una sesión normal; hay un filtro en la UI para verlas solo
a ellas).

## Datos actuales (producción, tras seed.py + import puntual de agosto 2026)
- **59 cafés** — abiertos, por abrir y terminados con proceso, varietal, gramaje y puntuación
- **11 equipos** — V60 Mugen, Chemex, UFO, Aeropress, Epeios Essence, etc.
- **~38 sesiones** — recipe log mayo–junio 2026 + las 5 recetas afinadas de referencia (Elida
  ASD maestra ★5, Ayla Bombe, Sadayana + 2 plantillas), ahora todas en la misma tabla

`python3 seed.py` reconstruye la base solo con los 34 cafés / 5 recetas / 32 sesiones originales
del `coffee_project_context.md` — los 25 cafés extra (colección Mutante, etc.) se agregaron por
fuera del seed con un script puntual ya eliminado del repo; si necesitas reconstruir eso, ver el
memory de esta sesión o `coffee_project_context (1).md` guardado en el Project de claude.ai.

## Métodos disponibles en formularios
V60 · Switch · Chemex · AeroPress · UFO-V2

## Repos en GitHub
- `mi-primer-proyecto` (este repo local, monorepo) → remoto en GitHub: **https://github.com/dianixlt/coffee_lab**
  (el nombre del repo remoto no coincide con la carpeta local; así quedó desde el deploy del
  2026-08-03). También contiene un proyecto viejo sin relación (`dashboard.py`, `hola.py`,
  `ventas.csv`) como hermano de `coffee-lab/`.
- En PythonAnywhere, `~/coffee_lab` es un clon de ese mismo repo — la app real vive un nivel
  más adentro, en `~/coffee_lab/coffee-lab/`. Ver "⚠️ Estructura de carpetas" en `HANDOFF.md`
  antes de correr cualquier script suelto ahí.

## Pendiente
- [x] ~~Deployment~~ — en producción desde 2026-08-03 en PythonAnywhere, ver `HANDOFF.md`
- [ ] Sesiones/Recetas: aunque ya tienen dosis/agua/temp/tiempo estructurados, sigue faltando
  un campo de molienda (dial Epeios) — hoy vive embebido en las notas de texto libre
- [ ] Sección de learning: verificar URLs de Onyx Coffee Lab y Scott Rao (pueden haber cambiado),
  ver ideas de expansión en `HANDOFF.md`

## SSH configurada
Llave SSH activa para GitHub: `SHA256:EMOFi0nyx/E81hD2mxIPLEjvprkGCBMpQb8J4siunMs`
Remote configurado como SSH en ambos repos.
