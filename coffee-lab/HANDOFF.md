# Coffee Lab — Handoff de Desarrollo

## Estado actual
App en producción en **https://dianixlt.pythonanywhere.com**
Repo GitHub: **https://github.com/dianixlt/coffee_lab**
Cuenta PythonAnywhere: `dianixlt` (email: dianixlt@gmail.com)

---

## Stack
- **Backend:** Python 3.10 + Flask 3.1
- **DB:** SQLite (`coffeelab.db`) — vive en PythonAnywhere, no está en el repo
- **Frontend:** HTML/CSS/JS vanilla, tema dark warm coffee
- **Servidor producción:** WSGI de PythonAnywhere (sin gunicorn instalado — no necesario en PA)

---

## Flujo de trabajo: cambiar algo y verlo en producción

```
1. Edita el código en tu Mac (con Claude o a mano)
2. git add + git commit + git push  (desde ~/Proyectos/experimentos/mi-primer-proyecto)
3. En PythonAnywhere > consola Bash:
       cd ~/coffee_lab && git pull
4. PythonAnywhere > pestaña Web > botón verde Reload
5. Listo — cambio visible en dianixlt.pythonanywhere.com
```

---

## Estructura relevante

```
coffee-lab/
├── app.py               ← rutas Flask + lógica CRUD + init_db()
├── seed.py              ← carga datos iniciales a la DB desde coffee_project_context.md
├── requirements.txt     ← solo flask>=3.1
├── templates/
│   ├── base.html        ← sidebar + nav + flash messages
│   ├── learning.html    ← 10 resource cards estáticas (próximo desarrollo)
│   ├── cafes.html
│   ├── recetas.html
│   ├── equipo.html
│   └── sesiones.html
└── static/
    ├── style.css
    └── script.js
```

---

## Decisiones de producción (para no repetir investigación)

- `init_db()` se llama al importar el módulo (fuera de `__main__`) — necesario porque el servidor
  WSGI de PA no ejecuta el bloque `__main__`. La primera vez se ejecutó manualmente en consola PA.
- `SECRET_KEY` se lee de variable de entorno `os.environ.get('SECRET_KEY', 'coffeelab-dev-only')`.
  La clave real está seteada en el archivo WSGI de PythonAnywhere.
- `coffeelab.db` excluida del repo (`.gitignore`). Los datos solo viven en PA.
- `requirements.txt` no se instaló vía pip desde el archivo; Flask se instaló directo con
  `pip install --user flask` — funciona igual.

---

## Pendiente: enriquecer la sección Learning

**Estado actual:** 10 resource cards estáticas hardcodeadas en `learning.html`.
Cada card tiene: tipo, título con link, autor, descripción, tags.

**Ideas para el siguiente sprint:**
- Agregar más recursos (ver sección de aprendizajes en `coffee_project_context.md`)
- Agrupar recursos por categoría: Técnica · Extracción · Catación · Ciencia · Equipo
- Agregar campo "mis notas personales" debajo de la descripción (texto curado, no dinámico)
- Agregar un badge "recomendado" o "favorito" en las cards más útiles
- Sección "Vocabulario" con términos clave de catación (washed, honey, anaerobic, TDS, yield, etc.)
- Links verificados: revisar URLs de Onyx Coffee Lab y Scott Rao — pueden haber cambiado

**Nota técnica:** la sección learning no tiene rutas en `app.py` (es solo un render_template sin
lógica). Si se agrega contenido dinámico (notas personales editables, por ejemplo), habría que
agregar tablas a la DB y rutas CRUD.

---

## Changelog

| Fecha | Qué se hizo |
|---|---|
| 2026-06-28 | App creada: Flask + SQLite, CRUD para cafés/recetas/equipo/sesiones, tema dark coffee |
| 2026-06-28 | Seed data cargado: 34 cafés, 11 equipos, 5 recetas, 32 sesiones |
| 2026-08-03 | Deploy a PythonAnywhere (plan Beginner gratuito) |
| 2026-08-03 | Preparación producción: SECRET_KEY por env var, init_db() al importar, requirements.txt |
| 2026-08-03 | Push a GitHub del commit de producción |
