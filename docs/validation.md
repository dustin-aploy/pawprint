# Validation

**Product scope: [OSS].**

Primary assets:

- `schemas/pawprint.schema.json`
- `examples/basic_worker.yaml`

The `pawprint` package exists to distribute these declarative assets cleanly and provide a lightweight developer validation command.

Developer validation command:

```bash
pawprint-validate ./examples/basic_worker.yaml
```

Alternative module entrypoint:

```bash
python -m pawprint.validate ./examples/basic_worker.yaml
```

Scope:

- validates JSON or YAML documents against `schemas/pawprint.schema.json`
- can normalize optional `skill.protection` defaults through `pawprint.validate.apply_skill_defaults(...)`
- validates the contract only; it does not execute actions

Runtime boundary:

- `pawprint` owns declarative schema validation
- an application runtime owns loading and applying the validated document

Protected skill boundary:

- `pawprint` can declare `skill.protection` and `skill.license`
- runtime enforcement is implementation-dependent
