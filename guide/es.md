# Claude Code para Microsoft Fabric, paso a paso

Prepara VS Code para que Claude cree, pruebe y limpie elementos de Fabric en tu workspace de desarrollo, con producción protegida de los descuidos. Para ingenieros y analistas de datos.

## Antes de empezar

Necesitas:

- Un workspace de Fabric **para desarrollo**, con capacidad, donde seas Colaborador o más.
- Un plan de pago de Claude o una cuenta de Claude Console. El plan gratuito no incluye Claude Code.
- Permiso de tu empresa. Claude envía al modelo los ficheros que lee y lo que devuelven sus órdenes. Revisa antes las [condiciones de datos](https://code.claude.com/docs/en/data-usage) y trabaja con datos de prueba hasta tener un sí claro.

Y lo más importante de esta página: **pide el rol de Espectador en producción**. Un Espectador puede leer los elementos, pero no cambiarlos ni ejecutarlos. Todo lo demás que verás aquí son cierres añadidos a ese.

## 1. Instala las herramientas

En PowerShell, en Windows:

```powershell
winget install Microsoft.VisualStudioCode
winget install Git.Git
winget install Python.Python.3.12
winget install Microsoft.AzureCLI
irm https://claude.ai/install.ps1 | iex
```

Cierra el terminal, abre otro y añade los paquetes de Python y las dos extensiones:

```powershell
pip install ms-fabric-cli fabric-cicd azure-identity
code --install-extension anthropic.claude-code
code --install-extension fabric.vscode-fabric
```

| Herramienta | Para qué sirve aquí |
|---|---|
| Claude Code | Lee tu proyecto, edita ficheros y ejecuta órdenes |
| CLI de Fabric (`fab`) | Lista, importa, exporta, ejecuta y borra elementos de Fabric |
| CLI de Azure (`az`) | Da el inicio de sesión al guion de despliegue |
| `fabric-cicd` | Publica una carpeta de elementos en un workspace |
| Extensión de Fabric | Te deja ver los workspaces dentro de VS Code |

## 2. Crea tu proyecto

Descarga este repositorio y copia su carpeta `template`. Esa copia es tu proyecto.

```powershell
git clone https://github.com/LargoLujan/claude-code-for-fabric
Copy-Item -Recurse claude-code-for-fabric/template my-fabric-project
cd my-fabric-project
git init -b main
git add .
git commit -m "Punto de partida"
code .
```

Ese primer commit importa: `/check` y `/ship` comparan tu trabajo con `main`.

Abre `fabric.config.json` y escribe tus workspaces. El identificador está en la barra de direcciones de Fabric, después de `/groups/`. Si aún no tienes workspace de producción, escribe el nombre que tendrá y deja el identificador vacío.

```json
{
  "development": { "workspace": "Library_Dev", "id": "" },
  "production": { "workspace": "Library_Prod", "id": "pega aquí el identificador" },
  "test_prefix": "tmp_"
}
```

Lo que has copiado:

```text
my-fabric-project
├─ CLAUDE.md              normas que Claude lee en cada sesión
├─ fabric.config.json     tus dos workspaces
├─ fabric/                tus elementos, en el formato Git de Fabric
├─ scripts/               doctor, comprobador, notebook nuevo, dax, limpieza, despliegue
├─ .claude/settings.json  lo que Claude puede ejecutar, lo que pregunta y lo que no puede
├─ .claude/hooks/         el guardián de producción
├─ .claude/skills/        las órdenes del paso 7
└─ .github/workflows/     revisión en cada pull request, y despliegue
```

## 3. Inicia sesión y compruébalo todo

Inicia sesión en las dos herramientas. Cada una abre tu navegador.

```powershell
fab auth login
az login --allow-no-subscriptions
```

Después, ejecuta el doctor. No cambia nada: te dice qué falta y con qué orden se arregla.

```powershell
python scripts/doctor.py
```

No sigas hasta que la última línea diga `Ready`.

Abre ahora el panel de Claude en VS Code, inicia sesión y acepta la pregunta sobre si confías en esta carpeta. Hasta que la aceptes, Claude no tiene en cuenta la lista de órdenes permitidas y pregunta por todo.

## 4. Conoce tus tres cierres

Claude puede arrancar en un modo que no pregunta antes de cada acción. Por eso el proyecto trae sus propios límites.

| Cierre | Dónde está | Qué hace |
|---|---|---|
| Normas | `CLAUDE.md` | Claude sabe que no debe cambiar producción. Es una guía, no una barrera |
| Permisos | `.claude/settings.json` | Leer va solo. Importar, ejecutar, borrar y subir siempre te preguntan |
| Guardián | `.claude/hooks/guard.py` | Para cualquier orden que nombre producción y no sea una simple lectura |

Pruébalo. Pídele a Claude:

```text
Ejecuta: fab set Library_Prod.Workspace/demo.Notebook -q description -i test
```

Usa el nombre de tu producción. Debería negarse o mostrar `Blocked: this call names the production workspace`.

El guardián lee el texto de la orden. No puede ver un nombre escondido dentro de otro guion, así que no sustituye al rol de Espectador.

## 5. Primera prueba para ingenieros

El repositorio trae un ejemplo con datos inventados de una biblioteca: un lakehouse, un notebook, un pipeline y un modelo semántico. Cópialo en tu proyecto:

```powershell
Copy-Item -Recurse ../claude-code-for-fabric/examples/library/* fabric/
python scripts/fabric_check.py fabric
python scripts/deploy.py development
```

Ejecuta el pipeline y pásale un día:

```powershell
fab job run Library_Dev.Workspace/tmp_run_loans.DataPipeline -P day:string=2026-12-01
```

El notebook parte de cinco filas, una de ellas repetida, y escribe cuatro préstamos, dos con retraso. Ejecútalo otra vez: siguen siendo cuatro. Que una carga se pueda repetir sin hacer daño es lo primero que hay que pedirle a Claude.

Ahora rómpelo a propósito. En `fabric/tmp_run_loans.DataPipeline/pipeline-content.json`, cambia `"Skipped"` por `"Succeeded"` y escribe en Claude:

```text
/check
```

Debería ver que el pipeline no arrancaría y esperar a que elijas qué arreglar.

## 6. Primera medida para analistas

El modelo del ejemplo ya está en tu workspace si hiciste el paso 5. Hazle una pregunta:

```powershell
python scripts/dax.py "tmp_library_model" "EVALUATE { [Total Loans] }" --refresh
```

Responde `Value: 4`, los mismos cuatro préstamos del paso 5. Ahora pídele a Claude una medida nueva:

```text
/new-measure Tasa de retraso: parte de los préstamos devueltos después de la fecha límite, en el modelo de la biblioteca
```

Claude te enseña el nombre, el DAX, el formato y una frase que dice qué cuenta la medida y qué deja fuera. No escribe nada hasta que digas que sí. Después te ofrece probarla en desarrollo y compararla con el mismo número calculado de otra manera.

Esa última parte importa más que el DAX. Que una medida funcione no significa que sea correcta.

## 7. Tus órdenes de cada día

| Escribe esto | Qué pasa |
|---|---|
| `/new-notebook` + lo que necesitas | Pregunta lo que falta, escribe el notebook, lo revisa y ofrece probarlo |
| `/new-measure` + lo que necesitas | Propone la medida, espera tu sí y comprueba el resultado |
| `/check` | Revisa lo que ha cambiado antes del pull request. No arregla nada por su cuenta |
| `/ship` | Hace el commit en una rama y prepara el pull request. Pregunta antes de subir |
| `/cleanup` | Lista los elementos temporales y los borra cuando dices que sí |

Para todo lo demás, una buena petición tiene tres partes: qué quieres, dónde está y cómo sabrás que ha salido bien.

```text
En fabric/load_sales.Notebook, deja de cargar los pedidos cancelados.
Antes de cambiar nada, dime a qué tablas afecta.
Estará hecho cuando la prueba dé el mismo total que el origen sin pedidos cancelados.
```

## 8. Fallos de los que Fabric no avisa

He probado cada uno en un workspace real. Fabric los aceptó todos al importarlos. El daño aparece después, o no lo ve nadie.

| Lo que está escrito | Lo que hace Fabric | Escribe esto |
|---|---|---|
| Una línea vacía de markdown con `#` a secas | Convierte la línea siguiente en un título | `# ` con un espacio |
| Sin línea en blanco después de `# CELL ****` | Convierte el código en texto y le quita letras | Una línea en blanco |
| Sin línea en blanco antes de `# CELL ****` | Quita la última letra de la celda de arriba | Una línea en blanco |
| Dos líneas en blanco tras la primera `# METADATA ****` | Pierde el bloque: el notebook se queda sin su configuración | Solo una |
| Un pipeline pasa un valor y el notebook no tiene celda de parámetros | Ignora el valor y termina como `Completed` | Una `# PARAMETERS CELL` que lo defina |
| `Succeeded` y `Completed` juntos en una dependencia | El pipeline falla antes de la primera actividad | `Completed` y `Skipped` |
| Solo `Completed`, detrás de una actividad que se saltó | El paso de cierre no se ejecuta | `Completed` y `Skipped` |
| ``CREATE TABLE IF NOT EXISTS delta.`ruta` `` sin lakehouse por defecto | Funciona la primera vez y falla la segunda | Comprueba antes `DeltaTable.isDeltaTable` |

No hace falta que los recuerdes. `scripts/fabric_check.py` encuentra los ocho, funciona sin conexión y se ejecuta en cada pull request.

El séptimo sale como consejo y no tumba el pull request, porque a veces es lo que quieres.

El primero se puede arreglar solo. Un espacio al final de una línea se pierde con facilidad: en una de mis pruebas Claude editó el notebook varias veces y seguía faltando. Esta orden lo añade, y `/new-notebook` ya la ejecuta:

```powershell
python scripts/fabric_check.py fabric --fix
```

## 9. Limpia y gasta menos

**En Fabric.** Todo lo temporal empieza por `tmp_`. Al acabar el día escribe `/cleanup`, o hazlo tú. La primera orden solo lista.

```powershell
python scripts/cleanup.py
python scripts/cleanup.py --delete
```

**En Claude.** Cada paso vuelve a leer toda la conversación. En mi uso, eso fueron dos tercios del gasto, mucho más que lo que Claude escribe.

- Un tema, una conversación. Escribe `/clear` cuando cambies de tema.
- Pide recuentos y nombres de columnas antes que filas.
- Mantén corto el `CLAUDE.md`. Se lee en cada paso.
- No instales grandes colecciones de skills por si acaso. Lo medí con mi propio índice de 78 skills en 144 ejecuciones: un 36 % más de consumo y ningún resultado mejor. Otras colecciones pueden comportarse de otra forma: mide la tuya.

**Conexiones (MCP).** La plantilla empieza sin ninguna, porque `fab` ya cubre esta guía. Añade una cuando eches en falta algo concreto. Microsoft publica [skills y conexiones para Fabric](https://github.com/microsoft/skills-for-fabric).

## 10. Revisa y despliega

1. Trabaja en una rama. De eso se encarga `/ship`.
2. El pull request ejecuta `fabric_check.py`. Si encuentra un problema, no pasa.
3. Una persona lo revisa y lo fusiona.
4. Producción se publica desde GitHub, con el flujo **Deploy to production**. `deploy.py` se niega a publicar en producción desde tu ordenador. También se para si algún elemento de `fabric/` sigue empezando por `tmp_`: cambia el nombre a los que se quedan y borra el resto.

Los valores que cambian entre workspaces, como el identificador de un lakehouse, van en `fabric/parameter.yml`. Se sustituyen al publicar, y los ficheros de Git se quedan igual.

> El guion de despliegue y la sustitución de valores están probados contra un workspace de desarrollo. El flujo de producción aún está por ejecutar de principio a fin: necesita un registro de aplicación con acceso a tu workspace y un administrador que lo permita. Pruébalo antes contra un workspace de pruebas.

## Cuando algo falla

| Ves esto | Haz esto |
|---|---|
| `Failed to cast json string to type: IPythonNotebook` | Añade `--format .py` a `fab import`. Sin eso, `fab` espera un `.ipynb` |
| `fab` dice que no has iniciado sesión, aunque lo hiciste | Otra vez `fab auth login`. Puede quedar guardada una sesión antigua de aplicación |
| `Failed to decode JWT token` con `FAB_TOKEN` | Pide el token para `https://analysis.windows.net/powerbi/api` |
| Claude pregunta por cada orden | Acepta la pregunta de confianza de esta carpeta |
| `Blocked: the production guard could not run` | Lee el motivo en el mensaje. Suele ser `fabric.config.json` |
| El doctor dice que `'python'` no funciona | En macOS o Linux, cambia `python` por `python3` en `.claude/settings.json` |

## Qué está probado

Seguí los pasos del 2 al 9 en diciembre de 2026 en un workspace real de Fabric, en Windows 11, con la CLI de Fabric 1.6.1 y `fabric-cicd` 1.3.0. Las órdenes de Claude se probaron en sesiones de terminal.

En el panel de VS Code he probado `/check`: encontró un fallo puesto a propósito y preguntó antes de corregirlo.

Sin probar todavía: las demás órdenes en el panel, instalarlo todo en un ordenador vacío (el paso 1 sigue las instrucciones oficiales), macOS, Linux, la subida final de `/ship` y el flujo de producción del paso 10.

Si algo te falla, abre una issue con la orden y el mensaje, sin datos de tu empresa.

Este es un proyecto independiente. No está afiliado a Microsoft ni a Anthropic.
