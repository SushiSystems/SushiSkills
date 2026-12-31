# Settings of a Sushi repository

Read when you set or check `tools/settings.py` of a Sushi repository. `tools/README.md` says
what each constant does.

| Constant | Value |
| --- | --- |
| `K_TOOLING_PACKAGE` | `"sushicore"` |
| `K_TOOLING_MINIMUM_VERSION` | the lowest sushicore release the repository's `cli/pyproject.toml` requires, which the settings run reads there; `check_sushicore_pin` compares the two |
| `K_TOOLING_SIBLING_SOURCE` | `"sushicore/source"` |
| `K_LICENSE_HOLDER` | `"Mustafa Garip & Sushi Systems"` |
| `K_LICENSE_COMPANY` | `"Sushi Systems"` |
| `K_LICENSE_SITE` | `"https://sushisystems.io"` |
| `K_LICENSE_PROJECT` | the product name the licence block's project row writes, such as `"SushiCore"`. Unset, the checker takes the repository's root folder name. The settings run never writes it, since the manifest's `name` is lower case; when it is missing, the run reports it and you set it by hand |
| `K_LICENSE_OPEN_LINES`, `K_LICENSE_CLOSED_LINES`, `K_LICENSE_OPEN_BOX_LINES`, `K_LICENSE_CLOSED_BOX_LINES` | the rows of the `sushisystems-licence` skill |
| `K_MODULE_MANIFEST` | `"sushi-module.toml"` in a module; not written elsewhere |
| `K_MODULE_DEPENDENCY_FILE` | `"cli/sushistack.deps.toml"` |
| `K_MODULE_HEADINGS` | `("## Standalone", "## With SushiHub")` |
| `K_MODULE_WORKSPACE_READ` | the pattern of the hub commands, `SUSHISTACK_HOME`, `.sushistack` and `workspace.toml` |
| `K_TEST_TIMES` | the seconds a `small`, a `medium` and a `large` test and a pre-merge run may take, as "Budgets" in `testing` gives them |
| `K_LOGGER_NAMESPACE`, `K_LOGGER_C_PREFIX`, `K_LOGGER_MACRO_PREFIX` | `"SushiLog"`, `"sl_"`, `"SL"` in every repository except SushiLog, the one whose manifest gives `name = "sushilog"`; the settings run writes none of the three there |
