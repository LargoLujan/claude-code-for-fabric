# Claude Code for Microsoft Fabric

[Versión en español](README.es.md)

A step-by-step guide and a project template to work on Microsoft Fabric with Claude Code in VS Code. For data engineers and data analysts.

<img src="images/overview-en.svg" width="420" alt="Claude changes the development workspace, asking first. Rules, permissions and a guard keep it out of production, which only changes after a person reviews the work.">

**Read the guide: [on the web](https://manuellujanvilchez.onrender.com/claude-code-fabric/) or [here on GitHub](guide/en.md)**

## What you get

- **A project ready to copy** ([template](template)): short rules for Claude, permissions, a guard for production, and five commands for daily work.
- **A checker** for eight mistakes that Fabric accepts without a warning, such as a missing blank line that turns code into text. It needs no connection.
- **A doctor** that tells you what is missing on your computer and how to fix it.
- **An example to practise** ([examples/library](examples/library)) with invented data: lakehouse, notebook, pipeline and semantic model.

## Quick start

You need VS Code, Git, Python, Claude Code, the Fabric CLI and the Azure CLI. [Step 1](guide/en.md#1-install-the-tools) installs them.

```powershell
git clone https://github.com/LargoLujan/claude-code-for-fabric
Copy-Item -Recurse claude-code-for-fabric/template my-fabric-project
cd my-fabric-project
git init -b main
git add .
git commit -m "Start from the template"
python scripts/doctor.py
```

The doctor lists what is left to do. Continue with [step 2](guide/en.md#2-create-your-project) of the guide.

## Only want the checker?

Copy [fabric_check.py](template/scripts/fabric_check.py) into any repository connected to Fabric and run it on the folder with your items:

```powershell
python fabric_check.py path/to/items
```

## Limits

- The guard and the permissions avoid accidents. They are not a security boundary: your role in the production workspace is.
- Tested on Windows 11. The guide says [what has been tested and what has not](guide/en.md#what-has-been-tested).

Found a mistake, or Fabric changed? Open an issue, without company data.

MIT license, except the pixel art and the pixel font in `site/public`, which come from the author's website. Independent project, not affiliated with Microsoft or Anthropic.
