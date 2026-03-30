# Content OS Schema

## Purpose
This is the content object model for the dashboard/app. Keep it simple enough for a markdown MVP, but structured enough for Notion, Airtable, or Supabase later.

## Core Object: `content_item`

### Required fields
- `id`: unique ID, e.g. `co_20260330_001`
- `title`: working title
- `pillar`: spirituality | filmmaking | martial_arts | entrepreneurship | build_in_public | survival | other
- `objective`: reach | engagement | authority | lead_gen | community | launch
- `status`: captured | distilled | drafted | review | approved | scheduled | posted | analyzed | archived | needs_revision | on_hold | rejected
- `risk_level`: low | medium | high | restricted
- `source_type`: notebooklm | youtube | workspace_note | voice_note | web | original_idea | project_update
- `owner`: usually Osho
- `created_at`
- `updated_at`

### Source fields
- `source_title`
- `source_url`
- `source_author`
- `source_date`
- `source_excerpt`
- `source_confidence`: low | medium | high
- `needs_verification`: true | false

### Strategy fields
- `audience`
- `persona_angle`: teacher | storyteller | builder | operator | commentator
- `content_format`: short_video | long_video | caption_post | thread | carousel | image_post | newsletter | script
- `platform_targets`: array of platforms
- `series_name`: optional
- `campaign_name`: optional
- `primary_cta`
- `secondary_cta`

### Draft fields
- `hook`
- `thesis`
- `body`
- `cta`
- `caption`
- `script`
- `visual_brief`
- `asset_refs`: array of file links/IDs
- `hashtags`: array

### Workflow fields
- `approved_by`
- `approved_at`
- `approval_notes`
- `scheduled_for`
- `posted_at`
- `publish_links`: array
- `rejection_reason`
- `revision_notes`

### Performance fields
- `views`
- `likes`
- `comments`
- `shares`
- `saves`
- `clicks`
- `watch_time`
- `performance_notes`
- `reuse_score`: 1-5

## Supporting Objects

### `research_note`
Use for source distillation before drafting.
- `id`
- `title`
- `pillar`
- `source_type`
- `source_url`
- `summary`
- `key_points`: array
- `claim_bank`: array
- `quote_bank`: array
- `hook_candidates`: array
- `risk_flags`: array
- `created_at`

### `approval_event`
Track decisions, not just current state.
- `id`
- `content_item_id`
- `decision`: approved | rejected | revise | hold
- `decision_by`
- `decision_at`
- `notes`
- `risk_level_at_review`

### `publish_event`
Track each platform delivery separately.
- `id`
- `content_item_id`
- `platform`
- `scheduled_for`
- `published_at`
- `post_url`
- `publish_status`: pending | scheduled | posted | failed
- `failure_reason`

## MVP Table View
If building the first dashboard, show these columns first:
- title
- pillar
- objective
- status
- risk_level
- content_format
- platform_targets
- needs_verification
- approved_at
- scheduled_for
- posted_at

## Recommended Relationships
- one `research_note` can create many `content_item`s
- one `content_item` can have many `approval_event`s
- one `content_item` can have many `publish_event`s

## Example Content Item
```json
{
  "id": "co_20260330_001",
  "title": "Why discipline beats motivation",
  "pillar": "martial_arts",
  "objective": "authority",
  "status": "review",
  "risk_level": "low",
  "source_type": "original_idea",
  "owner": "Osho",
  "audience": "young African creators building discipline",
  "persona_angle": "teacher",
  "content_format": "short_video",
  "platform_targets": ["instagram", "tiktok", "youtube_shorts"],
  "hook": "Motivation leaves. Discipline reports to work.",
  "thesis": "Consistency is a system, not a mood.",
  "script": "Stop waiting to feel ready...",
  "primary_cta": "Follow for disciplined creator systems",
  "needs_verification": false,
  "created_at": "2026-03-30T04:00:00+03:00",
  "updated_at": "2026-03-30T04:20:00+03:00"
}
```

## Design Rules
- Separate source truth from publish copy
- Separate approval history from current status
- Support one idea becoming many platform variants
- Never assume a source claim is verified just because it came from AI or YouTube
