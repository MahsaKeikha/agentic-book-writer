# F01 | Agentic Book Writer | Multi-Agent Reference Implementation

Agentic Book Writer is a practical multi-agent reference architecture for planning, researching, drafting, editing, validating, and preparing long-form book chapters for release. The repository is designed to show how a writing workflow can be decomposed into specialized roles that collaborate through shared state, explicit tools, reusable prompts, and a final ship gate rather than relying on one monolithic process.

This repository is part of the Agentic AI Library and is intended for engineers, researchers, educators, and developers studying or adapting multi-agent system design.

## What the system does

The system takes a chapter objective and project context, then coordinates a sequence of specialized agents to turn that objective into a structured chapter package. The workflow can inspect the project outline, collect research notes, draft content, perform editorial and consistency passes, check terminology and word-count constraints, and prepare the chapter for a final release decision.

The architecture separates generation from review. Drafting agents do not implicitly approve their own work, and the final production step is expected to respect the repository's edit and ship-gate checklists.

## Multi-agent architecture

The implementation contains six specialized agents:

1. **Outline Agent**
   - Reads the project outline and chapter context.
   - Identifies the chapter's structural role in the larger book.
   - Produces or refines a working chapter plan.
   - Helps preserve logical progression across sections.

2. **Research Agent**
   - Collects and organizes chapter-specific research notes.
   - Keeps supporting material separate from prose generation.
   - Works with the project research log and note files.

3. **Draft Agent**
   - Produces the main chapter draft from the approved outline and research context.
   - Uses the project style guide and configured writing defaults.
   - Focuses on complete chapter construction rather than final polishing.

4. **Editor Agent**
   - Performs a dedicated editorial pass after drafting.
   - Improves clarity, structure, pacing, repetition, and readability.
   - Uses the edit checklist as an explicit review reference.

5. **Consistency Agent**
   - Checks terminology, glossary usage, continuity, and consistency with project-level material.
   - Helps detect contradictions between the chapter and the broader manuscript context.

6. **Production Agent**
   - Prepares the chapter for release.
   - Applies production-oriented checks and the ship gate.
   - Keeps final packaging distinct from drafting and editing.

## How the agents collaborate

The orchestration flow is intentionally sequential because each stage depends on artifacts produced by the previous stage:

```text
Project context
    |
    v
Outline Agent
    |
    v
Research Agent
    |
    v
Draft Agent
    |
    v
Editor Agent
    |
    v
Consistency Agent
    |
    v
Production Agent
    |
    v
Ship gate / chapter package
```

The separation of responsibilities makes it easier to inspect failures, replace one agent without redesigning the entire workflow, and add domain-specific review stages later.

## Shared state and memory

`memory.py` provides project memory used across the workflow. The design distinguishes short-lived execution context from persistent book-level information such as outlines, terminology, style rules, research notes, and existing chapter material.

A production adaptation can replace the local memory implementation with a database, document store, vector store, or other persistence layer while preserving the same agent boundaries.

## Tool layer

The `tools/` directory exposes deterministic utilities that agents can use instead of embedding every operation inside prompts.

Current tool categories include:

- `file_tools.py` for reading and writing project files.
- `outline_tools.py` for outline parsing and structural operations.
- `glossary_tools.py` for terminology and glossary checks.
- `wordcount_tools.py` for deterministic word-count validation.
- `diff_tools.py` for comparing revisions.
- `checklist_tools.py` for applying explicit editorial and ship-gate criteria.

This separation is important in multi-agent design because tools provide inspectable, testable operations while agents remain responsible for higher-level reasoning and role-specific decisions.

## Repository structure

```text
agentic-book-writer/
├── agents/
│   ├── base.py
│   ├── outline_agent.py
│   ├── research_agent.py
│   ├── draft_agent.py
│   ├── editor_agent.py
│   ├── consistency_agent.py
│   └── production_agent.py
├── tools/
│   ├── file_tools.py
│   ├── outline_tools.py
│   ├── glossary_tools.py
│   ├── wordcount_tools.py
│   ├── diff_tools.py
│   └── checklist_tools.py
├── checklists/
│   ├── edit_pass.md
│   └── ship_gate.md
├── examples/sample_book/
│   ├── outline.md
│   ├── style_guide.md
│   ├── glossary.md
│   ├── notes/
│   ├── chapters/
│   └── exports/
├── config.py
├── memory.py
├── llm_client.py
├── orchestrator.py
└── run_chapter.py
```

## Inputs

A typical chapter run depends on four classes of input:

