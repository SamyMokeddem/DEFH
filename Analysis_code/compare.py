from cost import *
from powerflow import *
import argparse
import json
import numpy as np
import pandas as pd


def compare_capacity(file_list):
    capacity_dic = {}
    example = file_list[0]
    with open(example) as f:
        data = json.load(f)
        df = extract(data)
        capacity_dic["Asset"] = df["element"].values

    for file in file_list:
        with open(file) as f:
            data = json.load(f)
            df = extract(data)
            scenario = file.split("/")[-1].split(".")[0]
            # Ensure 'capacity' column exists and extract it
            if 'capacity' in df.columns:
                capacity_dic[scenario] = df['capacity'].values
            else:
                print(f"'capacity' column not found in {scenario}")
                capacity_dic[scenario] = np.nan

    # Combine into DataFrame for comparison
    capacity_df = pd.DataFrame(capacity_dic)
    capacity_df.to_csv("capacity_comparison.csv")
    print(capacity_df)

def compare_cost(file_list):
    cost_dic = {}
    example = file_list[0]
    with open(example) as f:
        data = json.load(f)
        df = extract(data)
        cost_dic["Asset"] = df["element"].values

    for file in file_list:
        with open(file) as f:
            data = json.load(f)
            df = extract(data)
            ft_report = ft_liq_report(data, df)
            scenario = file.split("/")[-1].split(".")[0]
            # Ensure 'cost' column exists and extract it
            if 'fix_cost' in df.columns:
                cost_dic[scenario] = df['fix_cost'].values + df['var_cost'].values
                cost_dic[scenario] /= ft_report["total_prod"] 
                cost_dic[scenario] *= 1e6  # Convert to EUR/MWh
            else:
                print(f"'cost' column not found in {scenario}")
                cost_dic[scenario] = np.nan

    # Combine into DataFrame for comparison
    cost_df = pd.DataFrame(cost_dic)
    cost_df.to_csv("cost_comparison.csv")
    print(cost_df)

if __name__ == '__main__':
    file_list = ["../GBOML_results/S1.json", 
                 "../GBOML_results/S2.json", 
                 "../GBOML_results/S3.json", 
                 "../GBOML_results/S4.json", 
                 "../GBOML_results/S5.json"]

    compare_capacity(file_list)
    compare_cost(file_list)