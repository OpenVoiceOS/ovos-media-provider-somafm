# AGENTS.md

`ovos-media-provider-somafm` is an OpenVoiceOS `MediaProvider` plugin for the radio channels of SomaFM.
The OCP pipeline loads it from the entry point group `opm.media.provider` and calls `search()`.

## Map

| Path | Content |
|---|---|
| `ovos_media_provider_somafm/__init__.py` | The whole plugin: class `SomaFMMediaProvider` |
| `ovos_media_provider_somafm/locale/<lang>/` | `somafm.voc` (service name) and `radio.voc` (radio words) |
| `ovos_media_provider_somafm/version.py` | The version. The release workflow writes it: do not edit it. |
| `pyproject.toml` | Metadata, dependencies, entry point, package data |
| `test/test_provider.py` | Media types, match, `max_results`, errors |
| `test/test_service_name.py` | Titles that name SomaFM, and the scores |
| `docs/` | User and developer pages, and `check_examples.py` |

## Commands

Install with the test extra, then run the tests:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/python -m pytest test/
```

Run the lint check of `lint.yml`:

```bash
uvx ruff@0.15.22 check .
```

The value `RUFF` in the `lint.yml` of `OpenVoiceOS/gh-automations` sets the ruff release of the CI.
Use the same release.

Check the tables of the documentation against the source:

```bash
python3 docs/check_examples.py
```

## CI

The workflows in `.github/workflows/` call the shared workflows of `OpenVoiceOS/gh-automations`.

| Workflow file | Check |
|---|---|
| `build_tests.yml` | Build, install with `[test]`, run `test/` |
| `coverage.yml` | Run `test/` with coverage |
| `lint.yml` | `ruff check .`, which only reports, and `actionlint` on `.github/workflows/`, which fails the job |
| `license_tests.yml` | Licenses of the dependencies |
| `pip_audit.yml` | Known vulnerabilities of the dependencies |
| `repo-health.yml` | Repository health |
| `release-preview.yml` | Release preview on a pull request |
| `release_workflow.yml` | Alpha release after a merge to `dev` |

## Rules that the tests enforce

- A search for a media type other than radio, music or generic returns `[]` and does not call `get_stations`.
- An error from `get_stations` gives `[]`, not an exception.
- `search()` accepts all the context arguments of the pipeline.
- A title that names SomaFM gives the score 0.9.
- A request without a title has no score from the plugin.
- The unit tests replace `get_stations`, so they need no network.

## Rules for a change

- Start each branch from `dev`.
- Keep the word lists in `locale/`. Each `.voc` file is package data.
- Keep the tables in `docs/` and the README equal to the source.
