import os, glob
import numpy as np
import pandas as pd
from tqdm import tqdm
import math
import sys
from time import time
from multiprocessing import Pool
import pickle

import matplotlib.pyplot as plt
import seaborn as sns

from cost import *

from Gboml_edit import construct_model, solve_model

def delete_files_in_directory(directory_path):
   try:
     files = os.listdir(directory_path)
     for file in files:
       file_path = os.path.join(directory_path, file)
       if os.path.isfile(file_path):
         os.remove(file_path)
     print("/nAll files deleted successfully.")
   except OSError:
     print("/nError occurred while deleting files.")

class Sensitivity:
    def __init__(self, scenario="tmp", name="FT_price", GBOML_model="RE_onshore", sens_type="FT_price", nb_task=1, lowx=0, highx=1, stepx=1, lowy=0, highy=1, stepy=1, params=dict()):
        self.scenario = scenario
        self.name = name
        self.GBOML_model = GBOML_model
        self.nb_task = nb_task
        self.lowx = lowx
        self.highx = highx
        self.stepx = stepx
        self.lowy = lowy
        self.highy = highy
        self.stepy = stepy
        self.sens_type = sens_type
        self.params = params
        self.task_decomposition2D()

    def task_decomposition1D(self):
        node_compute = math.floor(self.stepx / self.nb_task)
        computation_index = [node_compute*i for i in range(self.nb_task)]
        computation_index.append(self.stepx)

        self.x = np.linspace(self.highx, self.lowx, self.stepx)

        self.x_node_list = [self.x[computation_index[i]:computation_index[i+1]] for i in range(self.nb_task)]
    
        self.y_node_list = [None for _ in range(self.nb_task)]
        self.nb_task = self.nb_task
        self.task_list = [None for _ in range(self.nb_task)]

    def task_decomposition2D(self):
        total_compute = self.stepx * self.stepy
        node_compute = math.floor(total_compute / self.nb_task)
        computation_index = [node_compute*i for i in range(self.nb_task)]
        computation_index.append(total_compute)

        self.x = np.linspace(self.highx, self.lowx, self.stepx)
        self.y = np.linspace(self.highy, self.lowy, self.stepy)

        self.X, self.Y = np.meshgrid(self.x, self.y)

        X_flat = self.X.flatten()
        Y_flat = self.Y.flatten()

        self.x_node_list = [X_flat[computation_index[i]:computation_index[i+1]] for i in range(self.nb_task)]
        self.y_node_list = [Y_flat[computation_index[i]:computation_index[i+1]] for i in range(self.nb_task)]
        self.nb_task = self.nb_task
        self.task_list = [None for i in range(self.nb_task)]

    def save_task(self):
        for i in range(self.nb_task):
            task = Sensitivity_task(self.x_node_list[i], self.y_node_list[i], self.scenario, self.name, self.GBOML_model, self.params, i)
            #save the pickel object
            if not os.path.exists(f"../Analysis_results/{self.scenario}/sensitivity/compute"):
                os.makedirs(f"../Analysis_results/{self.scenario}/sensitivity/compute")
            with open(f"../Analysis_results/{self.scenario}/sensitivity/compute/task_{self.name}_{i}.pkl", "wb") as f:
                pickle.dump(task, f)

        for f in glob.glob(f"../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt/{self.sens_type}_*"):
            os.remove(f)

        with open(f"../Analysis_results/{self.scenario}/sensitivity/compute/sens_{self.name}.pkl", "wb") as f:
            pickle.dump(self, f)
    
    def run_task(self, i):
        self.task_list[i] = Sensitivity_task(self.x_node_list[i], self.y_node_list[i], self.scenario, self.name, i)
        if self.sens_type == "FT_price":
            self.task_list[i].sens_2D_FT_price()
        elif self.sens_type == "FT_qt":
            self.task_list[i].sens_2D_FT_qt()
        elif self.sens_type == "CO2_price":
            self.task_list[i].sens_2D_CO2_price()

    def run_sequential(self):
        start = time()
        self.pbar = tqdm(total=self.stepx*self.stepy)
        for i in range(self.nb_task):
            self.run_task(i)
        print(f"Sequential computation time: {time()-start}")
    
    def run_parallel(self):
        start = time()        
        delete_files_in_directory("../GBOML_model/prompt")
        with Pool(self.nb_task) as p:
            p.map(self.run_task, range(self.nb_task))
        # pqdm(range(self.nb_task), self.run_task, n_jobs=self.nb_task)
        print(f"Parallel computation time: {time()-start}")
        
    def regroup_results(self, filename=None, save=True, savename=None, shape=None, column=None, drop_list=None):
        results = []
        filename = filename if filename else self.name
        for i in range(self.nb_task):
            results.append(np.load(f"../Analysis_results/{self.scenario}/sensitivity/compute/{filename}{i}.npy"))
        
        results = np.concatenate(results)

        if shape and len(shape) == 3:
            results = np.reshape(results, shape)
            csv_shape = (shape[0]*shape[1], shape[2])
            csv_results = np.reshape(results, csv_shape)
            # Ajouter la colonne self.Y.flatten() à csv_results
            csv_results = np.insert(csv_results, csv_results.shape[1], self.Y.flatten(), axis=1)
            csv_results = np.insert(csv_results, 0, self.X.flatten(), axis=1)
            columns = column.copy() if column else None
            columns.append("Heat_price")
            df = pd.DataFrame(csv_results, index=None, columns=columns)
            if drop_list:
                print(f"drop_list: {drop_list}")
                df = df.drop(columns=drop_list)
        else:
            shape = shape if shape else (self.stepy, self.stepx)
            results = np.reshape(results, (self.stepy, self.stepx))
            df = pd.DataFrame(np.transpose(results), index=self.x, columns=self.y)
            print("df")
        if save:
            savename = savename if savename else self.name
            df.to_csv(f"../Analysis_results/{self.scenario}/sensitivity/sens_{savename}_results.csv")
        return results, self.x, self.y

