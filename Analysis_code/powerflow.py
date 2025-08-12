import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

def extract_power_flow(data, start=None, end=None):   
    
    if start is None:
        start = 0
    if end is None:
        end = len(data['solution']["elements"]["Transmission"]["variables"]["electricity_RE"]["values"])

    df = pd.DataFrame()

    solution = data['solution']["elements"]
    power_RE = solution["Transmission"]["variables"]["electricity_RE"]["values"][start:end]
    if "electricity_RE_grid" in solution["Transmission"]["variables"].keys():
        power_RE_grid = solution["Transmission"]["variables"]["electricity_RE_grid"]["values"][start:end]
    else:
        power_RE_grid = None
    if "electricity_RE_hub" in solution["Transmission"]["variables"].keys():
        power_RE_hub = solution["Transmission"]["variables"]["electricity_RE_hub"]["values"][start:end]
    else:
        power_RE_hub = None
    if "electricity_to_grid" in solution["Transmission"]["variables"].keys():
        power_to_grid = solution["Transmission"]["variables"]["electricity_to_grid"]["values"][start:end]
    else:
        power_to_grid = None
    power_to_hub = solution["Transmission"]["variables"]["electricity_to_hub"]["values"][start:end]
    if "electricity_from_grid" in solution["Transmission"]["variables"].keys():
        power_from_grid = solution["Transmission"]["variables"]["electricity_from_grid"]["values"][start:end]
    else:
        power_from_grid = None

    power_to_LiIon = solution["Transmission"]["variables"]["li_ion_in"]["values"][start:end]
    power_from_LiIon = solution["Transmission"]["variables"]["li_ion_out"]["values"][start:end]
    power_to_NaS_in = solution["Transmission"]["variables"]["NaS_in"]["values"][start:end]
    power_from_NaS_out = solution["Transmission"]["variables"]["NaS_out"]["values"][start:end]
    power_to_battery = np.array(power_to_LiIon) + np.array(power_to_NaS_in)
    power_from_battery = np.array(power_from_LiIon) + np.array(power_from_NaS_out)

    power_PV = solution["Transmission"]["variables"]["PV_electricity"]["values"][start:end]
    power_PV_tracker = solution["Transmission"]["variables"]["PV_tracker_electricity"]["values"][start:end]
    power_wind = solution["Transmission"]["variables"]["wind_onshore_electricity"]["values"][start:end]

    Transmission_obj = solution["Transmission"]["sub_elements"]
    curtaillement_PV = Transmission_obj["PV"]["variables"]["curtaillment"]["values"][start:end]
    curtaillement_PV_tracker = Transmission_obj["PV_Tracker"]["variables"]["curtaillment"]["values"][start:end]
    curtaillement_wind = Transmission_obj["Wind_Onshore"]["variables"]["curtaillment"]["values"][start:end]
    curtaillement = np.array(curtaillement_PV) + np.array(curtaillement_PV_tracker) + np.array(curtaillement_wind)

    price = np.array(data["model"]["nodes"]["Transmission"]["parameters"]["electricity_price"][start:end]) * 1e6


    df = pd.DataFrame({
        'power_RE': power_RE,
        'power_RE_grid': power_RE_grid,
        'power_RE_hub': power_RE_hub, 
        'power_to_grid': power_to_grid, 
        'power_to_hub': power_to_hub, 
        'power_from_grid': power_from_grid, 
        'power_to_battery': power_to_battery, 
        'power_from_battery': power_from_battery, 
        'power_PV': power_PV, 
        'power_PV_tracker': power_PV_tracker, 
        'power_wind': power_wind, 
        'curtaillement_PV': curtaillement_PV, 
        'curtaillement_PV_tracker': curtaillement_PV_tracker, 
        'curtaillement_wind': curtaillement_wind, 
        'curtaillement': curtaillement, 
        'price': price
        })

    return df

