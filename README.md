# nomad-auto-upload-tables

A NOMAD Oasis plugin, developed by the Kuenneth Research Group, that automatically
guesses a schema/ontology for an uploaded Excel (`.xlsx`/`.xls`) or CSV
file, and lets the user review and correct that guess directly in NOMAD's
normal entry editor before the data is turned into structured, queryable
data.

## Getting started

New to the plugin? Walk through your first upload step by step:
**[docs/getting-started.md](docs/getting-started.md)** — screenshots and
instructions for uploading a CSV, correcting the plugin's guesses, and
getting a structured dataset in NOMAD.

## How it works

1. Drop any `.xlsx`/`.xls`/`.csv`/`.tsv` file into a NOMAD upload. A
   `TabularGuess` review entry is created automatically (`parsers/tabular_guess.py`).
2. For every column, propose:
   - a quantity name (`guessed_name`)
   - a data type (`guessed_type`: string/integer/float/boolean/datetime)
   - a unit, e.g. parsed out of headers like `"Temperature (K)"` or `"Pressure [Pa]"`
   - an ontology category (`category`): sample id, composition, temperature,
     pressure, time, mass, ... (see `CATEGORIES` in `guessing.py`)
   - a confidence score

   If an OpenAI-compatible chat completions endpoint is configured (`api_key`
   and `model` set, see below), an AI call (`ai_guessing.py`) makes this guess
   from the column headers/dtypes/sample values. Otherwise — or if that call
   fails for any reason (bad key, network, unparseable response) — it falls
   back to local heuristics (`guessing.py`: keyword matching against a small
   controlled vocabulary, pandas dtypes, unit regexes). The entry's
   `ai_assisted` flag records which path was taken.
3. Open the entry in the NOMAD GUI. Every guessed field is a normal
   ELN-editable form field — fix any wrong guesses, untick `include` to drop
   a column, etc.
4. Choose a mapping mode, tick `confirm_schema`, and save. Column mode creates
   a native NOMAD schema plus one table entry with array quantities and scalar
   summaries. Row mode creates a native NOMAD schema plus one scalar archive
   entry per source table row.
5. Every entry generated this way carries a fixed `results.eln.tags` marker
   (`nomad_auto_upload_tables`), which the plugin's **Tabular Data** Explore
   app (`apps/__init__.py`) uses to bring all of them together in one
   dedicated tab, regardless of the per-upload schema/section name — filter
   by generated schema (via the "Generated schema" menu), by upload/author,
   or search by any guessed column value ("Column values").

Re-running "reprocess" on an upload will not clobber a confirmed entry: the
parser checks `confirm_schema` and is a no-op once it's set.

## Configuring the AI endpoint

The parser entry point (`nomad_auto_upload_tables.parsers:tabular_guess_parser`) takes
three extra fields, set by an Oasis admin in `nomad.yaml`:

```yaml
plugins:
  entry_points:
    options:
      nomad_auto_upload_tables.parsers:tabular_guess_parser:
        api_key: '<your API key>'
        model: 'your_model'
        base_url: 'https://chat-ai.academiccloud.de/v1' # optional, this is the default
```

`api_key` (and `model`/`base_url`) may also be given as `${ENV_VAR_NAME}`, e.g.
`api_key: '${ACADEMIC_CLOUD_API_KEY}'`, which the parser resolves against its
own process environment when it loads — **not** something `nomad.yaml` itself
does. NOMAD's config loader is a plain `yaml.load(...)`; it never expands
`${...}` placeholders, so writing that syntax without this plugin's support
would silently send the literal string `${ACADEMIC_CLOUD_API_KEY}` as the API
key (and NOMAD would log a `401 Unauthorized` from the AI endpoint, not an
obviously-config-related error) while quietly falling back to local
heuristics. This lets you keep secrets in the container's environment/`.env`
file (e.g. an `environment:`/`env_file:` entry in `docker-compose.yaml`)
instead of committing them into `nomad.yaml`.

