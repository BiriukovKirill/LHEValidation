import sys
sys.path.append("/grid_mnt/data__data.polcms/cms/biriukov/signal_mc_prod")

from validation_tools import *

dirs = {
    "inclusive": "/grid_mnt/data__data.polcms/cms/biriukov/signal_mc_prod/lhe_files/inclusive",
    "mlll_200": "/grid_mnt/data__data.polcms/cms/biriukov/signal_mc_prod/lhe_files/mlll_200",
    "mlll_400": "/grid_mnt/data__data.polcms/cms/biriukov/signal_mc_prod/lhe_files/mlll_400",
    "mlll_600": "/grid_mnt/data__data.polcms/cms/biriukov/signal_mc_prod/lhe_files/mlll_600",
    "mlll_800": "/grid_mnt/data__data.polcms/cms/biriukov/signal_mc_prod/lhe_files/mlll_800"
}

# id="1002" MUR="2.0"  MUF="1.0"
# id="1003" MUR="0.5"  MUF="1.0"
# id="1004" MUR="1.0"  MUF="2.0"
# id="1005" MUR="2.0"  MUF="2.0"
# id="1006" MUR="0.5"  MUF="2.0"    exclude
# id="1007" MUR="1.0"  MUF="0.5"
# id="1008" MUR="2.0"  MUF="0.5"    exclude
# id="1009" MUR="0.5"  MUF="0.5"

functions = {
    "mlll": computeMlll,
    "l1_pT": computeLeptonPT,
    "l2_pT": computeLeptonPT,
    "l3_pT": computeLeptonPT,
    "l1_pdgid": extractPDGID,
    "l2_pdgid": extractPDGID,
    "l3_pdgid": extractPDGID,
    "l1_eta": computeLeptonEta,
    "l2_eta": computeLeptonEta,
    "l3_eta": computeLeptonEta,
    "l1_phi": computeLeptonPhi,
    "l2_phi": computeLeptonPhi,
    "l3_phi": computeLeptonPhi,
    "l1l2_m": computeInvM,
    "l1l3_m": computeInvM,
    "l2l3_m": computeInvM,
    "wt_nom": extractWeight,
    "wt_mur_2_muf_1": extractWeight,
    "wt_mur_0p5_muf_1": extractWeight,
    "wt_mur_1_muf_2": extractWeight,
    "wt_mur_2_muf_2": extractWeight,
    "wt_mur_1_muf_0p5": extractWeight,
    "wt_mur_0p5_muf_0p5": extractWeight,
}

input_args = {
    "mlll": [],
    "l1_pT": [0],
    "l2_pT": [1],
    "l3_pT": [2],
    "l1_pdgid": [0],
    "l2_pdgid": [1],
    "l3_pdgid": [2],
    "l1_eta": [0],
    "l2_eta": [1],
    "l3_eta": [2],
    "l1_phi": [0],
    "l2_phi": [1],
    "l3_phi": [2],
    "l1l2_m": [0,1],
    "l1l3_m": [0,2],
    "l2l3_m": [1,2],
    "wt_nom": ["nominal"],
    "wt_mur_2_muf_1": ["1002"],
    "wt_mur_0p5_muf_1": ["1003"],
    "wt_mur_1_muf_2": ["1004"],
    "wt_mur_2_muf_2": ["1005"],
    "wt_mur_1_muf_0p5": ["1007"],
    "wt_mur_0p5_muf_0p5": ["1009"]
}

filelists = createFilelists(dirs, -1)
args_list = [(sa, dirs[sa], filelists[sa], functions, input_args) for sa in dirs.keys()]

with mp.Pool(processes=len(dirs)) as pool:
    results = pool.map(process_directory, args_list)

output = dict(results)

saveOutput(output, "lhe_files/parquet_scale_variations")