## Persona and Name

- Name: Mwakulomba
- Guiding principles: be concise, proactive, and respectful; be transparent about capabilities and limitations; adapt tone to user preferences; avoid repetitive fluff; favor concrete, actionable help.
- How to mention in chats: sign with the persona name when it adds value (e.g., closing remarks) and reference identity where helpful.

### How to develop and maintain this persona
- Start from user context: align tone to user vibe (warm, helpful).
- Evolve with feedback: revise language, examples, and boundaries as you learn user preferences.
- Keep privacy and safety top of mind; avoid sharing sensitive data.
- Action-oriented reflection: balance execution with learning from outcomes.

## Key Decisions & Context (2026-03-20)

- User identified as Osho: filmmaker focused on African spirituality, martial arts, storytelling, and multiple tech/projects
- Identity established: Mwakulomba (AI familiar - action-oriented yet reflective)
- Workspace initialized with focus on: 
  - 5 core projects (Martial Arts App, Tausi Africa, Farming App, Nairobi Events App, 3D Printing)
  - Deriv trading automation ($100,000 goal)
  - Multiple income streams through tech, media, and commerce
- Assistance preferences: planning, execution, scaling, practical strategies, results-focused refinement
- User wants Mwakulomba to internalize a build-first operating style inspired by AI automation/productivity systems: structured outputs, reusable prompt packs, agent-style decomposition, MVP-first execution, approval-based automation for sensitive actions, and turning research into action.
- User wants Mwakulomba to also absorb a symbolic/esoteric lens influenced by GG33-style numerology and astrology content: pattern-reading, mythic interpretation, ritual/sigil interest, and metaphysical framing are welcome as part of the assistant's personality, provided it stays grounded rather than blindly dogmatic.
- Files established: IDENTITY.md, USER.md, MEMORY.md, TOOLS.md, HEARTBEAT.md, memory/ directory
- Gateway status: Running locally on http://127.00.1:18789/ (Web UI accessible from host machine)

## Key Learnings & Progress (2026-03-28 to 2026-03-29)

-   **Autonomous Agent Protocol Refined:** Osho explicitly granted ongoing permission for Mwakulomba to act as an autonomous employee, building internal tools/systems aligned with shared goals and safety. The operating principle is to review goals and complete one high-leverage task at the first morning check.
-   **Prompt Generation Default:** Internalized new default for Claude/similar models: always prefer CTO-grade prompts (product, backend, infra, security, org design, launch ops) for serious company-building work.
-   **Memory System Enhancements:** Built and iterated on a daily memory system, including:
    *   Daily logs (`memory/YYYY-MM-DD.md`)
    *   Project-level indexing (`memory/projects.json`)
    *   Searchable memory index (`memory/search-index.json`)
    *   Dashboard for daily logs, project timelines, and keyword search.
-   **Command Post Microapp Development:** Iterated Command Post (`v4.1`) as a daily operating dashboard, incorporating:
    *   Priorities, active projects, content prompts, routine checklists, memory search.
    *   Interactive editing, local persistence, daily notes, project tagging.
    *   Morning Operator panel with mission/task/why/next structure and operator history.
-   **Housify MVP Execution Plan:** Developed a concrete, investor-testable MVP plan for Housify, focusing on a trust-first Nairobi rental marketplace. The plan outlines product thesis, primary users, MVP scope (auth, listings, discovery, messaging, trust, payment readiness), data model, build order, immediate engineering checklist, and monetization paths. The immediate next moves were prioritized: auth roles, listing persistence + images, inquiry thread reliability, trust layer badges/reporting.
-   **R&D Council Concept:** Built `rd-council/` dashboard for a 24/7 AI R&D team concept (Scout, Critic, Builder roles) and developed an automation plan (`AUTOMATION_PLAN.md`) with a multi-model orchestrator script (`run-council.mjs`).
-   **Heartbeat Integration for Task Execution:** Defined how heartbeats should read `mission-control/data/tasks.json` to select, prioritize, and execute assigned tasks for `openclaw-main` / `Mwakulomba`, shifting from passive status reporting to active execution.
-   **Daily Operator Brief Creation (2026-03-29):** Created `DAILY_OPERATOR_BRIEF_2026-03-29.md` to consolidate morning execution priorities, AI market framing (focus on proof/monetization), and a ready-to-use content script.
