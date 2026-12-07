import os
import multiprocessing as mp

import pandas as pd
import awkward as ak
import numpy as np
import vector
import pylhe

def lheToAwkward(filename):
    reader = pylhe.read_lhe_with_attributes(filename)

    events = ak.Array([
        {
            "px": [p.px for p in e.particles],
            "py": [p.py for p in e.particles],
            "pz": [p.pz for p in e.particles],
            "E":  [p.e for p in e.particles],
            "pdgid": [p.id for p in e.particles],
            "status": [p.status for p in e.particles],
            "mass": [p.m for p in e.particles],
            "weight": e.eventinfo.weight,
            "weights": e.weights
        }
        for e in reader
    ])

    # Adding a a new field "p4", the 4-vector of the particle in the list events as an awkward array
    vector.register_awkward()
    events = ak.with_field(
        events,
        ak.zip(
            {"px": events.px, "py": events.py, "pz": events.pz, "E": events.E},
            with_name="Momentum4D",
        ),
        "p4"
    )
    
    #Adding a new field with the event number
    events = ak.with_field(events, ak.local_index(events.pdgid, axis=0), "event_id")

    return events

def createFilelists(filedirs, max_files=-1):
    filelists = {}
    for key, filedir in filedirs.items():
        if not os.path.isdir(filedir):
            raise RuntimeError(f"The following path is not a directory: {filedir}")
        
        filelist = [file for file in os.listdir(filedir) if file.split(".")[-1] == "lhe"]

        if max_files != -1:
            filelist = filelist[:max_files]
        
        filelists[key] = filelist
    
    return filelists

def computeVars(file_in_awkward, functions, input_args):
    output = {}
    for obs, func in functions.items():
        if (obs not in input_args.keys()) or (len(input_args[obs]) == 0):
            output[obs] = func(file_in_awkward)
        else:
            output[obs] = func(file_in_awkward, *input_args[obs])
    
    return ak.Array(output)

def computeMlll(file_in_awkward):
    p4 = file_in_awkward.p4
    status = file_in_awkward.status
    pdgid = file_in_awkward.pdgid

    is_lepton = (abs(pdgid) == 11) | (abs(pdgid) == 13) | (abs(pdgid) == 15)
    is_outgoing = (status == 1)

    p4 = p4[is_lepton & is_outgoing]
    return np.sqrt(ak.sum(p4.E, axis=1)**2 - ak.sum(p4.px, axis=1)**2 - ak.sum(p4.py, axis=1)**2 - ak.sum(p4.pz, axis=1)**2)

def computeLeptonPT(file_in_awkward, l_id=0):
    p4 = file_in_awkward.p4
    status = file_in_awkward.status
    pdgid = file_in_awkward.pdgid

    is_lepton = (abs(pdgid) == 11) | (abs(pdgid) == 13) | (abs(pdgid) == 15)
    is_outgoing = (status == 1)

    p4 = p4[is_outgoing & is_lepton]
    n_leptons = len(p4[0])
    if n_leptons == 3:
        p4 = p4[:,l_id]
        return np.sqrt(p4.px**2 + p4.py**2)
    else:
        return -999

def computeLeptonEta(file_in_awkward, l_id=0):
    p4 = file_in_awkward.p4
    status = file_in_awkward.status
    pdgid = file_in_awkward.pdgid

    is_lepton = (abs(pdgid) == 11) | (abs(pdgid) == 13) | (abs(pdgid) == 15)
    is_outgoing = (status == 1)

    p4 = p4[is_outgoing & is_lepton]
    n_leptons = len(p4[0])
    if n_leptons == 3:
        p4 = p4[:,l_id]
        p3 = np.sqrt(p4.px**2 + p4.py**2 + p4.pz**2)
        return np.arctanh(p4.pz/p3)
    else:
        return -999

def computeLeptonPhi(file_in_awkward, l_id=0):
    p4 = file_in_awkward.p4
    status = file_in_awkward.status
    pdgid = file_in_awkward.pdgid

    is_lepton = (abs(pdgid) == 11) | (abs(pdgid) == 13) | (abs(pdgid) == 15)
    is_outgoing = (status == 1)

    p4 = p4[is_outgoing & is_lepton]
    n_leptons = len(p4[0])
    if n_leptons == 3:
        p4 = p4[:,l_id]
        return np.atan2(p4.py, p4.px)
    else:
        return -999

