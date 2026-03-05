# RPI Meta-Agent

A global, project-agnostic agent that interviews you about a new project and generates a complete context-engineered agent architecture for it.

Run this once per project — before you write any code.

---

## What It Does

1. **Research** — asks you a small set of intro questions about your project, then generates a draft architecture you react to
2. **Plan** — refines the architecture based on your feedback, producing a full agent hierarchy with defined orchestrators, context tools, and output contracts
3. **Implement** — generates all the files: system prompts, configs, tool stubs, a README, a visual architecture diagram, and a compaction artifact to seed future sessions

---

## Output

For each project, the meta-agent produces:

```
[project-name]-agents/
├── README.md                        ← explains the generated architecture
├── architecture-diagram.md          ← visual Mermaid diagram of the hierarchy
├── compaction-artifact.md           ← seed this into future sessions
├── agents/
│   ├── orchestrator/
│   │   ├── system-prompt.md
│   │   └── config.json
│   └── [domain]/
│       ├── system-prompt.md
│       ├── config.json
│       └── tools/
│           └── [tool-name]/
│               ├── system-prompt.md
│               ├── config.json
│               └── tool.stub        ← language-agnostic stub
```

---

## How to Run

### Option 1: Feed system prompts to your agent framework

Each phase has its own system prompt in `agent/phases/`. Feed them to your preferred LLM runner in order:

1. `agent/phases/01-research.md` — runs the hybrid interview
2. `agent/phases/02-plan.md` — generates and refines the architecture
3. `agent/phases/03-implement.md` — generates all output files

Pass the output of each phase as context into the next.

### Option 2: Use the runner script

```bash
# Requires: Python 3.10+ and an Anthropic API key
export ANTHROPIC_API_KEY=your_key_here
python runner/run.py
```

The runner handles the phase transitions and file generation automatically.

### Option 3: Manual / any framework

Read the system prompts in `agent/phases/` and adapt them to your tooling. The prompts are framework-agnostic — they work with any LLM runner that supports system prompts and multi-turn conversation.

---

## File Guide

```
agent/
├── phases/
│   ├── 01-research.md       ← Phase 1 system prompt: hybrid interview
│   ├── 02-plan.md           ← Phase 2 system prompt: architecture generation
│   └── 03-implement.md      ← Phase 3 system prompt: file generation
└── output-templates/
    ├── readme-template.md         ← template used to generate project READMEs
    ├── compaction-template.md     ← template used to generate compaction artifacts
    └── diagram-template.md        ← template used to generate Mermaid diagrams

runner/
├── run.py                   ← Python runner for end-to-end execution
└── config.json              ← runner configuration (model, output dir, etc.)
```

---

## Design Principles

This meta-agent follows the same context engineering principles it generates architectures for:

- Each phase runs in its own clean context
- Phase transitions use compaction — only the validated output of one phase seeds the next
- The Research phase asks the minimum questions needed to draft an architecture
- The draft-and-react loop prevents over-engineering before you've validated the shape

---

## Adapting the Output

The generated files are a starting point, not a final answer. After generation:

1. Review every system prompt — adjust scope and prohibitions to match your actual codebase structure
2. Replace `tool.stub` files with real implementations in your language/framework
3. Adjust `config.json` token budgets based on your actual file sizes
4. Add project-specific context tool types the meta-agent didn't anticipate

See the generated `README.md` for guidance specific to your project's architecture.
