# Governance

`pawprint` exists to keep the Aploy Pawprint worker identity + behavior boundary specification small, stable, and easy to understand.

## Maintainer standard

Maintainers should protect these rules:

- the public Pawprint stays minimal
- new fields are added only when they clearly improve the Pawprint worker card
- execution and platform concerns stay out of the public Pawprint shape
- examples stay understandable for non-expert developers

## Change bar

A change is in scope when it improves:

- clarity of the Pawprint worker card
- consistency of field names
- readability of examples
- packaging of the schema assets

A change is out of scope when it tries to move execution complexity, platform policy, or integration wiring into the public Pawprint shape.