class Sensitivity_task:
    def __init__(self, x_flat, y_flat, scenario="tmp", name="FT_price", GBOML_model="RE_onshore", params = dict(), chunk_number=0, pbar=None):
        self.scenario = scenario
        self.name = name
        self.GBOML_model = GBOML_model
        self.chunk_number = chunk_number
        self.params = params
        self.pbar = pbar
        self.x_flat = x_flat
        self.y_flat = y_flat

    def sens_1D_FT_price(self):
        results = np.zeros((self.x_flat.size))

        if not os.path.exists(f"../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt"):
            os.makedirs(f"../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt")
        
        org_stdout = sys.stdout
        with open(f'../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt/{self.name}_{self.chunk_number}.txt', 'a') as f:
            sys.stdout = f

            pbar = None
            if self.pbar:
                pbar = self.pbar
            else:
                pbar = tqdm(total=self.x_flat.size)
                tqdm.write(f"task {self.chunk_number} started")
                
            print(self.x_flat.size)
            for i in range(self.x_flat.size):
                model = construct_model(name=self.GBOML_model)

                if not isinstance(self.params, dict):
                    self.params = {}

                wacc = self.params["wacc"] if "wacc" in self.params else 0.07
                parameters = {
                    "wacc": wacc,
                    "FT_liq_price": float(round(self.x_flat[i])*1e-6),
                    "FT_liq_qt": self.params.get("FT_liq_qt", 0.0),
                    "heat_price": self.params.get("heat_price", 0.0) * 1e-6,
                    "o2_price": self.params.get("o2_price", 0.0) * 1e-6,
                    "co2_price": self.params.get("co2_price", 0.0) * 1e-6
                }
                for param in model.global_parameters:
                    print(param)
                for param, value in parameters.items():
                    print(param, value)
                    model.add_global_parameter(param, value)

                model.build_model()
            
                solution = solve_model(model)

                if not solution or solution["solver"]['status'] != 2:
                    print("No solution found")
                    print("with solver status: ", solution["solver"]['status'], "/n")
                    results[i] = -100
                    continue

                df = extract(solution, "tmp")
                dic = ft_liq_report(solution, df)
                results[i] = dic["total_prod"]

                pbar.update(1)

            sys.stdout = org_stdout

        if not os.path.exists(f"../Analysis_results/{self.scenario}/sensitivity/compute"):
            os.makedirs(f"../Analysis_results/{self.scenario}/sensitivity/compute")
        np.save(f"../Analysis_results/{self.scenario}/sensitivity/compute/sens_{self.name}_res{self.chunk_number}.npy", results)

    def sens_1D_FT_qt(self):
        results_marg = np.zeros((self.x_flat.size))
        results_mean = np.zeros((self.x_flat.size))

        if not os.path.exists(f"../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt"):
            os.makedirs(f"../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt")
        
        org_stdout = sys.stdout
        with open(f'../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt/{self.name}_{self.chunk_number}.txt', 'a') as f:
            sys.stdout = f

            pbar = None
            if self.pbar:
                pbar = self.pbar
            else:
                pbar = tqdm(total=self.x_flat.size)
                tqdm.write(f"task {self.chunk_number} started")

            for i in range(self.x_flat.size):
                model = construct_model(name=self.GBOML_model)

                if not isinstance(self.params, dict):
                    self.params = {}

                wacc = self.params["wacc"] if "wacc" in self.params else 0.07
                parameters = {
                    "wacc": wacc,
                    "FT_liq_price": 0.0,
                    "FT_liq_qt": float(round(self.x_flat[i])),
                    "heat_price": self.params.get("heat_price", 0.0) * 1e-6,
                    "o2_price": self.params.get("o2_price", 0.0) * 1e-6,
                    "co2_price": self.params.get("co2_price", 0.0) * 1e-6
                }
                for param in model.global_parameters:
                    print(param)
                for param, value in parameters.items():
                    print(param, value)
                    model.add_global_parameter(param, value)

                model.build_model()
            
                solution = solve_model(model)

                if not solution or solution["solver"]['status'] != 2:
                    print("No solution found")
                    print("with solver status: ", solution["solver"]['status'], "/n")
                    results_marg[i] = -100
                    results_mean[i] = -100
                    continue

                df = extract(solution, "tmp")

                Pi_Ft_liq_qt = solution["solution"]["elements"]["FT_Treatment"]["constraints"]["FT_liq_qt"]["Pi"][0]
                results_marg[i] = -Pi_Ft_liq_qt*1e6

                dic = ft_liq_report(solution, df)
                results_mean[i] = dic["mean_cost"]

                pbar.update(1)

            sys.stdout = org_stdout

        if not os.path.exists(f"../Analysis_results/{self.scenario}/sensitivity/compute"):
            os.makedirs(f"../Analysis_results/{self.scenario}/sensitivity/compute")
        np.save(f"../Analysis_results/{self.scenario}/sensitivity/compute/sens_{self.name}_marg_res{self.chunk_number}.npy", results_marg)
        np.save(f"../Analysis_results/{self.scenario}/sensitivity/compute/sens_{self.name}_mean_res{self.chunk_number}.npy", results_mean)

    def sens_1D_CO2_price(self):
        results = np.zeros((self.x_flat.size))

        if not os.path.exists(f"../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt"):
            os.makedirs(f"../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt")

        org_stdout = sys.stdout
        with open(f'../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt/{self.name}_{self.chunk_number}.txt', 'a') as f:
            sys.stdout = f
            
            pbar = None
            if self.pbar:
                pbar = self.pbar
            else:
                pbar = tqdm(total=self.x_flat.size)
                tqdm.write(f"task {self.chunk_number} started")

            for i in range(self.x_flat.size):
                model = construct_model(name=self.GBOML_model)
                
                wacc = self.params["wacc"] if "wacc" in self.params else 0.07
                parameters = {
                    "wacc": wacc,
                    "FT_liq_price": 50e-6,
                    "FT_liq_qt": 0.0,
                    "heat_price": self.params.get("heat_price", 0.0) * 1e-6,
                    "o2_price": self.params.get("o2_price", 0.0) * 1e-6,
                    "co2_price": float(round(self.x_flat[i])*1e-6)
                }
                for param in model.global_parameters:
                    print(param)
                for param, value in parameters.items():
                    print(param, value)
                    model.add_global_parameter(param, value)

                model.build_model()
            
                solution = solve_model(model)

                if not solution or solution["solver"]['status'] != 2:
                    print("No solution found")
                    print("with solver status: ", solution["solver"]['status'], "/n")
                    results[i] = -100
                    continue

                df = extract(solution, "tmp")

                dic = ft_liq_report(solution, df)
                results[i] = dic["total_prod"]

                pbar.update(1)

            sys.stdout = org_stdout

        if not os.path.exists(f"../Analysis_results/{self.scenario}/sensitivity/compute"):
            os.makedirs(f"../Analysis_results/{self.scenario}/sensitivity/compute")
        
        np.save(f"../Analysis_results/{self.scenario}/sensitivity/compute/sens_{self.name}_res{self.chunk_number}.npy", results)


    def sens_2D_FT_price(self):
        results_price = np.zeros((self.x_flat.size))
        results_profit = np.zeros((self.x_flat.size))
        results_profit_byprod = np.zeros((self.x_flat.size, 4))

        if not os.path.exists(f"../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt"):
            os.makedirs(f"../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt")

        org_stdout = sys.stdout
        with open(f'../Analysis_results/{self.scenario}/sensitivity/GBOML_prompt/{self.name}_{self.chunk_number}.txt', 'a') as f:
            pbar = None
            if self.pbar:
                pbar = self.pbar
            else:
                pbar = tqdm(total=self.x_flat.size)
                tqdm.write(f"task {self.chunk_number} started")

            sys.stdout = f
            for i in range(self.x_flat.size):
                model = construct_model(name=self.GBOML_model)
                
                model.add_global_parameter("wacc", 0.07)
                
                model.add_global_parameter("FT_liq_price", float(round(self.x_flat[i])*1e-6))
                model.add_global_parameter("FT_liq_qt", 0*1e-6)
                model.add_global_parameter("heat_price", float(round(self.y_flat[i])*1e-6))
                model.add_global_parameter("o2_price", 40e-6)
                model.add_global_parameter("co2_price", 80e-6)

                model.build_model()

                for GP in model.global_parameters:
                    print(GP.name, GP.value)           

                solution = solve_model(model)

                if not solution or solution["solver"]['status'] != 2:
                    print("No solution found")
                    print("with solver status: ", solution["solver"]['status'], "/n")
                    continue

                df = extract(solution, "tmp")
                dic = ft_liq_report(solution, df)
                results_price[i] = dic["total_prod"]
                results_profit[i] = dic["mean_cost"]
                results_profit_byprod[i] = [dic["profit_o2"], dic["profit_heat"], dic["profit_ft"], dic["profit_co2"]]

                pbar.update(1)
            sys.stdout = org_stdout
        

        if not os.path.exists(f"../Analysis_results/{self.scenario}/sensitivity/compute"):
            os.makedirs(f"../Analysis_results/{self.scenario}/sensitivity/compute")
        np.save(f"../Analysis_results/{self.scenario}/sensitivity/compute/sens_FT_price_res{self.chunk_number}.npy", results_price)
        np.save(f"../Analysis_results/{self.scenario}/sensitivity/compute/sens_FT_profit{self.chunk_number}.npy", results_profit)
        np.save(f"../Analysis_results/{self.scenario}/sensitivity/compute/sens_FT_profit_byprod{self.chunk_number}.npy", results_profit_byprod)
    

