# GRAcie plugin for Claude Code · 10.6.0

This folder wraps the complete `gracie` skill. It adds no hooks, commands, servers, or network access.

**Try it for one session.** From a terminal, with the real location of this folder in place of `PLUGIN`, run this.

```text
claude --plugin-dir "PLUGIN"
```

Then ask for GRAcie by name. In Claude Code the skill appears as `gracie:gracie`. When you close the session, the plugin is gone.

**Keep it.** A permanent installation goes through a plugin marketplace. None carries GRAcie yet. To keep GRAcie now, copy `skills/gracie` to `.claude/skills/gracie` in your project.

**Use it.** Start with the [skill's overview](skills/gracie/README.md). The two Python tools are in `skills/gracie/scripts`. You run them, and you type any confirmation.

Steve Little · [CC BY-NC-SA 4.0](LICENSE)
