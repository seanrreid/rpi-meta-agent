#!/usr/bin/env python3
"""
RPI Meta-Agent Runner
=====================
Runs the three-phase RPI meta-agent to generate a context-engineered
agent architecture for your project.

Usage:
    export ANTHROPIC_API_KEY=your_key_here
    python runner/run.py

Requirements:
    pip install anthropic
"""

import os
import json
import sys
from pathlib import Path
from datetime import datetime

try:
    import anthropic
except ImportError:
    print("Error: anthropic package not installed.")
    print("Run: pip install anthropic")
    sys.exit(1)


# ── Config ────────────────────────────────────────────────────────────────────

RUNNER_DIR = Path(__file__).parent
ROOT_DIR = RUNNER_DIR.parent
PHASES_DIR = ROOT_DIR / "agent" / "phases"
TEMPLATES_DIR = ROOT_DIR / "agent" / "output-templates"

with open(RUNNER_DIR / "config.json") as f:
    config = json.load(f)

MODEL = config.get("model", "claude-sonnet-4-6")
OUTPUT_DIR = Path(config.get("output_dir", "."))
MAX_TOKENS = config.get("max_tokens", 8096)


# ── Helpers ───────────────────────────────────────────────────────────────────

def load_phase(phase_file: str) -> str:
    path = PHASES_DIR / phase_file
    return path.read_text()


def load_template(template_file: str) -> str:
    path = TEMPLATES_DIR / template_file
    return path.read_text()


def print_separator(title: str = ""):
    width = 60
    print("\n" + "─" * width)
    if title:
        print(f"  {title}")
        print("─" * width)


def ask_user(prompt: str) -> str:
    print(f"\n{prompt}")
    print("(Type your response below. Press Enter twice when done.)\n")
    lines = []
    while True:
        line = input()
        if line == "" and lines and lines[-1] == "":
            break
        lines.append(line)
    return "\n".join(lines).strip()


def run_phase(
    client: anthropic.Anthropic,
    system_prompt: str,
    conversation: list[dict],
    phase_name: str
) -> tuple[str, list[dict]]:
    """Run a single phase with multi-turn conversation support."""

    print_separator(f"Phase: {phase_name}")

    # Initial call
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system_prompt,
        messages=conversation
    )

    assistant_message = response.content[0].text
    conversation.append({"role": "assistant", "content": assistant_message})

    print(f"\n{assistant_message}\n")

    # Multi-turn loop for this phase
    while True:
        user_input = ask_user("Your response (or type 'done' to advance to next phase):")

        if user_input.lower() in ("done", "next", "proceed", "continue"):
            break

        conversation.append({"role": "user", "content": user_input})

        response = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=system_prompt,
            messages=conversation
        )

        assistant_message = response.content[0].text
        conversation.append({"role": "assistant", "content": assistant_message})
        print(f"\n{assistant_message}\n")

    # Extract the last assistant message as the phase output
    last_assistant = next(
        m["content"] for m in reversed(conversation)
        if m["role"] == "assistant"
    )

    return last_assistant, conversation


def save_output(project_name: str, content: str, phase: str):
    """Save phase output to a file for review."""
    safe_name = project_name.lower().replace(" ", "-")
    out_dir = OUTPUT_DIR / f"{safe_name}-agents" / ".rpi-meta"
    out_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    filename = out_dir / f"{phase}-output-{timestamp}.md"
    filename.write_text(content)
    print(f"\n[Saved {phase} output to {filename}]")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Error: ANTHROPIC_API_KEY environment variable not set.")
        sys.exit(1)

    client = anthropic.Anthropic(api_key=api_key)

    print_separator()
    print("  RPI Meta-Agent")
    print("  Generates a context-engineered agent architecture for your project.")
    print_separator()

    # ── Phase 1: Research ──────────────────────────────────────────────────────

    phase1_system = load_phase("01-research.md")

    # Seed the conversation with a kickoff message
    conversation_p1 = [
        {"role": "user", "content": "I'm ready to design the agent architecture for my project. Please begin."}
    ]

    research_output, conversation_p1 = run_phase(
        client, phase1_system, conversation_p1, "Research"
    )

    # Ask user to confirm the research artifact
    print_separator("Research Complete")
    print("Review the research artifact above.")
    confirmed = ask_user("Type 'confirm' to proceed to planning, or describe any changes needed:")

    if confirmed.lower() != "confirm":
        # One more round to incorporate changes
        conversation_p1.append({"role": "user", "content": confirmed})
        response = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=phase1_system,
            messages=conversation_p1
        )
        research_output = response.content[0].text
        conversation_p1.append({"role": "assistant", "content": research_output})
        print(f"\n{research_output}\n")

    # Extract project name from the artifact for file naming
    project_name = "project"
    for line in research_output.splitlines():
        if line.startswith("Project:"):
            project_name = line.replace("Project:", "").strip()
            break

    save_output(project_name, research_output, "01-research")

    # ── Phase 2: Plan ──────────────────────────────────────────────────────────

    phase2_system = load_phase("02-plan.md")

    # Seed Phase 2 with only the research artifact
    conversation_p2 = [
        {"role": "user", "content": f"Here is the confirmed research artifact:\n\n{research_output}\n\nPlease generate the architecture plan."}
    ]

    plan_output, conversation_p2 = run_phase(
        client, phase2_system, conversation_p2, "Plan"
    )

    save_output(project_name, plan_output, "02-plan")

    # ── Phase 3: Implement ─────────────────────────────────────────────────────

    phase3_system = load_phase("03-implement.md")

    # Load templates to give Phase 3 the output formats
    readme_template = load_template("readme-template.md")
    compaction_template = load_template("compaction-template.md")
    diagram_template = load_template("diagram-template.md")

    conversation_p3 = [
        {
            "role": "user",
            "content": (
                f"Here is the architecture plan:\n\n{plan_output}\n\n"
                f"Here are the output templates to use:\n\n"
                f"README TEMPLATE:\n{readme_template}\n\n"
                f"COMPACTION TEMPLATE:\n{compaction_template}\n\n"
                f"DIAGRAM TEMPLATE:\n{diagram_template}\n\n"
                f"Please generate all files now. Output each file clearly labeled with its path."
            )
        }
    ]

    print_separator("Phase: Implement")
    print("Generating all files... (this may take a moment)\n")

    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=phase3_system,
        messages=conversation_p3
    )

    implement_output = response.content[0].text
    print(implement_output)

    save_output(project_name, implement_output, "03-implement")

    # ── Done ───────────────────────────────────────────────────────────────────

    print_separator("Complete")
    print(f"  Project: {project_name}")
    print(f"  All phase outputs saved to: {OUTPUT_DIR}/{project_name.lower().replace(' ', '-')}-agents/.rpi-meta/")
    print()
    print("  Next steps:")
    print("  1. Review the generated file content in the implement output")
    print("  2. Create the files manually or parse the output with your preferred tooling")
    print("  3. Replace tool.stub files with your framework's implementation")
    print("  4. Seed your first session with compaction-artifact.md")
    print_separator()


if __name__ == "__main__":
    main()
