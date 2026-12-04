# Getting Started: Your First Upload

[NOMAD](https://nomad-lab.eu) is an open platform that makes research data
findable, shareable, and queryable in a structured form. This plugin is the
easy on-ramp: it takes your CSV or Excel file, proposes types and units for
each column, and lets you review and fix anything before the data is turned
into a proper NOMAD dataset.

This guide walks you through the full flow — upload, review, save — without
needing to understand schemas, archives, or YAML.

> **New here?** Download [`tests/data/sample.csv`](../tests/data/sample.csv)
> to follow along, or use any CSV / Excel file of your own.

## What you need

- A CSV or Excel file with your tabular data (each column = one measurable quantity)
- Access to a NOMAD instance with the `nomad_auto_upload_tables` plugin installed

## 1. Create a new project

Open NOMAD, go to **Publish → Uploads**, and click **Create a new upload**.
You'll see this dialog:

![New project dialog](images/01-upload.png)

Fill in a **name** and a short **description**. The other fields —
**Add User**, **Add Group**, and **Coauthor role** — are optional and only
matter if you're collaborating. For a solo first upload, you can skip them.

Once filled in, it looks like this:

![Filled upload dialog](images/02-upload-filled.png)

Click **Create**. You'll land on an empty project page with a dashed
**Drag and drop files here** area in the center. Drop your CSV or Excel
file there.

> Processing takes a few seconds. If no entries appear right away, switch
> to the **Entries** tab and refresh.

## 2. The plugin creates entries for you

After the file is processed, open the **Entries** tab. You'll see several
entries the plugin generated from your single file:

![Generated entries](images/03-entries.png)

At the top of this upload page you'll see three tabs:

- **Overview** — metadata about the upload (name, authors, dates).
- **Files** — the raw files you uploaded, as a folder tree.
- **Entries** — the list of entries the plugin produced (shown here).

Each entry plays a role:

- **`<name> — Review & Edit`** — the one you'll interact with. This is where
  you check and correct how the plugin interpreted your columns.
- **`<name> — Dataset`** — your final, structured data (ready once you've
  reviewed).
- **`<name> — Generated Schema`** / **`<name> — Generated Row Schema`** —
  the machine-readable definitions the plugin built in the background.
- **`<name> — Visualization Data`** — holds the plot data.

You only need to touch the **Review & Edit** entry.

## 3. Review how the plugin read your file

Click into the **Review & Edit** entry. You'll see this page:

![Review and edit page](images/04-review.png)

This entry has its own set of tabs at the top:

- **Overview** — what you see now, the editable fields.
- **Archive** — the full structured form of this entry (YAML-like,
  auto-updated as you edit).
- **Logs** — any processing warnings or errors.
- **Connectivity** — how this entry links to other entries.

You mainly work in **Overview**. A few things to check here:

- **Data file** — the file you uploaded.
- **Generate NOMAD schema and entry** — keep this checked so the plugin
  produces a structured dataset.
- **Generated section name** — becomes the "type" of your data in NOMAD.
- **Mapping mode** — choose **column** (the whole table becomes one entry)
  or **row** (each row becomes its own entry). Most tables use **column**.
- **All combination plots** — auto-generates scatter plots between every
  pair of numeric columns. Handy for quick visual checks.

*Note: in a later release, "Mapping mode" will have friendlier labels
("Entire table as one entry" / "One entry per row"). The behavior is the same.*

## 4. Fix what the plugin guessed

Scroll down to **Subsections → Columns** and click into any column (e.g. `0`).
Each column has an editable guess card:

![Per-column guesses](images/05-columns.png)

For each column you can correct:

- **Guessed name** — what this column represents (e.g. `temperature`).
- **Guessed type** — `boolean`, `datetime`, `float`, `integer`, or `string`.
  The plugin picks one; change it if it got it wrong.
- **Guessed unit** — e.g. `K`, `Pa`, `m/s`. Leave blank if dimensionless.
- **Category** — the quantity category this column maps to.
- **Include** — uncheck if you want to drop this column from the dataset.

Repeat for each column, then click the **Save** icon at the top-right of
the Data panel.

## 5. See your processed dataset

Go back to **Entries** and open the **`<name> — Dataset`** entry.
Your messy CSV is now a proper structured dataset:

![Final dataset](images/06-dataset.png)

- Columns are rendered with their corrected names and types.
- If you enabled combination plots, scatter plots appear under **Plots**
  (here: *Pressure vs Temperature*).
- The data is now queryable through NOMAD's search and API — no YAML needed.

That's it. Your first dataset is live in NOMAD.

## Stuck?

- Check the **Logs** tab on your Review & Edit entry for any processing
  warnings.
- If an entry didn't appear, make sure the **Generate NOMAD schema and
  entry** checkbox is ticked on the Review & Edit page and hit **Save**.

## Next steps

- Upload a larger file and try **row** mapping mode.
- Explore the **Archive** tab on the Dataset entry to see the structured
  form of your data.
- Use NOMAD's search to find your entry by the section name you set.