def extract_power_sources(data):
    solution = data['solution']["elements"]
    power_PV = np.sum(solution["Transmission"]["variables"]["PV_electricity"]["values"])
    power_PV_tracker = np.sum(solution["Transmission"]["variables"]["PV_tracker_electricity"]["values"])
    power_wind = np.sum(solution["Transmission"]["variables"]["wind_onshore_electricity"]["values"])
    power_grid = np.sum(solution["Transmission"]["variables"]["electricity_from_grid"]["values"])
    power_to_LiIon = np.sum(solution["Transmission"]["variables"]["li_ion_in"]["values"])
    power_from_LiIon = np.sum(solution["Transmission"]["variables"]["li_ion_out"]["values"])
    power_to_NaS_in = np.sum(solution["Transmission"]["variables"]["NaS_in"]["values"])
    power_from_NaS_out = np.sum(solution["Transmission"]["variables"]["NaS_out"]["values"])
    power_to_battery = power_to_LiIon + power_to_NaS_in
    power_from_battery = power_from_LiIon + power_from_NaS_out

    dic = {
        "PV": power_PV,
        "PV_tracker": power_PV_tracker,
        "Wind": power_wind,
        "Grid": power_grid,
        "Battery_in": power_to_battery,
        "Battery_out": power_from_battery
    }

    return dic


def stacked_power_flow_plot(data, scenario, start=None, end=None, save=False, show=True, variables=None, aggregated=False, sorted=False):
    """
    Plot stacked power flow in the network
    """
    
    df = extract_power_flow(data, start, end)

    fig = plt.figure()
    ax = plt.gca()
    stacked_value = []
    labels = []
    if variables is None or "power_from_grid" in variables:
        stacked_value.append(df["power_from_grid"])
        labels.append("Grid")
    if variables is None or "power_wind" in variables:
        stacked_value.append(df["power_wind"])
        labels.append("Wind Turbine")
    if variables is None or "power_PV" in variables:
        stacked_value.append(df["power_PV"])
        labels.append("PV")
    if variables is None or "power_PV_tracker" in variables:
        stacked_value.append(df["power_PV_tracker"])
        labels.append("PV Tracker")
    if variables is None or "power_to_battery" in variables:
        stacked_value.append(df["power_to_battery"])
        labels.append("Battery In")
    if variables is None or "power_from_battery" in variables:
        stacked_value.append(df["power_from_battery"])
        labels.append("Battery Out")
    
    if aggregated == "Daily":
        "aggeregate the data on a daily basis"
        for i in range(0, len(stacked_value)):
            stacked_value[i] = np.array(stacked_value[i]).reshape(-1, 24).sum(axis=1)

    if sorted:
        total_power = np.sum(stacked_value, axis=0)
        sorted_index = np.argsort(total_power)
        total_power = total_power[sorted_index]
        stacked_value = [stacked_value[i][sorted_index] for i in range(len(stacked_value))]

    ax.stackplot(range(stacked_value[0].shape[0]), stacked_value, labels=labels, alpha=0.95)
    ax.set_xlabel('Time [h]')
    ax.set_ylabel('Power [MW]')
    ax.grid()
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, 1.25), ncol=3)
    plt.figsize = (10, 5)
    ## add margin for the legend
    plt.subplots_adjust(left=0.1, right=0.90, top=0.8, bottom=0.1)

    if save:
        plt.savefig(f"../Analysis_results/{scenario}/stacked_power_flow.png")
    if show:
        plt.show()

    return fig

