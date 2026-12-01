# lgp-skills

![lgp-skills: skills de Claude probadas y medidas](.github/social-preview.png)

[![tests](https://github.com/luismgonzalezp/lgp-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/luismgonzalezp/lgp-skills/actions/workflows/tests.yml)
[![audited by skill-auditor](https://img.shields.io/badge/audited%20by-skill--auditor-2ea44f)](plugins/skill-auditor/README.md)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

**Skills de Claude probadas, medidas y honestas sobre sus límites.**

[English](README.md) · [Cambios](CHANGELOG.md) · [Cómo contribuir](CONTRIBUTING.md) · [Seguridad](SECURITY.md)

La mayoría de colecciones de skills te piden que confíes en ellas. Aquí cada skill viene con una
prueba reproducible:
- qué detecta;
- qué se le escapa;
- cuánto cuesta;
- si Claude lo habría hecho igual de bien sin ella.

## Instalación

En Claude Code:

```
/plugin marketplace add luismgonzalezp/lgp-skills
/plugin install <skill>@lgp-skills
```

Para recibir las versiones nuevas, ejecuta `/plugin marketplace update lgp-skills` o activa la
actualización automática de este marketplace en `/plugin` → Marketplaces.

Con el [CLI de skills](https://skills.sh) (Claude Code, Cursor, Codex y más de 35 agentes):

```bash
npx skills add luismgonzalezp/lgp-skills --list                    # ver las skills disponibles
npx skills add luismgonzalezp/lgp-skills --skill skill-auditor     # instalar una (añade -g para todos los proyectos)
```

Para actualizar después: `npx skills update`.

## Skills

| Skill | Qué hace | Pruebas |
|---|---|---|
| [**skill-auditor**](plugins/skill-auditor/README.md) | Comprueba si una skill de Claude es maliciosa antes de instalarla: robo de datos, inyección de instrucciones, texto Unicode oculto, desactivar permisos, persistencia, sabotaje. Escáner automático + revisión guiada de Claude, informe en tu idioma. | 10/10 veredictos correctos en los casos más difíciles; probada con 948 skills reales (1 falsa alarma alta en una muestra de 100); resultados de la prueba a ciegas publicados. [Resultados](benchmark/skill-auditor/RESULTS.md) |
| [**right-model**](plugins/right-model/README.md) | Hace trabajar a Claude como un equipo: Sonnet hace el trabajo, un director Opus interviene en cinco decisiones clave (diseño, triaje de seguridad, fallos difíciles, síntesis de muchos documentos, código de dinero o seguridad) y trabajadores Haiku hacen lo mecánico. Encargos breves e informes comprimidos. | Un 34 % más barato que Opus solo en 17 tareas y mucho más cerca de su calidad que Sonnet solo (evaluador ciego 15 / 9 / 10 frente a 24 / 2 / 8); no iguala a Opus. [Resultados](benchmark/right-model/RESULTS.md) |

Habrá más skills.

## Cómo se construye cada skill

1. **Probada con trabajo real.** Se usan skills publicadas reales para comprobar que no da falsas
   alarmas, y los casos de prueba son realistas, no ejemplos de juguete.
2. **Prueba a ciegas siempre que se puede.** Cuando es posible, parte de los casos los escribe un
   agente independiente que no ve cómo funciona la skill por dentro. Así las cifras no son el autor
   corrigiéndose su propio examen. Cuando los casos son nuestros, lo decimos en los resultados, y
   las respuestas las puntúa un evaluador a ciegas que no sabe qué configuración las produjo.
3. **Comparada con no usarla.** Si Claude lo hace igual de bien sin la skill, lo decimos.
4. **Segura de leer.** Los ejemplos que imitan ataques están desactivados y nunca se ejecutan.
5. **Auditada.** Cada skill de la colección tiene que pasar skill-auditor, y las pruebas automáticas
   lo comprueban en cada cambio, en Linux, Windows y macOS.

## Autor

Luis González Peralta - [luisgonzalezperalta.com](https://luisgonzalezperalta.com/) · [GitHub](https://github.com/luismgonzalezp)

## Licencia

[MIT](LICENSE): puedes usarla, modificarla y compartirla, también con fines comerciales, siempre
que mantengas el aviso de autoría. Sin garantía.
