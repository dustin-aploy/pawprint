# Pawprint

`pawprint` is the contract/schema layer only.

Contents:

- `schemas/`: public schema files
- `examples/`: worker-card examples
- `src/pawprint/`: packaged schema/example assets
- `docs/validation.md`: packaging and validation notes
- `docs/protected_skills.md`: skill-protection schema notes

This repo does not contain runtime logic and does not depend on `pawly` or `pawly-cloud`.

It may include lightweight developer tooling for schema validation, but runtime loading and conversion stay in `pawly`.

Dependency direction:

- `pawprint` depends on nobody in the split set.
- `pawly` depends on `pawprint`.
- `pawly-cloud` depends on `pawly` and `pawprint`.

That means `pawprint` is the public source of truth for the contract, while runtime behavior stays downstream.

## Install

PyPI package name is `pawly-pawprint` (the import name remains `pawprint`).
Do **not** run `pip install pawprint` — that name is used by an unrelated project on PyPI.

From PyPI (after release):

```bash
pip install pawly-pawprint
```

From GitHub:

```bash
pip install "git+https://github.com/dustin-aploy/pawprint.git"
```

From a local checkout of this repository:

```bash
pip install -e .
```

## Validate A Pawprint

After install:

```bash
pawprint-validate ./examples/basic_worker.yaml
```

Or:

```bash
python -m pawprint.validate ./examples/basic_worker.yaml
```

This only validates the declarative document against the public Pawprint schema.
Runtime loading and conversion into executable config stay in `pawly`.

## Generated Skill Action Tables

Pawprint also accepts the compact form generated from a SkillService registry:

```yaml
skills:
  customer-support:
    get_order_status: allow
    issue_refund: smart
    export_customer_data: block
```

Each action has exactly one decision: `block`, `review`, `allow`, or `smart`.
New generated actions should start as `block` until a user selects another value.

## Skill Protection Metadata

Pawprint may optionally declare a small `skill` object for skill-protection and paid protected skill metadata:

- `skill.protection`
- `skill.license`

This schema declares protection intent only. It does not implement cloud enforcement, prompt shielding, no-train routing, export controls, watermarking, or anti-extraction systems.

See `docs/protected_skills.md` for the schema, defaults, and examples.

## Relationship To Pawly

`pawly` uses `pawprint` as input. Developers write JSON or YAML that matches this schema, validate it here, then hand that document to `pawly` at runtime.
