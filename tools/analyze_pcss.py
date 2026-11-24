#!/usr/bin/env python3
"""Fit one arithmetic PCSS scale on calibration scenes and score held-out pairs."""
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, median


def read(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def analyze(root):
    manifest = dict(line.split("=", 1) for line in (root/"pcss_manifest.txt").read_text().splitlines())
    if manifest.get("completed") != "1":
        raise ValueError("The PCSS run is incomplete")
    config = defaultdict(dict)
    for row in read(root/"pcss.csv"):
        arm = row["method"], round(float(row["scale"]),6)
        arms = config[row["config"]]
        if arm in arms or not math.isfinite(float(row["rmse"])):
            raise ValueError("Duplicated or invalid quality row")
        arms[arm] = row
    geometric = "geometric", 1.0
    scales = [("arithmetic", float(scale)) for scale in ("0.4","0.55","0.7","0.85","1","1.15","1.25")]
    expected = set(scales + [geometric])
    if len(config) != int(manifest["planned_configs"]) or any(set(arms) != expected for arms in config.values()):
        raise ValueError("Incomplete scale sweep")
    refs = {r["config"]: r for r in read(root/"pcss_reference.csv")}
    if refs.keys() != config.keys():
        raise ValueError("Missing reference convergence checks")
    timing = defaultdict(dict)
    for row in read(root/"pcss_timing.csv"):
        key = row["config"], (row["method"], round(float(row["scale"]),6)), int(row["block"])
        total = float(row["total_ms"])
        sample = int(row["sample"])
        if not math.isfinite(total) or total <= 0 or sample in timing[key]:
            raise ValueError("Duplicated or invalid timing row")
        timing[key][sample] = total
    blocks = int(manifest["blocks"])
    count = int(manifest["samples"])
    if len(timing) != len(config)*len(expected)*blocks or any(set(rows) != set(range(count)) for rows in timing.values()):
        raise ValueError("Incomplete timing matrix")

    def scene_loss(arm):
        scenes = defaultdict(list)
        for arms in config.values():
            row = arms[arm]
            if row["split"] == "calibration" and int(row["penumbra_pixels"]):
                scenes[row["scene"]].append(float(row["penumbra_rmse"]))
        if not scenes:
            raise ValueError("No penumbra pixels in calibration")
        return mean(mean(values) for values in scenes.values())

    if manifest.get("profile") == "highref":
        # Independent reference-convergence audit: freeze the arithmetic scale
        # selected in the earlier 1024-ray paper study. Do not re-fit on these
        # held-out frames or silently label them a calibration set.
        best = ("arithmetic", 1.0)
    else:
        scores = sorted((scene_loss(arm),arm) for arm in scales)
        best = scores[0][1]
        write(root/"pcss_calibration.csv", [dict(arithmetic_scale=arm[1],loss=loss,selected=arm==best)
                                           for loss,arm in scores])
    rows = []
    for case, arms in config.items():
        candidate, control = arms[geometric], arms[best]
        if candidate["split"] != "held-out":
            continue
        row = {k: candidate[k] for k in ("config", "scene", "map", "warp", "budget", "angle", "penumbra_pixels")}
        row["arithmetic_scale"] = best[1]
        for metric in ("rmse", "penumbra_rmse", "gradient_rmse"):
            row[metric+"_geometric"] = float(candidate[metric])
            row[metric+"_tuned"] = float(control[metric])
            row[metric+"_delta"] = float(candidate[metric])-float(control[metric])
        row["reference_halving_rmse"] = refs[case]["reference_rmse"]
        deltas = [median(timing[case,geometric,b].values())-median(timing[case,best,b].values()) for b in range(blocks)]
        row["paired_median_delta_ms"] = median(deltas)
        rows.append(row)
    write(root/"pcss_held_out.csv", rows)
    print(f"Arithmetic scale {best[1]:g}; {len(rows)} held-out configurations")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results",type=Path)
    analyze(parser.parse_args().results)
