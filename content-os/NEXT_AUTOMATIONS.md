# Next Automations

## Goal
Move from manual content operations to safe semi-automation without losing approval control.

## Recommended Tooling Stack

### Phase 1: Stable manual system
Use now.
- Workspace markdown files for research and drafts
- Notion or Airtable as approval queue/calendar, if needed
- Manual posting or native schedulers

### Phase 2: Light workflow automation
Best first connectors:
- **YouTube intake:** transcript fetcher + metadata capture
- **Notion/Airtable/Supabase:** content database and approval queue
- **Google Drive / local storage:** asset references
- **Make.com or n8n:** orchestration and routing
- **Slack/Telegram/email notification:** approval alerts

### Phase 3: Publishing connectors
Add only after approval flow is reliable.
- **Meta Business Suite / Graph API:** Instagram + Facebook
- **YouTube API:** video metadata + publishing support
- **X API:** post/thread publishing if account access makes sense
- **LinkedIn API:** founder/build posts
- **TikTok:** use native scheduler or approved third-party tool first

## Recommended Connectors by Function

### Intake
- YouTube transcript API/tooling
- manual NotebookLM export/import
- web clipper/manual form for idea capture
- voice-note summary upload later

### Storage / State
- **Fastest:** Notion
- **Most scalable:** Supabase
- **Lowest friction MVP:** local markdown + JSON index

### Orchestration
- **n8n:** best if building a self-hosted modular workflow
- **Make.com:** fastest no-code path

### Notifications / Approval
- Telegram bot message with approve / revise / hold buttons
- or Notion view filtered to `status = review`

## Approval Gates
Do not automate past these gates.

### Gate 1: Draft completion
Before review, confirm:
- hook exists
- platform targets exist
- CTA exists
- source confidence is marked
- risk level is marked

### Gate 2: Human approval
Before scheduling, confirm:
- wording is final
- claims are acceptable
- assets are attached
- timing/platform choice is correct

### Gate 3: Publish validation
Before posting, confirm:
- token/account is healthy
- final variant matches platform rules
- any restricted/high-risk content still has explicit approval on record

## Phased Rollout

### Phase A — Manual posting, AI-assisted drafting
Implement first.
- intake -> draft -> review -> approve -> manual post
- success metric: consistent weekly output without losing quality

### Phase B — Approved scheduling only
Implement second.
- approved posts can be pushed to scheduler
- only low-risk and medium-risk posts eligible
- high-risk remains manual

### Phase C — Multi-platform fan-out
Implement third.
- one approved content item generates platform-specific variants
- each platform gets its own publish event and log
- failures notify instead of retrying blindly

### Phase D — Performance feedback loop
Implement fourth.
- pull back results
- identify best hooks, pillars, and formats
- recommend reuse and next-week themes automatically

## Safe Automation Policy
- Never auto-post unreviewed content
- Never let one approval unlock all future posts globally
- Keep platform access least-privilege
- Store tokens outside the repo
- Log every schedule/publish action
- High-risk categories always stay human-gated

## Recommended First Build Sequence
1. Finalize schema and status model
2. Create one approval queue view
3. Add YouTube intake workflow
4. Add NotebookLM manual import template
5. Add Telegram/Notion approval notifications
6. Add scheduling for approved low-risk posts
7. Add performance sync later

## Practical MVP Recommendation
If building this week:
- use local Content OS docs + templates as source of truth
- use Notion or Supabase for the dashboard
- use n8n for intake/notification glue
- keep posting manual until approval behavior is stable
