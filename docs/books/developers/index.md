# Contribution and development

Start with the [development workflow](development_workflow.md) to create a
branch on your fork and submit a pull request. The [project setup guide](project_setup.md)
covers uv, the development environment and pre-commit hooks.

Read the [coding guidelines](coding_guidelines.md) for examples of how to test
and document your changes.

If you also want to run the custom life cycle assessment model (which requires a valid
ecoinvent license), install the extra dependencies with this command:

```bash
uv sync --extra lca
```
