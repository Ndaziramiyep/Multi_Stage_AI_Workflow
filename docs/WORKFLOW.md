# Workflow: Multi-Stage AI Workflow Across UX Types

## Problem

Turn a plain-English feature request ("tasks need priorities and due
dates") into implemented, tested code — without a human manually writing
the spec, the implementation, and the tests by hand.

## Diagram

```mermaid
flowchart LR
    A["Human\nplain-English request"] --> B

    subgraph Stage1["Stage 1 - Chat-based AI\n(ChatGPT / Gemini Chat / Claude Chat)"]
        B["Prompt: describe feature"] --> C["Output: output-spec.json\nfunctions, validation rules, edge cases"]
    end

    C --> D

    subgraph Stage2["Stage 2 - IDE-based AI\n(VS Code + Copilot / Cursor)"]
        D["Prompt: implement spec.json"] --> E["Output: task_manager.py\nworking implementation"]
    end

    E --> F

    subgraph Stage3["Stage 3 - CLI-based AI\n(Claude Code CLI / Gemini CLI)"]
        F["Prompt: write + run tests from spec"] --> G["Output: test_task_manager.py\n+ validation_report.md"]
    end

    G --> H["run_workflow.py\nchains all three stages,\nreports one pass/fail result"]
```

## Step-by-step

1. **Stage 1 — Chat-based AI** (`stage1-chat/`)
   The exact prompt in `prompt.txt` is pasted into any chat AI tool. The
   AI returns a strict JSON spec (`output-spec.json`) describing every
   function, its validation rules, return shape, errors, and the edge
   cases an implementation must handle. This is the hand-off contract —
   plain data, no tool-specific format.

2. **Stage 2 — IDE-based AI** (`stage2-ide/`)
   `output-spec.json` is opened in the IDE (or attached as context) and
   the prompt in `prompt.txt` is given to the IDE's AI assistant. It
   generates `task_manager.py`, a real implementation integrated into
   the codebase, following the spec's signatures and validation rules
   exactly.

3. **Stage 3 — CLI-based AI** (`stage3-cli/`)
   A CLI AI tool is given both the spec and the implementation, and the
   prompt in `prompt.txt` asks it to write pytest tests for every edge
   case in the spec, run them, and fix the implementation (not the
   tests) until everything passes. The real run output is saved in
   `validation_report.md`.

4. **Chaining** (`run_workflow.py`)
   A small, dependency-free Python script re-validates the whole chain
   in one command: it confirms the spec is well-formed, confirms the
   implementation satisfies the spec's function list, then runs the
   Stage 3 tests and prints a single pass/fail summary. This is what
   removes the manual effort of checking each stage by hand every time
   any artifact changes.

## Why this is tool-agnostic

Each stage only depends on its **input/output artifact** (a JSON file, a
`.py` file, a test report) — never on a specific vendor. Any chat AI can
produce the Stage 1 JSON, any IDE assistant can produce the Stage 2 code,
and any CLI AI (or plain `pytest`) can run Stage 3. Swapping ChatGPT for
Gemini Chat, or Copilot for Cursor, changes nothing downstream.
