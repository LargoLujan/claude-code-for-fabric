# Claude Code for Microsoft Fabric, step by step

Set up VS Code so Claude can build, test and clean up Fabric items in your development workspace, with production protected against accidents. For data engineers and data analysts.

## Before you start

You need:

- A Fabric workspace **for development**, on a capacity, where you are Contributor or higher.
- A paid Claude plan or a Claude Console account. The free plan does not include Claude Code.
- Permission from your company. Claude sends the files it reads and the output of its commands to the model. Check your [data terms](https://code.claude.com/docs/en/data-usage) first, and work with test data until you have a clear yes.

One more thing, and it is the most important one on this page: **ask for the Viewer role in production**. A Viewer can read items but cannot change or run them. Everything else here is an extra lock on top of that one.

## 1. Install the tools

In PowerShell on Windows:

```powershell
winget install Microsoft.VisualStudioCode
winget install Git.Git
winget install Python.Python.3.12
winget install Microsoft.AzureCLI
irm https://claude.ai/install.ps1 | iex
```

Close the terminal, open a new one, and add the Python packages and the two extensions:

```powershell
pip install ms-fabric-cli fabric-cicd azure-identity
code --install-extension anthropic.claude-code
code --install-extension fabric.vscode-fabric
```

| Tool | What it does here |
|---|---|
| Claude Code | Reads your project, edits files and runs commands |
| Fabric CLI (`fab`) | Lists, imports, exports, runs and deletes Fabric items |
| Azure CLI (`az`) | Gives the deployment script its sign-in |
| `fabric-cicd` | Publishes a folder of items to a workspace |
| Fabric extension | Lets you browse workspaces inside VS Code |

## 2. Create your project

Download this repository and copy its `template` folder. That copy is your project.

```powershell
git clone https://github.com/LargoLujan/claude-code-for-fabric
Copy-Item -Recurse claude-code-for-fabric/template my-fabric-project
cd my-fabric-project
git init -b main
git add .
git commit -m "Start from the template"
code .
```

That first commit matters: `/check` and `/ship` compare your work with `main`.

Open `fabric.config.json` and write your own workspaces. The id is in the address bar of Fabric, after `/groups/`. If you have no production workspace yet, write the name it will have and leave the id empty.

```json
{
  "development": { "workspace": "Library_Dev", "id": "" },
  "production": { "workspace": "Library_Prod", "id": "paste the id here" },
  "test_prefix": "tmp_"
}
```

What you copied:

```text
my-fabric-project
├─ CLAUDE.md              rules Claude reads in every session
├─ fabric.config.json     your two workspaces
├─ fabric/                your items, in Fabric's Git format
├─ scripts/               doctor, check, new notebook, dax, cleanup, deploy
├─ .claude/settings.json  what Claude may run, must ask for, or cannot run
├─ .claude/hooks/         the guard for production
├─ .claude/skills/        the commands of step 7
└─ .github/workflows/     check on every pull request, and deployment
```

## 3. Sign in and check everything

Sign in to both tools. Each one opens your browser.

```powershell
fab auth login
az login --allow-no-subscriptions
```

Then run the doctor. It changes nothing. It tells you what is missing and the command that fixes it.

```powershell
python scripts/doctor.py
```

Do not go on until the last line says `Ready`.

Now open the Claude panel in VS Code, sign in, and accept the question about trusting this folder. Until you accept, Claude ignores the list of allowed commands and asks about everything.

## 4. Know your three locks

Claude can start in a mode that does not ask before each action, so the project brings its own limits.

| Lock | Where | What it does |
|---|---|---|
| Rules | `CLAUDE.md` | Claude knows it must not change production. It is guidance, not a barrier |
| Permissions | `.claude/settings.json` | Reading runs freely. Importing, running, deleting and pushing always ask you |
| Guard | `.claude/hooks/guard.py` | Stops any command that names production and is not a plain read |

Try it. Ask Claude:

```text
Run: fab set Library_Prod.Workspace/demo.Notebook -q description -i test
```

Use your own production name. It should refuse, or show `Blocked: this call names the production workspace`.

The guard reads the text of the command. It cannot see a name hidden inside another script, so it does not replace the Viewer role.

## 5. First run for engineers

The repository includes an example with invented data from a library: a lakehouse, a notebook, a pipeline and a semantic model. Copy it into your project:

```powershell
Copy-Item -Recurse ../claude-code-for-fabric/examples/library/* fabric/
python scripts/fabric_check.py fabric
python scripts/deploy.py development
```

Run the pipeline and pass it a day:

```powershell
fab job run Library_Dev.Workspace/tmp_run_loans.DataPipeline -P day:string=2026-12-01
```

The notebook starts with five rows, one of them repeated, and writes four loans, two of them late. Run it again: there are still four. A load that can run twice without harm is the first thing to ask Claude for.

Now break it on purpose. In `fabric/tmp_run_loans.DataPipeline/pipeline-content.json`, change `"Skipped"` to `"Succeeded"` and type this in Claude:

```text
/check
```

It should find that the pipeline would not start, and wait for you to choose what to fix.

## 6. First measure for analysts

The example model is already in your workspace if you did step 5. Ask it a question:

```powershell
python scripts/dax.py "tmp_library_model" "EVALUATE { [Total Loans] }" --refresh
```

It answers `Value: 4`, the same four loans as in step 5. Now ask Claude for a new measure:

```text
/new-measure Late rate: share of loans returned after the due date, in the library model
```

Claude shows you the name, the DAX, the format and one sentence saying what the measure counts and what it leaves out. Nothing is written until you say yes. Then it offers to test the measure in development and compare it with the same number worked out another way.

That last part matters more than the DAX. A measure that runs is not yet a measure that is right.

## 7. Your daily commands

| Type this | What happens |
|---|---|
| `/new-notebook` + what you need | Asks what is missing, writes the notebook, checks it, offers to test it |
| `/new-measure` + what you need | Proposes the measure, waits for your yes, checks the result |
| `/check` | Reviews what changed before a pull request. Fixes nothing on its own |
| `/ship` | Commits on a branch and prepares the pull request. Asks before pushing |
| `/cleanup` | Lists temporary items and deletes them when you say yes |

For everything else, a good request has three parts: what you want, where it is, and how you will know it worked.

```text
In fabric/load_sales.Notebook, stop loading cancelled orders.
Before you change anything, tell me which tables this affects.
It is done when the test run gives the same total as the source without cancelled orders.
```

## 8. Mistakes Fabric does not warn you about

I tried each of these in a real workspace. Fabric accepted all of them when they were imported. The damage shows up later, or nobody notices it.

| What is written | What Fabric does | Write this instead |
|---|---|---|
| An empty markdown line as a lone `#` | Turns the next line into a heading | `# ` with a space |
| No blank line after `# CELL ****` | Turns the code into text and cuts letters | One blank line |
| No blank line before `# CELL ****` | Cuts the last letter of the cell above | One blank line |
| Two blank lines after the first `# METADATA ****` | Drops the block: the notebook loses its settings | Exactly one |
| A pipeline passes a value and the notebook has no parameters cell | Ignores the value and finishes as `Completed` | A `# PARAMETERS CELL` that defines it |
| `Succeeded` and `Completed` together in a dependency | The pipeline fails before its first activity | `Completed` and `Skipped` |
| Only `Completed`, after an activity that was skipped | The closing step never runs | `Completed` and `Skipped` |
| ``CREATE TABLE IF NOT EXISTS delta.`path` `` without a default lakehouse | Works the first time and fails the second | Check `DeltaTable.isDeltaTable` first |

You do not need to remember them. `scripts/fabric_check.py` finds all eight, works without a connection, and runs on every pull request.

The seventh one is shown as advice and does not fail the pull request, because sometimes it is what you want.

The first one can be fixed for you. A space at the end of a line is easy to lose: in one of my tests Claude edited the notebook several times and it was still missing. This command adds it, and `/new-notebook` already runs it:

```powershell
python scripts/fabric_check.py fabric --fix
```

## 9. Clean up and spend less

**In Fabric.** Everything temporary starts with `tmp_`. At the end of the day, type `/cleanup`, or run it yourself. The first command only lists.

```powershell
python scripts/cleanup.py
python scripts/cleanup.py --delete
```

**In Claude.** Every step reads the whole conversation again. In my own use, that was two thirds of the cost, far more than what Claude writes.

- One subject, one conversation. Type `/clear` when you change subject.
- Ask for counts and column names before asking for rows.
- Keep `CLAUDE.md` short. It is read in every step.
- Do not install large sets of skills just in case. I measured it with my own index of 78 skills over 144 runs: 36% more consumption and no better results. Other collections may behave differently, so measure yours.

**Connections (MCP).** The template starts with none, because `fab` already covers this guide. Add one when you miss something specific. Microsoft publishes [skills and connections for Fabric](https://github.com/microsoft/skills-for-fabric).

## 10. Review and deploy

1. Work on a branch. `/ship` takes care of it.
2. The pull request runs `fabric_check.py`. If it finds a problem, it does not pass.
3. A person reviews and merges.
4. Production is published from GitHub, with the **Deploy to production** workflow. `deploy.py` refuses to publish to production from your computer. It also stops if an item in `fabric/` still starts with `tmp_`: rename the ones that stay and delete the rest.

Values that change between workspaces, such as a lakehouse id, go in `fabric/parameter.yml`. They are replaced while publishing, and the files in Git stay the same.

> The deployment script and the value replacement are tested against a development workspace. The production workflow still has to be run from start to finish: it needs an app registration with access to your workspace, and an administrator who allows it. Try it first against a test workspace.

## When something fails

| You see | Do this |
|---|---|
| `Failed to cast json string to type: IPythonNotebook` | Add `--format .py` to `fab import`. Without it, `fab` expects an `.ipynb` |
| `fab` says you are not signed in, although you were | `fab auth login` again. An old sign-in with an app may still be stored |
| `Failed to decode JWT token` with `FAB_TOKEN` | Request the token for `https://analysis.windows.net/powerbi/api` |
| Claude asks about every command | Accept the trust question for this folder |
| `Blocked: the production guard could not run` | Read the reason in the message. It is usually `fabric.config.json` |
| The doctor says `'python'` does not work | On macOS or Linux, change `python` to `python3` in `.claude/settings.json` |

## What has been tested

I followed steps 2 to 9 in December 2026 in a real Fabric workspace, on Windows 11, with Fabric CLI 1.6.1 and `fabric-cicd` 1.3.0. The Claude commands were tested in terminal sessions.

In the VS Code panel I have tested `/check`, which found a mistake placed on purpose and asked before fixing it.

Not tested yet: the other commands inside the panel, installing everything on an empty computer (step 1 follows the official instructions), macOS, Linux, the push at the end of `/ship`, and the production workflow of step 10.

If something fails for you, open an issue with the command and the message, without company data.

This is an independent project. It is not affiliated with Microsoft or Anthropic.
