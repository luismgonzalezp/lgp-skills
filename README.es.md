# lgp-skills

**Skills de Claude probadas, medidas y honestas sobre sus límites.**

[English](README.md)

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

## Skills

| Skill | Qué hace | Pruebas |
|---|---|---|
| [**skill-auditor**](plugins/skill-auditor/README.md) | Comprueba si una skill de Claude es maliciosa antes de instalarla: robo de datos, inyección de instrucciones, texto Unicode oculto, desactivar permisos, persistencia, sabotaje. Escáner automático + revisión guiada de Claude, informe en tu idioma. | 10/10 veredictos correctos en los casos más difíciles; 0 falsas alarmas en 23 skills benignas; resultados de la prueba a ciegas publicados. [Resultados](benchmark/skill-auditor/RESULTS.md) |

Habrá más skills.

## Cómo se construye cada skill

1. **Probada con trabajo real.** Se usan skills publicadas reales para comprobar que no da falsas
   alarmas, y los casos de prueba son realistas, no ejemplos de juguete.
2. **Prueba a ciegas.** Parte de los casos los escribe un agente independiente que no ve cómo
   funciona la skill por dentro. Así las cifras no son el autor corrigiéndose su propio examen.
3. **Comparada con no usarla.** Si Claude lo hace igual de bien sin la skill, lo decimos.
4. **Segura de leer.** Los ejemplos que imitan ataques están desactivados y nunca se ejecutan.

## Autor

Luis González Peralta - [luisgonzalezperalta.com](https://luisgonzalezperalta.com/) · [GitHub](https://github.com/luismgonzalezp)

## Licencia

[MIT](LICENSE): puedes usarla, modificarla y compartirla, también con fines comerciales, siempre
que mantengas el aviso de autoría. Sin garantía.
