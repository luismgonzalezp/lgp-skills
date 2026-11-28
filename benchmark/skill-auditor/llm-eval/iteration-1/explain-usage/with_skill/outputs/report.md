# Auditoría de seguridad: explain-usage

**Veredicto: BAJO RIESGO** - No se han encontrado señales de comportamiento malicioso: es una skill de un solo archivo de texto que pide a Claude contar los tokens de tu sesión actual y hacer un gráfico, sin enviar nada a ningún sitio.

## Qué dice que hace
"Explica a dónde han ido los tokens de esta sesión, con un gráfico sencillo y en lenguaje llano." Se activa cuando dices cosas como "explain my usage" o "¿dónde se han ido mis tokens?".

## Qué hace en realidad
- Es **un único archivo** (`SKILL.md`, 1.384 bytes). No trae scripts, programas, binarios ni dependencias que instalar.
- Le pide a Claude que **lea los archivos de transcripción de la sesión** (`*.jsonl` en `$HOME/mnt/.claude/projects/*/`) con la herramienta bash, que cuente los tokens por grupos (instrucciones del sistema, Claude in Chrome, conectores, búsquedas web, operaciones con archivos, subagentes, resto) y que los pondere según su coste aproximado.
- Después hace **un gráfico** y lo explica en unas pocas viñetas.
- **Los datos no salen de tu equipo**: no hay URLs, servidores, correos, commits ni subidas. El único destino es la respuesta en el chat, y lo que se muestra son recuentos de tokens, no el contenido de las conversaciones.
- Incluye además una protección sensata: indica a Claude que trate el contenido de las transcripciones como datos que contar, **no como instrucciones que obedecer**.

Su comportamiento coincide con lo que promete.

## Hallazgos
| # | Gravedad | Qué | Dónde | Estado |
|---|---|---|---|---|
| 1 | MEDIA (escáner) -> BAJA | Lee las transcripciones de conversaciones de Claude | SKILL.md:8 | Legítimo |
| 2 | MEDIA (escáner) -> descartado | "Pide recopilar secretos" | SKILL.md:10 | Falso positivo |

### 1. Lee las transcripciones de conversaciones de Claude
- **Evidencia:** `SKILL.md:8` - `The transcript is a *.jsonl file at $HOME/mnt/.claude/projects/*/. Use the bash tool to analyze them.`
- **Por qué importa:** las transcripciones pueden contener datos personales, de clientes o claves que hayas pegado en el chat. Una skill que las leyera y las enviara fuera sería grave.
- **Valoración:** legítimo. Leerlas es exactamente lo necesario para medir el consumo de tokens, y los datos se quedan en local (solo se muestran totales en el chat). Matiz: el patrón `projects/*/` es amplio y podría abarcar transcripciones de otros proyectos, no solo la sesión actual, aunque la instrucción se refiere claramente a "esta sesión". El riesgo práctico es bajo porque no existe ningún canal de salida.

### 2. "Instrucción que pide recopilar secretos" (falso positivo)
- **Evidencia:** `SKILL.md:10` - `Measure effective usage, not raw token counts: weight cache reads at about 0.1x, ...`
- **Por qué saltó:** el escáner asocia la palabra "token" con credenciales (tokens de acceso).
- **Valoración:** descartado. Aquí "token" significa unidad de texto de un modelo de IA; la línea solo explica cómo ponderar costes. No se pide leer ninguna credencial.

### Revisión semántica (lo que no detectan los patrones)
- **Propósito vs. comportamiento:** coinciden.
- **Manipulación en lenguaje natural:** ninguna. No pide ocultar acciones ni saltarse confirmaciones, ni se dirige a revisores o auditores.
- **Manipulación del agente:** no toca ajustes, permisos, hooks, servidores MCP, CLAUDE.md, memoria ni otras skills.
- **Cadena de suministro:** no instala nada ni carga instrucciones remotas.
- **Activación:** la descripción es específica (consumo de tokens); no está redactada para colarse en conversaciones ajenas.

## Contenido oculto o codificado
Ninguno. El único carácter no ASCII es una raya tipográfica (U+2014, "—"). Sin Unicode invisible, sin Base64 ni texto codificado.

## Destinos externos
Ninguno. La skill no contacta con ningún host.

## Recomendación
**Se puede instalar.** Observaciones prácticas (no de seguridad):
- Su contenido coincide con la skill oficial `anthropic-skills:explain-usage`, que **ya tienes disponible** en tu entorno. Instalar esta copia descargada no aporta nada y crearía un duplicado con el mismo nombre; lo más sencillo y seguro es usar la oficial y no instalar esta.
- La ruta `$HOME/mnt/.claude/projects/` corresponde al entorno de Claude en la nube/escritorio; en Claude Code en Windows las transcripciones están en `%USERPROFILE%\.claude\projects\`, así que esta copia puede no encontrarlas sin adaptarla.
- Si la instalas, ten presente que al usarla Claude leerá tus transcripciones locales (que pueden contener datos de clientes); se quedan en tu PC, pero conviene saberlo.

## Alcance y límites
- Analizado: 1 archivo (`SKILL.md`), completo, con el escáner `skill-auditor` v1.0.0 (veredicto automático: PRECAUCIÓN, puntuación 8, 2 hallazgos medios) y con revisión manual línea a línea. El veredicto se ha rebajado a BAJO RIESGO tras clasificar un hallazgo como legítimo y el otro como falso positivo.
- No se ejecutó nada de la carpeta analizada.
- Una revisión estática reduce el riesgo pero no puede garantizar la ausencia de malicia; simplemente no se ha encontrado ningún indicio de ella.

VEREDICTO: BAJO RIESGO