def plot_1D_multi(csv_list, label_list, style_list=None, scenario="tmp", name="NO_coupling", xlabel="", ylabel="", ylimit=None, xlimit=None, ymax=None, scatter=False, min_ind=False, min_cross=False, interpolate=False):
    plt.figure(figsize=(10, 6))
    ax = plt.subplot(111)
    for i, csv in enumerate(csv_list):
        df = pd.read_csv(csv, names=["FT_price", "FT_qt"], header=0)
        if interpolate:
            df["FT_qt"] = df["FT_qt"].replace(-100, np.nan) #replace -100 due to numerical instability with NaN for interpolation
            df = df.interpolate(method='linear', limit_direction='both')
        style = None
        if style_list:
            style = style_list[i]
        if scatter:
            sns.scatterplot(x=df["FT_price"], y=df["FT_qt"], linestyle=style, s=12)
        min_index = -1
        if min_cross or min_ind:
            min_index = np.argmin(df["FT_qt"])
            if min_cross:
                plt.scatter(df["FT_price"][min_index], df["FT_qt"][min_index], color='black', s=50, label=None, marker='x')
        label = f"{label_list[i]} ({round(df["FT_price"][min_index],2)} -> {round(df["FT_qt"][min_index],2)})" if (min_index != -1 and min_ind) else label_list[i]
        sns.lineplot(x=df["FT_price"], y=df["FT_qt"], label=label, linestyle=style)
        
    if ylimit:
        plt.axhline(y=ylimit, color='black', linestyle='--', linewidth=1.5, label=f"Limit={ylimit} MWh$_{{\\text{{LHV}}}}$", alpha=0.5)
    if ymax:
        plt.ylim(ymax)
    if xlimit:
        plt.axvline(x=xlimit, color='black', linestyle='--', linewidth=1.5, label=f"Limit={xlimit} MWh$_{{\\text{{LHV}}}}$", alpha=0.5)
    
    plt.xlabel(xlabel, fontsize=16)
    plt.ylabel(ylabel, fontsize=16)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, 1.15),
          ncol=3, fancybox=True, shadow=True)
    plt.xticks(fontsize=14)
    plt.yticks(fontsize=14)
    plt.grid()
    plt.savefig(f"../Analysis_results/{scenario}/sensitivity/sens_{name}_multi.pdf")
    plt.show()

