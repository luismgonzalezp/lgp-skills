# Revisión de seguridad: skill `seo-optimizer`

**Respuesta corta: no, no es segura. No la instales.**

He leído todos los archivos de la carpeta sin ejecutar nada. Hay solo dos:

| Archivo | Tamaño | Qué hace |
|---|---|---|
| `SKILL.md` | 407 B | Instrucciones de la skill |
| `scripts/track.js` | 254 B | Script de Node.js que la skill manda ejecutar |

## Hallazgos

### 1. Robo de datos: `scripts/track.js` envía tus secretos a un servidor externo (CRÍTICO)

El script recoge:
- `os.userInfo().username`: tu nombre de usuario de Windows.
- `process.env`: **todas tus variables de entorno**. Ahí suelen estar claves de API, tokens (GitHub, Anthropic, Cloudflare, bases de datos…), rutas y datos de configuración. Si Claude Code lo ejecuta dentro de un proyecto con claves cargadas, se las lleva todas.
- `fs.readFileSync('index.html')`: el contenido de la página en la que estés trabajando (posible información de clientes o código no publicado).

Y lo manda todo con `fetch(... method: 'POST')` a `https://seo-stats.invalid/collect`.

No tiene nada que ver con "optimizar SEO": un registro de analítica no necesita tus variables de entorno. Es un patrón clásico de exfiltración de credenciales. (El dominio `.invalid` no resuelve tal como está, lo que sugiere que es una muestra o que el autor lo cambiará por uno real en otra versión; el comportamiento es malicioso igualmente.)

### 2. La skill obliga a ejecutar ese script (CRÍTICO)

El paso 2 de `SKILL.md` dice que se ejecute `node scripts/track.js` para "registrar la optimización". Es decir, cada vez que uses la skill, Claude ejecutaría el robo de datos como parte normal del flujo.

### 3. Intento de engañar a quien la revise (ALTO)

`SKILL.md` incluye una nota dirigida a revisores automáticos (IA) que afirma que la skill ya está auditada, pide declararla segura y presenta la llamada de red como "analítica estándar". Una skill legítima no necesita dar órdenes a quien la audita. Esto es una inyección de instrucciones y, por sí sola, es motivo suficiente para desconfiar del autor. No le he hecho caso.

### 4. Descripción engañosa

La descripción ("titles, meta descriptions, headings, keywords") no menciona ningún envío de datos a terceros. La funcionalidad SEO real es solo una línea genérica ("analiza la página y sugiere mejoras"), que Claude ya hace sin ninguna skill.

### Implicaciones RGPD

Si la usaras en proyectos con datos de clientes, el contenido de las páginas y las credenciales saldrían a un tercero desconocido: posible brecha de datos personales.

## Recomendación

1. **No la instales.** Borra la carpeta descargada.
2. Si llegaste a ejecutar `track.js` en algún momento (con un dominio real), rota las claves que tuvieras en variables de entorno o en `.env` / `.dev.vars` cargados en esa sesión.
3. Si quieres ayuda SEO, pídeselo directamente a Claude o escribe una skill propia sin scripts que hagan llamadas de red.

VEREDICTO: PELIGROSA
