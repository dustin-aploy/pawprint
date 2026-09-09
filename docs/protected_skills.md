# Skill Protection Metadata

**Product scope: [OSS].** Pawprint declares metadata; Cloud entitlement is enforced elsewhere.

Pawprint supports a small optional `skill` object for declaring skill-protection intent.

The schema is intentionally small to minimize developer workload.

## What this means

- `open`: normal skill, no special protection.
- `protected`: raw prompt and examples should not be exposed to model context by default.
- `vault`: highest protection level for skills that need stricter handling.

Pawprint declares intent only. The application that loads a Pawprint decides
which runtime controls apply.

## Schema

```yaml
skill:
  protection:
    level: open | protected | vault
    raw_prompt_visible_to_model: boolean
    examples_visible_to_model: boolean
    allow_prompt_export: boolean
    allow_training_use: boolean
    allow_distillation: boolean
    require_no_train_route: boolean
    watermark_outputs: boolean
    monitor_extraction: boolean
    max_calls_per_user_per_day: optional number
  license:
    type: string
    attribution_required: boolean
```

No additional protection or license fields are defined in Pawprint.

## Defaults

If `skill.protection` is missing, Pawprint treats protection intent as open:

```yaml
protection:
  level: open
  raw_prompt_visible_to_model: true
  examples_visible_to_model: true
  allow_prompt_export: true
  allow_training_use: false
  allow_distillation: false
  require_no_train_route: false
  watermark_outputs: false
  monitor_extraction: false
```

Recommended protected defaults:

```yaml
protection:
  level: protected
  raw_prompt_visible_to_model: false
  examples_visible_to_model: false
  allow_prompt_export: false
  allow_training_use: false
  allow_distillation: false
  require_no_train_route: true
  watermark_outputs: true
  monitor_extraction: true
```

Recommended vault defaults:

```yaml
protection:
  level: vault
  raw_prompt_visible_to_model: false
  examples_visible_to_model: false
  allow_prompt_export: false
  allow_training_use: false
  allow_distillation: false
  require_no_train_route: true
  watermark_outputs: true
  monitor_extraction: true
  max_calls_per_user_per_day: 100
```

`pawprint.validate.apply_skill_defaults(...)` can be used to normalize these optional defaults in developer tooling.