- **Chapter identifier**: the chapter being processed.
- **Book outline**: the structural definition of the book and chapter.
- **Style guide**: voice, tone, formatting, and writing constraints.
- **Project memory**: notes, glossary terms, research material, and existing manuscript context.

The sample project under `examples/sample_book/` demonstrates the expected file organization.

## Outputs

A run can produce or update artifacts such as:

- chapter outlines,
- research notes,
- draft chapter text,
- edited revisions,
- consistency findings,
- glossary checks,
- word-count checks,
- revision differences,
- production-ready chapter files,
- ship-gate results.

Exact output behavior depends on the configured mode and project files.

## Quick start

Clone the repository and run the included sample chapter in offline mode:

```bash
python run_chapter.py --chapter 10 --mode offline
```

Offline mode uses deterministic stand-ins so the orchestration and tool flow can be studied without requiring an external model provider.

For live model calls, install the optional Anthropic dependency:

```bash
pip install anthropic
```

Then set the provider credential in your environment:

```bash
export ANTHROPIC_API_KEY="your-key"
```

Run the chapter again in the mode supported by `run_chapter.py` and the current configuration.

## Configuration

`config.py` centralizes model settings, paths, and project defaults. Before adapting the repository to another book project, review this file together with the sample project's `outline.md`, `style_guide.md`, and glossary.

A useful adaptation pattern is to keep workflow code unchanged while replacing only project content and configuration.

## Example project

The repository includes `examples/sample_book/`, which provides a compact working reference with:

- an outline,
- a style guide,
- a glossary,
- chapter notes,
- a research log,
- a chapter file,
- an export stub.

This sample is intended to show how persistent book context is organized around the agents.

## Human review and release boundary

This system is best treated as an authoring and editorial workflow, not as an autonomous publishing authority.

The included edit and ship-gate checklists provide explicit review points before a chapter is considered ready. For real publishing workflows, a human author, editor, or responsible project owner should review factual claims, citations, permissions, voice, legal or reputational risk, and final release status.

## Failure handling

Because the workflow is decomposed into stages, failures can be isolated to the stage that produced them. Recommended handling patterns include:

- stop the workflow when a required source file is missing,
- preserve intermediate artifacts for inspection,
- avoid silently skipping checklist failures,
- rerun only the affected stage after corrections,
- record material revisions through diff tooling,
- require review before replacing approved manuscript content.

A production implementation can add explicit retry policies, structured error objects, audit logs, and checkpoint persistence around the existing orchestrator.

## Why this is a multi-agent system

The design is intentionally not a single prompt that asks one model to "write a chapter." Each role has a distinct objective, artifact boundary, and review responsibility. This enables:

- clearer separation of concerns,
- more inspectable decision paths,
- targeted evaluation by role,
- safer revision workflows,
- easier substitution of models or tools,
- domain-specific extensions without rebuilding the whole system.

## Extending the architecture

Common extensions include:

- citation-verification agents,
- fact-checking agents,
- sensitivity or legal review,
- developmental editing,
- genre-specific style agents,
- source-quality scoring,
- retrieval over a larger manuscript corpus,
- versioned approval workflows,
- publisher-specific export stages.

When adding agents, keep their responsibility narrow and make the artifact passed to the next stage explicit.

## Testing and evaluation

For a serious adaptation, evaluate both individual agents and the complete workflow. Useful evaluation dimensions include:

- structural adherence to the approved outline,
- factual support and citation quality,
- style-guide adherence,
- continuity with prior chapters,
- glossary consistency,
- revision quality,
- ship-gate pass/fail behavior,
- reproducibility of deterministic tool operations.

Evaluation should distinguish writing quality from release readiness. A fluent draft can still fail consistency, evidence, or production checks.

## Appropriate use

This repository is suitable as a reference for:

- multi-agent orchestration design,
- long-form content pipelines,
- role decomposition,
- shared-memory patterns,
- deterministic tool integration,
- editorial review gates,
- offline versus live model execution.

It is not a substitute for professional editorial, legal, factual, or publishing review when those are required by the project.

## Reference use

Researchers, students, and engineers can use this repository as a concrete example of a staged multi-agent authoring architecture. When adapting it, preserve the separation between planning, research, drafting, editing, consistency review, and production rather than collapsing the workflow into a single agent.

## Related library

F01 is part of the broader **Agentic AI Library**, a collection of domain-specific multi-agent reference architectures covering engineering, research, healthcare, robotics, operations, compliance, education, and other applied domains.