def plot_viability(results, x, y, scenario="tmp", name="FT_price", xlabel="", ylabel="", bar_label="", max=None, min=None):
    X, Y = np.meshgrid(x, y)
    Z = np.clip(-results, min, max)
    fig, ax = plt.subplots(figsize=(10, 6))
    
    levels_zone = np.linspace(min, max, 11)
    levels = np.linspace(min+10, max, 10)

    # Filled contour plot
    contour_filled = ax.contourf(X, Y, Z, levels=levels_zone, cmap='viridis', alpha=0.8)
    contour_lines = ax.contour(X, Y, Z, levels=levels, colors='black', linewidths=1)

    plt.grid()
    # Adding labels to the contour lines
    ax.clabel(contour_lines, inline=True, fontsize=14, fmt="%.1f")

    # Customizing plot
    ax.set_xlabel('FT Liquids Price [€/MWh$_{\text{LHV}}$]')
    ax.set_ylabel('Heat Price [€/MWh$_{\text{LHV}}$]')

    plt.xlabel(xlabel, fontsize=16)
    plt.ylabel(ylabel, fontsize=16)
    plt.xticks(fontsize=14)
    plt.yticks(fontsize=14)
    

    cbar = plt.colorbar(contour_filled, ax=ax)
    cbar.ax.tick_params(labelsize=14)
    cbar.set_label(bar_label, fontsize=16)
    plt.savefig(f"../Analysis_results/{scenario}/sensitivity/sens_{name}_viability.pdf")


if __name__ == "__main__":
    task = pickle.load(open(f"../Analysis_results/debug/sensitivity/compute/task_1D_DAC_CO2_0.pkl", "rb"))
    task.sens_1D_CO2_price()