def computeInvM(file_in_awkward, l1_id=0, l2_id=1):
    p4 = file_in_awkward.p4
    status = file_in_awkward.status
    pdgid = file_in_awkward.pdgid

    is_lepton = (abs(pdgid) == 11) | (abs(pdgid) == 13) | (abs(pdgid) == 15)
    is_outgoing = (status == 1)

    p4 = p4[is_outgoing & is_lepton]
    n_leptons = len(p4[0])
    if n_leptons == 3:
        p4_1 = p4[:,l1_id]
        p4_2 = p4[:,l2_id]
        p4 = p4_1 + p4_2
        return np.sqrt(p4.E**2 - p4.px**2 - p4.py**2 - p4.pz**2)
    else:
        return -999

def extractPDGID(file_in_awkward, l_id=0):
    status = file_in_awkward.status
    pdgid = file_in_awkward.pdgid

    is_lepton = (abs(pdgid) == 11) | (abs(pdgid) == 13) | (abs(pdgid) == 15)
    is_outgoing = (status == 1)

    pdgid = pdgid[is_outgoing & is_lepton]
    n_leptons = len(pdgid[0])
    if n_leptons == 3:
        pdgid = pdgid[:, l_id]
        return pdgid
    else:
        return -999

def extractWeight(file_in_awkward, scale="nominal"):
    if scale=="nominal":
        return file_in_awkward.weight
    else:
        return file_in_awkward.weights[scale]

def isSameShape(array_1, array_2):
    ndim_1 = array_1.ndim
    ndim_2 = array_2.ndim
    if ndim_1 != ndim_2:
        return False
    else:
        ndim = ndim_1

    same_shape = True
    for axis in range(1, ndim):
        same_shape &= ak.all(
        ak.num(array_1, axis=axis) == ak.num(array_2, axis=axis)
        )

    return same_shape

def computeXSecRatio(xsec):
    xsec_ratio = {}
    for sa_1, xs_1 in xsec.items():

        xsec_ratio_per_sa = {}
        for sa_2, xs_2 in xsec.items():

            if sa_1 == sa_2 or sa_2 == "inclusive":
                continue

            xsec_ratio_per_sa[sa_2] = xs_2/xs_1
            
        xsec_ratio[sa_1] = xsec_ratio_per_sa
    
    return xsec_ratio

def computeStitchingWeights(output, config, with_inclusive=True):
    target_lumi = 138
    assert len(config) == len(output)
    cuts = {
        "mlll_200": 220,
        "mlll_400": 420,
        "mlll_600": 620,
        "mlll_800": 820
    }

    lumi = {}
    for sa, obs in output.items():
        lumi[sa] = ak.sum(np.sign(obs.weight))/config[sa]["xsec"]
        # lumi[sa] = ak.sum(obs.weight)/config[sa]["xsec"]

    stitching_weight = {}
    for sa, ar in output.items():
        cut_map = ak.ones_like(ar.mlll)*lumi["inclusive"]
        for sa_label, cut in cuts.items():
            cut_map = cut_map +  ak.where(ar.mlll > cut, lumi[sa_label], 0)
        stitching_weight[sa] = target_lumi/cut_map
    
    return stitching_weight, lumi

def saveOutput(output, dir):
    os.makedirs(dir, exist_ok=True)

    for sa, ar in output.items():
        ak.to_parquet(ar, f"{dir}/{sa}.parquet")

def process_directory(args):
    """Process all files in a single directory and return the result."""
    sa, filedir, filelist, functions, input_args = args
    result = None
    for i, file in enumerate(filelist):
        file_in_awkward = lheToAwkward(f"{filedir}/{file}")
        computed = computeVars(file_in_awkward, functions, input_args)
        if result is None:
            result = computed
        else:
            result = ak.concatenate([result, computed])

        print(f"[{sa}] Processed files: {i+1}/{len(filelist)}", end="\r", flush=True)
    
    print(f"\nFinished processing directory: {sa}")
    return sa, result

