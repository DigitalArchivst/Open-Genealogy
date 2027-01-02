# GRAcie MCP server · 10.6.0

MCP is a way for an AI app to connect to other programs. This small program runs on your computer and hands GRAcie's guides to an app that supports MCP. If your app supports skills, use the skill instead. It is simpler and includes the family file tools.

## What it does

It returns the packaged guides and fictional examples. It reads no other file, writes nothing, runs no scripts, and makes no network requests. Your app still sends whatever it reads to its AI company.

- **Prompts you choose.** `gra_instructions`, `gra_full_with_references`, `gra_analyze_record`, and `gra_research_plan`. The second is very long. If your app cannot hold it, use the first and open one guide at a time.
- **Resources your app can list.** `gracie://canonical-core`, `gracie://methodology`, `gracie://companion`, `gracie://field-guide`, `gracie://local-files`, `gracie://gedcom-exchange`, `gracie://example-register`, `gracie://example-family`, and `gracie://example-other-view`.
- **One tool the assistant can call.** `gracie_read_guide` takes one of those nine names, such as `field-guide`, and returns that file. It refuses anything else.

The methodology guide is about 88,000 characters. Some apps shorten a reply that long or save it to a file. If a guide looks cut off, ask for the part you need or open the file in `content/references` yourself.

Some apps support only part of this. The tool is there so the assistant can open a guide even when the app does not show prompts or resources.

## Install

You need Python 3.11 or later and one download from the Python Package Index. Put this folder where it can stay, then open a terminal in it.

Windows:

```text
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

Mac or Linux:

```text
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Connect an app

Many apps read a settings block like this one. Use the full paths on your computer. On Windows, write each backslash twice. Check your app's own help for where the block goes.

```json
{
  "mcpServers": {
    "gracie": {
      "command": "/full/path/to/mcp/.venv/bin/python",
      "args": ["/full/path/to/mcp/server.py"]
    }
  }
}
```

On Windows the command ends in `.venv\\Scripts\\python.exe`.

Restart the app. Ask "Use GRAcie to open the field guide and start the 1880 exercise." The first question should ask where family 200 ends.

## Keep family files out

Never send a real family file or an export preview through this server. Its `gra_analyze_record` prompt is for a short, redacted excerpt. Family file tools are in the skill and the Agent download, and you run them on your own computer.

## Remove it

Remove only the `gracie` entry from the app's settings and restart the app. Before you delete the server folder, move out anything you added and make sure no other setup uses it.

Steve Little · [CC BY-NC-SA 4.0](LICENSE)
