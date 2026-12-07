# LHEValidation

Validation plots for LHE samples: compare a reference sample (e.g. inclusive)
with new samples (e.g. generated with an M(3l) cut), with optional stitching and
scale-variation uncertainties.

The workflow has two steps:

1. **`process_files.py`** – reads `.lhe` files and writes one parquet file per sample
   with per-event variables and weights.
2. **`make_plots.py`** – reads the parquet files and makes CMS-style comparison
   plots with a ratio pad. Everything is configured in a YAML file.

## Requirements

Python 3.9+ and:

```bash
python3 -m pip install "numpy>=2" pandas pyarrow awkward vector pylhe matplotlib mplhep pyyaml
```

## 1. Convert LHE files to parquet

Edit `process_files.py`:

- `dirs` – sample name → directory containing the `.lhe` files
- `functions` / `input_args` – which variables to compute and with which arguments
  (lepton index, or LHE weight id for scale variations)
- the output directory passed to `saveOutput(...)` (default
  `lhe_files/parquet_scale_variations`)

Then run:

```bash
python3 process_files.py
```

Each sample directory is processed in parallel and written to
`<output_dir>/<sample>.parquet`.

Computed columns (from the outgoing e/μ/τ leptons, in LHE record order):

| Column | Meaning |
|---|---|
| `mlll` | invariant mass of the three leptons |
| `l{1,2,3}_pT`, `_eta`, `_phi`, `_pdgid` | per-lepton kinematics and PDG id |
| `l1l2_m`, `l1l3_m`, `l2l3_m` | dilepton invariant masses |
| `wt_nom` | nominal event weight |
| `wt_mur_X_muf_Y` | μR/μF scale-varied weights (LHE weight ids 1002–1009) |

Variables are set to `-999` if the first event of a file does not have exactly
three leptons.

## 2. Make the plots

Copy and edit a config (see `config_unstacked.yaml`, every option is commented), then:

```bash
python3 make_plots.py -c config_unstacked.yaml
```

Note: `-c` is needed unless your config is called `config.yaml`.

Command-line options (override the config):

| Option | Description |
|---|---|
| `-c, --config` | YAML config file (default `config.yaml`) |
| `-i, --input-dir` | directory with the parquet files |
| `-o, --output-dir` | where plots are written |
| `-v, --variables` | variables to plot, e.g. `-v mlll l1_pT` |
| `--scale-var` / `--no-scale-var` | include / exclude the scale-variation envelope |
| `--log-level` | `DEBUG`, `INFO`, `WARNING`, `ERROR` |

### Main config sections

- **`samples`** – `reference` (all merged into one "Reference") and `new` samples.
  Each takes `file`/`files`, optional `label`, `color`, `scale`, `cuts`.
  Leave `reference` empty for single-sample mode (no ratio pad).
- **`baseline_cuts`** – pandas `DataFrame.query` strings applied to all samples.
- **`stitching`** – combine the new samples over ranges of a variable (e.g. `mlll`).
  With stitching on, new samples are drawn as a stack and the ratio is Ref./stack;
  with it off, each new sample is a separate line and the ratio is New/Ref.
  Methods: `neff` (default), `nevents`, `equal`. Each sample must already be
  normalised to its own cross section.
- **`scale_variations`** – weight columns used to build the per-bin envelope;
  uncertainties become stat ⊕ scale.
- **`variables_to_plot`**, **`xlabels`**, **`edges`** – what to plot and the binning
  (explicit list or `{linspace|logspace|geomspace|arange: [...]}`).
- **`plot`** – style: normalisation (`none|unity|width|unity_width`), log axes,
  ratio range, legend, output formats, DPI, etc.

## Output

One file per variable in `output_dir` (e.g. `mlll.png`), plus
`stitching_summary.csv` when stitching is enabled.