# Contributing

**Product scope: [OSS].**

`pawprint` is the schema for declaring agent action boundaries.

Keep contributions small, readable, and developer-friendly.

## Focus

Changes here should improve one of these areas:

- the Pawprint worker card schema in `schemas/pawprint.schema.json`
- the basic example in `examples/basic_worker.yaml`
- concise documentation for writing and understanding Pawprint worker cards

## Rules

1. Keep the Pawprint worker card minimal.
2. Prefer human-readable fields over clever abstraction.
3. Do not add execution wiring or adapter-specific configuration to the card.
4. Keep the public schema focused on portable declarations.

## Checklist

Before opening a change:

1. Update the schema files under `schemas/`.
2. Update `examples/basic_worker.yaml` if the public Pawprint shape changed.
3. Update `README.md` if the developer-facing explanation changed.
