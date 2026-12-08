# Releasing `tenelis` to PyPI

Pushing a version tag publishes the package. `.github/workflows/release.yml` then:

1. checks that the tag (`v1.2.3`) matches `version` in `pyproject.toml`, and stops otherwise;
2. runs the full CI (lint, types, sync-code check, tests on Python 3.10–3.15, macOS and Windows);
3. builds the wheel and source distribution and runs `twine check --strict`;
4. publishes them to PyPI with Trusted Publishing (no API token is stored anywhere);
5. creates a GitHub release with that version's `CHANGELOG.md` section and the built files.

## Every release

```bash
# 0. if the API changed: refresh the spec copy and the generated models
cp ../../docs/openapi.json openapi.json && python3 scripts/generate_models.py
# 1. bump `version` in pyproject.toml and add a "## 1.2.3 (YYYY-MM-DD)" section to CHANGELOG.md
git commit -am "Release 1.2.3"
git push origin main
# 2. tag and push the tag: this starts the release
git tag v1.2.3
git push origin v1.2.3
```

A version can be uploaded to PyPI only once, even if it is later deleted, so fix a failed or wrong release with a new version, never by re-tagging the old one. Tags like `v1.3.0rc1` publish pre-releases (pip installs them only with `--pre`).

## One-time setup

1. **GitHub repository.** Create it (for example `caudena/tenelis-python`) and push `main`.
2. **GitHub environment.** In the repository: Settings → Environments → New environment, named `pypi`. Optionally add required reviewers so each release waits for an approval before publishing, and limit deployments to tags matching `v*`.
3. **PyPI trusted publisher.** Sign in to PyPI and open Account settings → Publishing (https://pypi.org/manage/account/publishing/). Because `tenelis` does not exist on PyPI yet, add a *pending publisher*:
   - PyPI project name: `tenelis`
   - Owner: the GitHub organisation or user (for example `caudena`)
   - Repository name: the repository from step 1 (for example `tenelis-python`)
   - Workflow name: `release.yml`
   - Environment name: `pypi`

   The first successful release creates the project on PyPI and turns the pending publisher into a normal one. Enable two-factor authentication on the PyPI account if it isn't on already.

The workflow name, environment name and repository must match exactly; if one changes, update the trusted publisher on PyPI too.
