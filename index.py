import json
from urllib.parse import parse_qs

def load_json(filename):
    try:
        with open(f'/var/www/html/{filename}', 'r', encoding='utf-8') as f:
            content = f.read()
            if 'const ' in content:
                content = content.split(' = ', 1)[1].rstrip(';')
            return json.loads(content)
    except Exception as e:
        print(f"Error: {e}", flush=True)
        return {}

def application(environ, start_response):
    query_string = environ.get('QUERY_STRING', '')
    params = parse_qs(query_string)

    ci = params.get('ci', [None])[0]
    lang = params.get('lang', ['ES'])[0].upper()

    if lang not in ['ES', 'EN', 'PT']:
        lang = 'ES'

    config = load_json(f'conf/config{lang}.json')

    if ci:
        return handle_profile(environ, start_response, ci, lang, config)
    else:
        return handle_index(environ, start_response, lang, config)

def handle_index(environ, start_response, lang, config):
    perfiles = load_json('datos/index.json')

    if not perfiles:
        status = '500 Internal Server Error'
        response = b'<h1>Error</h1>'
        response_headers = [('Content-Type', 'text/html; charset=utf-8')]
        start_response(status, response_headers)
        return [response]

    sitio = config.get('sitio', ['ATI', '[UCV]', '2025-2'])
    saludo = config.get('saludo', 'Hola')
    primer_estudiante = perfiles[0]['nombre'] if perfiles else 'Usuario'

    estudiantes_html = ''
    for p in perfiles:
        estudiantes_html += f'''        <li class="alumno-card" data-ci="{p['ci']}">
            <img src="/{p['imagen']}" alt="{p['nombre']}">
            <div class="nombre">{p['nombre']}</div>
        </li>
'''

    html = f'''<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1" />
    <link rel="icon" href="https://www.ciens.ucv.ve/wp-content/uploads/2025/07/cropped-logonuevo-32x32.png" sizes="32x32">
    <link rel="icon" href="https://www.ciens.ucv.ve/wp-content/uploads/2025/07/cropped-logonuevo-192x192.png" sizes="192x192">
    <title>{sitio[0]}{sitio[1]} {sitio[2]}</title>
    <link rel="stylesheet" href="/css/style.css">
</head>
<body>
    <header>
        <nav>
            <div class="nav-left">{sitio[0]}<span>{sitio[1]}</span> {sitio[2]}</div>
            <div class="nav-user">{saludo}, {primer_estudiante}</div>
            <form class="search-form">
                <input type="text" name="nombre" placeholder="{config.get('nombre', 'Nombre')}..." class="search-input" />
                <button type="button">{config.get('buscar', 'Buscar')}</button>
            </form>
        </nav>
    </header>
    <section id="main-content">
        <ul class="alumnos-grid">
{estudiantes_html}        </ul>
    </section>
    <footer>{config.get('copyRight', 'Copyright © 2025')}</footer>
    <script>
        const lang = '{lang}';
        const config = {json.dumps(config)};
        const perfiles = {json.dumps(perfiles)};
    </script>
    <script src="/js/index.js"></script>
</body>
</html>'''

    status = '200 OK'
    response_headers = [
        ('Content-Type', 'text/html; charset=utf-8'),
        ('Set-Cookie', f'lang={lang}; Path=/; Max-Age=2592000'),
    ]
    start_response(status, response_headers)
    return [html.encode('utf-8')]

def handle_profile(environ, start_response, ci, lang, config):
    if not (ci.isdigit() and len(ci) == 8):
        status = '400 Bad Request'
        response = b'<h1>Error: CI invalida</h1>'
        response_headers = [('Content-Type', 'text/html; charset=utf-8')]
        start_response(status, response_headers)
        return [response]

    perfiles = load_json('datos/index.json')

    perfil_base = None
    for p in perfiles:
        if p['ci'] == ci:
            perfil_base = p
            break

    if not perfil_base:
        status = '404 Not Found'
        response = b'<h1>Error: Estudiante no encontrado</h1>'
        response_headers = [('Content-Type', 'text/html; charset=utf-8')]
        start_response(status, response_headers)
        return [response]

    perfil_datos = load_json(f'{ci}/perfil.json')

    if not perfil_datos:
        perfil_datos = {
            'descripcion': '',
            'color': 'N/A',
            'libro': 'N/A',
            'musica': 'N/A',
            'video_juego': 'N/A',
            'lenguajes': 'N/A',
            'email': 'no-disponible@example.com'
        }

    def format_value(value):
        if isinstance(value, list):
            return ', '.join(str(v) for v in value)
        return str(value) if value else 'N/A'

    html = f'''<button onclick="goHome()" class="btn-volver">Volver</button>
<article class="perfil-contenedor" role="article" aria-label="Perfil">
    <div class="perfil-imagen">
        <picture>
            <img src="/{perfil_base['imagen']}" alt="Foto de perfil">
        </picture>
    </div>
    <div class="perfil-datos">
        <h1 class="perfil-nombre">{perfil_base['nombre']}</h1>
        <p class="perfil-descripcion">{perfil_datos.get('descripcion', '')}</p>
        <ul class="atributos">
            <li>
                <strong>{config.get('color', 'Mi color favorito es')}</strong>
                <span>{format_value(perfil_datos.get('color', 'N/A'))}</span>
            </li>
            <li>
                <strong>{config.get('libro', 'Mi libro favorito es')}</strong>
                <span>{format_value(perfil_datos.get('libro', 'N/A'))}</span>
            </li>
            <li>
                <strong>{config.get('musica', 'Mi estilo de música preferida')}</strong>
                <span>{format_value(perfil_datos.get('musica', 'N/A'))}</span>
            </li>
            <li>
                <strong>{config.get('video_juego', 'Vídeo juegos favoritos')}</strong>
                <span>{format_value(perfil_datos.get('video_juego', 'N/A'))}</span>
            </li>
            <li class="lenguajes-item">
                <strong>{config.get('lenguajes', 'Lenguajes aprendidos')}</strong>
                <span class="lenguajes">{format_value(perfil_datos.get('lenguajes', 'N/A'))}</span>
            </li>
        </ul>
        <p class="contacto">
            <a href="mailto:{perfil_datos.get('email', 'no-disponible@example.com')}">
                {perfil_datos.get('email', 'no-disponible@example.com')}
            </a>
        </p>
    </div>
</article>'''

    status = '200 OK'
    response_headers = [('Content-Type', 'text/html; charset=utf-8')]
    start_response(status, response_headers)
    return [html.encode('utf-8')]
