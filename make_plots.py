"""
make_plots.py -- execution script. Configure everything in the YAML file.

Examples
--------
  python make_plots.py -c config.yaml
  python make_plots.py -c config.yaml -i /data/lhe_parquet -o plots/v2
  python make_plots.py -c config.yaml -v lep1_pt mjj --scale-var
"""

import argparse
import logging
import sys

import lhe_compare


def parse_args():
    p = argparse.ArgumentParser(description="Compare reference vs new LHE parquet samples.")
    p.add_argument("-c", "--config", default="config.yaml", help="YAML configuration file")
    p.add_argument("-i", "--input-dir", default=None,
                   help="Directory with the parquet samples (overrides config 'input_dir')")
    p.add_argument("-o", "--output-dir", default=None,
                   help="Directory to save the plots (overrides config 'output_dir')")
    p.add_argument("-v", "--variables", nargs="+", default=None,
                   help="Variables to plot (overrides config 'variables_to_plot')")
    sv = p.add_mutually_exclusive_group()
    sv.add_argument("--scale-var", dest="scale_var", action="store_true", default=None,
                    help="Show stat (+) scale-variation envelope uncertainties")
    sv.add_argument("--no-scale-var", dest="scale_var", action="store_false",
                    help="Show statistical uncertainties only")
    p.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return p.parse_args()


def main():
    args = parse_args()
    logging.basicConfig(level=args.log_level, format="%(levelname)-7s %(message)s")
    logging.getLogger("matplotlib").setLevel(logging.WARNING)
    cfg = lhe_compare.load_config(args.config)

    input_dir = args.input_dir or cfg.get("input_dir")
    output_dir = args.output_dir or cfg.get("output_dir", "plots")
    variables = args.variables or cfg.get("variables_to_plot") or list((cfg.get("edges") or {}))
    use_scale = args.scale_var if args.scale_var is not None else \
        bool((cfg.get("scale_variations") or {}).get("enabled", False))

    if not input_dir:
        sys.exit("No input directory: set 'input_dir' in the config or pass --input-dir")
    if not variables:
        sys.exit("No variables to plot: set 'variables_to_plot' or pass --variables")

    lhe_compare.run(cfg, input_dir, output_dir, variables, use_scale)


if __name__ == "__main__":
    main()