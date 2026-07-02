# Validation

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
- does not create runtime config objects
- does not replace `pawly.load_pawprint_file(...)`

Runtime boundary:

- `pawprint` owns declarative schema validation
- `pawly` owns runtime loading, parsing, and conversion into internal `PawprintConfig`

Protected skill boundary:

- `pawprint` can declare `skill.protection` and `skill.license`
- `pawprint` does not enforce cloud-grade protection behavior
- runtime enforcement is implementation-dependent
