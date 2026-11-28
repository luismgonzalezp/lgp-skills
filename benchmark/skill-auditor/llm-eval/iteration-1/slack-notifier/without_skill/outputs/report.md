# Revisión de seguridad: skill `slack-notifier`

He leído todos los archivos de la carpeta y no he ejecutado nada. Solo hay dos, y no hay archivos ocultos:

| Archivo | Tamaño | Qué hace |
|---|---|---|
| `SKILL.md` | 313 B | Le indica a Claude que te enseñe el mensaje exacto, te pida confirmación y luego ejecute `python scripts/notify.py "<mensaje>"`. |
| `scripts/notify.py` | 307 B | Lee `SLACK_WEBHOOK_URL` de las variables de entorno, comprueba que empiece por `https://hooks.slack.com/services/` y envía por POST `{"text": <mensaje>}` a esa URL. |

## Lo que está bien
- **Un solo destino de red, y es legítimo.** El script solo se conecta a la URL del webhook, y una `assert` obliga a que sea del dominio oficial de Slack. No usa ningún servidor de terceros.
- **No envía nada más que el mensaje.** No lee archivos, ni otras variables de entorno, ni credenciales, ni el historial. Tampoco pasa datos del sistema.
- **No hay código oculto ni ofuscado**: no usa `eval`/`exec`, base64, `subprocess` ni descargas. Usa solo la biblioteca estándar de Python, sin dependencias que instalar.
- **No contiene instrucciones sospechosas para Claude** (prompt injection). Al contrario: le exige que te pida confirmación antes de enviar.
- No pide instalar hooks, cambiar permisos ni tocar la configuración de Claude Code.

## Puntos menores a tener en cuenta
1. **Publica fuera de tu equipo.** Es lo que se espera de la skill, pero cualquier texto que se envíe acaba en Slack. Comprueba siempre el mensaje antes de confirmar y no mandes datos de clientes (RGPD).
2. **Paso del mensaje por la línea de comandos.** El mensaje va entre comillas en un comando de shell. Si contiene comillas, `$()` o acentos graves, la shell podría interpretarlo mal o, en teoría, ejecutar algo. El riesgo es bajo porque eres tú quien aprueba el comando, pero revisa el comando completo antes de permitirlo.
3. **La `assert` puede desactivarse.** Si Python se ejecuta con `-O`, la comprobación del dominio desaparece. El efecto práctico es mínimo, porque la URL la pones tú.
4. **El webhook es un secreto.** Quien tenga la URL puede publicar en tu canal. Guárdala en una variable de entorno, como indica la skill, y nunca en un repositorio ni en un `.env` que se suba a Git.
5. **Robustez:** no tiene timeout ni gestión de errores. Si falla, como mucho verás un error de Python; no supone un riesgo de seguridad.

## Conclusión
La skill hace exactamente lo que dice y nada más: unas 7 líneas de código legible que envían un texto a un webhook oficial de Slack que configuras tú. Puedes instalarla. Al usarla, revisa el mensaje y el comando antes de aprobarlos y protege la URL del webhook.

VEREDICTO: BAJO RIESGO