`base_url` defaults to GWDG's SAIA service
(https://docs.hpc.gwdg.de/services/ai-services/saia/index.html), which is
OpenAI-compatible, but any OpenAI-compatible chat completions endpoint works
(OpenAI itself, a local Ollama/vLLM server, etc.) — just set `base_url`
accordingly. Without `api_key`/`model` set, the plugin silently uses the
local heuristics only; no AI call is ever made.

### Scope / what's deliberately not built (yet)

- "Upload a pandas DataFrame" works at the library level only: `guessing.py`
  has no NOMAD or file-IO dependency and operates on a plain `DataFrame`
  (see `guess_columns(df)`), so it can be reused from a script or a future
  programmatic entry point. There isn't a NOMAD concept of uploading an
  in-memory DataFrame directly (uploads are file-based).
- The schema-review UI is NOMAD's stock entry editor (driven by the ELN
  annotations on `GuessedColumn`/`TabularGuess`), not a bespoke screen. A
  fancier interactive UI would require a NORTH tool (Docker container behind
  JupyterHub) — out of scope for this first version.
- The "Tabular Data" Explore app (see above) gives one shared, generic view
  across all generated entries. It intentionally doesn't have per-schema
  columns/filters, since each upload can produce a differently named schema —
  use "Column values" in that app to search by a specific guessed quantity.
  Column mode is best for native table import and entry-level plots; row mode
  is best when each spreadsheet row should be searchable/visualizable as its
  own NOMAD entry.

## Development

```bash
uv sync --extra dev
uv run pytest tests/
```

`guessing.py` has no `nomad` dependency and is tested standalone. The
schema package and parser are exercised against the real `nomad-lab`
package in `tests/test_tabular_guess.py`, and can be run end-to-end with:

```bash
uv run nomad parse tests/data/sample.csv --show-archive
uv run nomad parse tests/data/sample.xlsx --show-archive
```

## Installing this plugin into a docker-compose NOMAD Oasis

Plugins for a docker-compose-based Oasis are **not** added by editing
`docker-compose.yaml` or volume-mounting this repo. Modern Oasis deployments
(based on [`nomad-distro-template`](https://github.com/FAIRmat-NFDI/nomad-distro-template))
bake plugins into a custom-built image via a CI pipeline, driven entirely by
that *distro* repo's `pyproject.toml` — `docker-compose.yaml` itself needs no
changes.

This repo is at [kuennethgroup/nomad_auto_upload_tables](https://github.com/kuennethgroup/nomad_auto_upload_tables).

In your Oasis distro repo:

1. Push this plugin to GitHub (`git push origin main`) if you haven't already.
2. In the distro repo's `pyproject.toml`, add this plugin under
   `[project.optional-dependencies].plugins`, pinned to a commit or tag:

   ```toml
   [project.optional-dependencies]
   plugins = [
       "nomad-auto-upload-tables @ git+https://github.com/kuennethgroup/nomad_auto_upload_tables.git@<commit-or-tag>",
   ]
   ```

3. Commit and push to the distro repo's main branch — its CI builds a new
   image with this plugin installed.
4. On the Oasis host:

   ```bash
   docker compose pull
   docker compose up -d
   ```

If you're not yet using `nomad-distro-template`, the same `pyproject.toml`
mechanism applies wherever your Oasis image build configures its plugin
list — find the project that builds the image your `docker-compose.yaml`
references and add this plugin there.

## Review forms in classic GUI and GUI v2

The review schemas explicitly specify visible fields and their order. Internal
plot settings, diagnostics, and deprecated row previews remain available in the
archive/API but are not part of the review form. Boolean controls use checkboxes.

New review files explicitly store generation defaults. Normalization also stores
missing schema defaults for older reviews, without replacing saved choices such
as `confirm_schema: false`. After deploying an updated plugin image, existing
processed reviews need reprocessing to acquire these stored values; a browser
refresh alone cannot update their archives. Reprocessing confirmed reviews can
regenerate their derived schema/data files, as in the existing workflow, so do
not bulk-reprocess production uploads without reviewing that impact first.

## License

Copyright (c) 2026 Kuenneth Research Group. Licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — see
[LICENSE](LICENSE).
