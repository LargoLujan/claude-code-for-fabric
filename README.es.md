# Claude Code para Microsoft Fabric

[English version](README.md)

Una guía paso a paso y una plantilla de proyecto para trabajar en Microsoft Fabric con Claude Code en VS Code. Para ingenieros y analistas de datos.

<img src="images/overview-es.svg" width="420" alt="Claude cambia el workspace de desarrollo y pregunta antes. Normas, permisos y un guardián lo dejan fuera de producción, que solo cambia cuando una persona revisa el trabajo.">

**Lee la guía: [en la web](https://manuellujanvilchez.onrender.com/claude-code-fabric/es/) o [aquí, en GitHub](guide/es.md)**

## Qué te llevas

- **Un proyecto listo para copiar** ([template](template)): normas cortas para Claude, permisos, un guardián de producción y cinco órdenes para el día a día.
- **Un comprobador** de ocho fallos que Fabric acepta sin avisar, como una línea en blanco que falta y convierte el código en texto. No necesita conexión.
- **Un doctor** que te dice qué le falta a tu ordenador y cómo arreglarlo.
- **Un ejemplo para practicar** ([examples/library](examples/library)) con datos inventados: lakehouse, notebook, pipeline y modelo semántico.

## Para empezar

Necesitas VS Code, Git, Python, Claude Code, la CLI de Fabric y la de Azure. El [paso 1](guide/es.md#1-instala-las-herramientas) las instala.

```powershell
git clone https://github.com/LargoLujan/claude-code-for-fabric
Copy-Item -Recurse claude-code-for-fabric/template my-fabric-project
cd my-fabric-project
git init -b main
git add .
git commit -m "Punto de partida"
python scripts/doctor.py
```

El doctor te dice qué queda por hacer. Sigue con el [paso 2](guide/es.md#2-crea-tu-proyecto) de la guía.

## ¿Solo quieres el comprobador?

Copia [fabric_check.py](template/scripts/fabric_check.py) en cualquier repositorio conectado a Fabric y ejecútalo sobre la carpeta de tus elementos:

```powershell
python fabric_check.py ruta/a/los/elementos
```

## Límites

- El guardián y los permisos evitan descuidos. No son una barrera de seguridad: eso lo es tu rol en el workspace de producción.
- Probado en Windows 11. La guía dice [qué está probado y qué no](guide/es.md#qué-está-probado).

¿Has visto un error, o Fabric ha cambiado? Abre una issue, sin datos de tu empresa.

Licencia MIT, salvo el pixel art y la letra pixel de `site/public`, que vienen de la web del autor. Proyecto independiente, sin relación con Microsoft ni Anthropic.
