# Seed Data

Physical seed files are intentionally not required for this demo package.

The Lakeflow medallion pipeline uses inline SQL seed rows embedded in the Bronze table YAML files under:

```text
resources/pipelines/config/bronze/
```

This keeps the take-home package portable and lets reviewers run the config-driven pipeline without uploading separate CSV or JSON files first.
