# Contributing

`pawprint` is the home of the Aploy Pawprint worker identity + behavior boundary specification.

Keep contributions small, readable, and developer-friendly.

## Focus

Changes here should improve one of these areas:

- the Pawprint worker card schema in `schemas/pawprint.schema.json`
- the basic example in `examples/basic_worker.yaml`
- concise documentation for writing and understanding Pawprint worker cards

## Rules

1. Keep the Pawprint worker card minimal.
2. Prefer human-readable fields over clever abstraction.
3. Do not add execution wiring, adapter config, or platform policy fields to the card.
4. Keep internal schemas marked for internal use only.

## Checklist

Before opening a change:

1. Update the schema files under `schemas/`.
2. Update `examples/basic_worker.yaml` if the public Pawprint shape changed.
3. Update `README.md` if the developer-facing explanation changed.