def power_flow_plot(data, scenario, start=None, end=None, save=False, show=True, variables=None):
    """
    Plot the power flow in the network
    """
    
    df = extract_power_flow(data, start, end)


    fig = plt.figure()
    # First y-axis
    ax1 = plt.gca()
    if variables is None or "power_RE" in variables:
        ax1.step(range(len(df["power_RE"])), df["power_RE"], label='RE', where='mid')
    if variables is None or "power_RE_grid" in variables:
        ax1.step(range(len(df["power_RE_grid"])), df["power_RE_grid"], label='RE_grid', where='mid')
    if variables is None or "power_RE_hub" in variables:
        ax1.step(range(len(df["power_RE_hub"])), df["power_RE_hub"], label='RE_hub', where='mid')
    if variables is None or "power_to_grid" in variables:
        ax1.step(range(len(df["power_to_grid"])), df["power_to_grid"], label='to_grid', where='mid')
    if variables is None or "power_to_hub" in variables:
        ax1.step(range(len(df["power_to_hub"])), df["power_to_hub"], label='to_hub', where='mid')
    if variables is None or "power_from_grid" in variables:
        ax1.step(range(len(df["power_from_grid"])), df["power_from_grid"], label='from_grid', where='mid')
    if variables is None or "power_to_battery" in variables:
        ax1.step(range(len(df["power_to_battery"])), df["power_to_battery"], label='to_battery', where='mid')
    if variables is None or "power_from_battery" in variables:
        ax1.step(range(len(df["power_from_battery"])), df["power_from_battery"], label='from_battery', where='mid')
    ax1.set_xlabel('Time [h]')
    ax1.set_ylabel('Power [MW]')
    ax1.grid()

    # Second y-axis
    ax2 = ax1.twinx()
    ax2.set_ylabel('Price [€/MWh]')
    if variables is None or "price" in variables:
        ax2.step(range(len(df["price"])), df["price"], 'r--',label='price', where='mid')

    # Combine legends
    lines_1, labels_1 = ax1.get_legend_handles_labels()  # First axis legend
    lines_2, labels_2 = ax2.get_legend_handles_labels()  # Second axis legend
    ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='upper center', bbox_to_anchor=(0.5, 1.25), ncol=3)  # Combine and display
    plt.figsize = (10, 5)
    ## add margin for the legend
    plt.subplots_adjust(left=0.1, right=0.90, top=0.8, bottom=0.1)

    if save:
        plt.savefig(f"../Analysis_results/{scenario}/power_flow.png")
    if show:
        plt.show()

    return fig

def power_sources_plot(data, scenario, start=None, end=None, save=False, show=True, variables=None):
    
    df = extract_power_flow(data, start, end)

    fig = plt.figure()
    # First y-axis
    ax1 = plt.gca()
    if variables is None or "power_PV" in variables:
        ax1.step(range(len(df["power_PV"])), df["power_PV"], label='PV', where='mid')
    if variables is None or "power_PV_tracker" in variables:
        ax1.step(range(len(df["power_PV_tracker"])), df["power_PV_tracker"], label='PV_tracker', where='mid')
    if variables is None or "power_wind" in variables:    
        ax1.step(range(len(df["power_wind"])), df["power_wind"], label='Wind', where='mid')
    if variables is None or "power_RE" in variables:
        ax1.step(range(len(df["power_RE"])), df["power_RE"], label='RE', where='mid')
    if variables is None or "curtaillement_PV" in variables:
        ax1.step(range(len(df["curtaillement_PV"])), df["curtaillement_PV"], label='curtaillement_PV', where='mid')
    if variables is None or "curtaillement_PV_tracker" in variables:
        ax1.step(range(len(df["curtaillement_PV_tracker"])), df["curtaillement_PV_tracker"], label='curtaillement_PV_tracker', where='mid')
    if variables is None or "curtaillement_wind" in variables:
        ax1.step(range(len(df["curtaillement_wind"])), df["curtaillement_wind"], label='curtaillement_wind', where='mid')
    ax1.set_xlabel('Time [h]')
    ax1.set_ylabel('Power [MW]')
    ax1.grid()

    # Second y-axis
    ax2 = ax1.twinx()
    ax2.set_ylabel('Price [€/MWh]')
    if variables is None or "price" in variables:
        ax2.step(range(len(df["price"])), df["price"], 'r--',label='price', where='mid')

    # Combine legends
    lines_1, labels_1 = ax1.get_legend_handles_labels()  # First axis legend
    lines_2, labels_2 = ax2.get_legend_handles_labels()  # Second axis legend
    ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='upper center', bbox_to_anchor=(0.5, 1.25), ncol=3)  # Combine and display
    plt.figsize = (10, 5)
    ## add margin for the legend
    plt.subplots_adjust(left=0.1, right=0.90, top=0.8, bottom=0.1)
    # Save the figure
    if save:
        plt.savefig(f"../Analysis_results/{scenario}/power_sources.png")
    if show:
        plt.show()
    
    return fig


