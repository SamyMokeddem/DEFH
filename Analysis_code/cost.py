import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
import seaborn as sns

def extract(data, scenario=None, save=True):
    solution = data['solution']["elements"]

    rows_to_add = []

    if "CO2_tank" in solution.keys():
        print("CO2_tank")
        var_cost = solution["CO2_tank"]["objectives"]["named"]["var_cost"]
        fix_cost = solution["CO2_tank"]["objectives"]["named"]["fix_cost"]
        capacity = solution["CO2_tank"]["variables"]["capacity"]["values"][0]
        rows_to_add.append({'element': 'CO2_tank', 'fix_cost': fix_cost, 'var_cost': var_cost, 'capacity': capacity})

    if "CO2_liquefaction" in solution.keys():
        var_cost = solution["CO2_liquefaction"]["objectives"]["named"]["var_cost"]
        fix_cost = solution["CO2_liquefaction"]["objectives"]["named"]["fix_cost"]
        capacity = solution["CO2_liquefaction"]["variables"]["capacity"]["values"][0]
        rows_to_add.append({'element': 'CO2_liquefaction', 'fix_cost': fix_cost, 'var_cost': var_cost, 'capacity': capacity})

    if "H2_tank" in solution.keys():
        var_cost = solution["H2_tank"]["objectives"]["named"]["var_cost"]
        fix_cost = solution["H2_tank"]["objectives"]["named"]["fix_cost"]
        capacity = solution["H2_tank"]["variables"]["capacity"]["values"][0]
        rows_to_add.append({'element': 'H2_tank', 'fix_cost': fix_cost, 'var_cost': var_cost, 'capacity': capacity})

    if "District" in solution.keys():
        profit = solution["District"]["objectives"]["named"]["profit"]
        capacity = solution["District"]["variables"]["capacity"]["values"][0]
        rows_to_add.append({'element': 'District', 'profit': profit, 'capacity': capacity})
    
    if "SOEC" in solution.keys():
        var_cost = solution["SOEC"]["objectives"]["named"]["var_cost"]
        fix_cost = solution["SOEC"]["objectives"]["named"]["fix_cost"]
        profit = solution["SOEC"]["objectives"]["named"]["profit"]
        capacity = solution["SOEC"]["variables"]["capacity"]["values"][0]
        rows_to_add.append({'element': 'SOEC', 'fix_cost': fix_cost, 'var_cost': var_cost, 'profit': profit, 'capacity': capacity})
    
    if "PEMEC" in solution.keys():
        var_cost = solution["PEMEC"]["objectives"]["named"]["var_cost"]
        fix_cost = solution["PEMEC"]["objectives"]["named"]["fix_cost"]
        profit = solution["PEMEC"]["objectives"]["named"]["profit"]
        capacity = solution["PEMEC"]["variables"]["capacity"]["values"][0]
        rows_to_add.append({'element': 'PEMEC', 'fix_cost': fix_cost, 'var_cost': var_cost, 'profit': profit, 'capacity': capacity})

    if "AEC" in solution.keys():
        var_cost = solution["AEC"]["objectives"]["named"]["var_cost"]
        fix_cost = solution["AEC"]["objectives"]["named"]["fix_cost"]
        profit = solution["AEC"]["objectives"]["named"]["profit"]
        capacity = solution["AEC"]["variables"]["capacity"]["values"][0]
        rows_to_add.append({'element': 'AEC', 'fix_cost': fix_cost, 'var_cost': var_cost, 'profit': profit, 'capacity': capacity})
    
    if "FT_Treatment" in solution.keys():
        var_cost = solution["FT_Treatment"]["objectives"]["named"]["var_cost"]
        fix_cost = solution["FT_Treatment"]["objectives"]["named"]["fix_cost"]
        profit_CO2 = solution["FT_Treatment"]["objectives"]["named"]["profit_CO2"]
        profit_FT = solution["FT_Treatment"]["objectives"]["named"]["profit_FT"]
        profit = profit_CO2 + profit_FT
        capacity = solution["FT_Treatment"]["variables"]["capacity"]["values"][0]
        rows_to_add.append({'element': 'FT_Treatment', 'fix_cost': fix_cost, 'var_cost': var_cost, 'profit':profit_FT, 'profit2': profit_CO2, 'capacity': capacity})
    
    if "PCC" in solution.keys():
        var_cost = solution["PCC"]["objectives"]["named"]["var_cost"]
        fix_cost = solution["PCC"]["objectives"]["named"]["fix_cost"]
        capacity = solution["PCC"]["variables"]["capacity"]["values"][0]
        rows_to_add.append({'element': 'PCC', 'fix_cost': fix_cost, 'var_cost': var_cost, 'capacity': capacity})

    if "DAC" in solution.keys():
        var_cost = solution["DAC"]["objectives"]["named"]["var_cost"]
        fix_cost = solution["DAC"]["objectives"]["named"]["fix_cost"]
        capacity = solution["DAC"]["variables"]["capacity"]["values"][0]
        rows_to_add.append({'element': 'DAC', 'fix_cost': fix_cost, 'var_cost': var_cost, 'capacity': capacity})
    
    # if "Sink" in solution.keys():
    #     fix_cost = 0
    #     var_cost = solution["Sink"]["objectives"]["named"]["co2_cost"]
    #     rows_to_add.append({'element': 'Sink', 'var_cost': var_cost, 'fix_cost': fix_cost})

    if "Transmission" in solution.keys():
        if "objectives" in solution["Transmission"].keys():
            var_cost = solution["Transmission"]["objectives"]["named"]["var_cost"]
            fix_cost = solution["Transmission"]["objectives"]["named"]["fix_cost"]
            capacity = solution["Transmission"]["variables"]["capacity"]["values"][0]
            rows_to_add.append({'element': 'Transmission', 'fix_cost': fix_cost, 'var_cost': var_cost, 'capacity': capacity})

        sub_trans = solution["Transmission"]["sub_elements"]

        if "NaS_battery" in sub_trans.keys():
            var_cost = sub_trans["NaS_battery"]["objectives"]["named"]["var_cost"]
            fix_cost = sub_trans["NaS_battery"]["objectives"]["named"]["fix_cost"]
            capacity = sub_trans["NaS_battery"]["variables"]["capacity"]["values"][0]
            rows_to_add.append({'element': 'NaS Battery', 'fix_cost': fix_cost, 'var_cost': var_cost, 'capacity': capacity})
        
        if "Li_ion_battery" in sub_trans.keys():
            var_cost = sub_trans["Li_ion_battery"]["objectives"]["named"]["var_cost"]
            fix_cost = sub_trans["Li_ion_battery"]["objectives"]["named"]["fix_cost"]
            capacity = sub_trans["Li_ion_battery"]["variables"]["capacity"]["values"][0]
            rows_to_add.append({'element': 'Li-ion Battery', 'fix_cost': fix_cost, 'var_cost': var_cost, 'capacity': capacity})
        
        if "Wind_Onshore" in sub_trans.keys():
            var_cost = sub_trans["Wind_Onshore"]["objectives"]["named"]["var_cost"]
            fix_cost = sub_trans["Wind_Onshore"]["objectives"]["named"]["fix_cost"]
            capacity = sub_trans["Wind_Onshore"]["variables"]["capacity"]["values"][0]
            rows_to_add.append({'element': 'Wind_Onshore', 'fix_cost': fix_cost, 'var_cost': var_cost, 'capacity': capacity})

        if "PV_Tracker" in sub_trans.keys():
            var_cost = sub_trans["PV_Tracker"]["objectives"]["named"]["var_cost"]
            fix_cost = sub_trans["PV_Tracker"]["objectives"]["named"]["fix_cost"]
            capacity = sub_trans["PV_Tracker"]["variables"]["capacity"]["values"][0]
            rows_to_add.append({'element': 'PV_Tracker', 'fix_cost': fix_cost, 'var_cost': var_cost, 'capacity': capacity})
        
        if "PV" in sub_trans.keys():
            var_cost = sub_trans["PV"]["objectives"]["named"]["var_cost"]
            fix_cost = sub_trans["PV"]["objectives"]["named"]["fix_cost"]
            capacity = sub_trans["PV"]["variables"]["capacity"]["values"][0]
            rows_to_add.append({'element': 'PV', 'fix_cost': fix_cost, 'var_cost': var_cost, 'capacity': capacity})

    df = pd.DataFrame(rows_to_add).fillna(0)

    df['total_cost'] = df['fix_cost'] + df['var_cost'] - df['profit'] -df['profit2']

    total_row = {'element': 'Total', 'var_cost': df['var_cost'].sum(), 'fix_cost': df['fix_cost'].sum(), 'profit':df['profit'].sum(), 'profit2':df['profit2'].sum(), 'total_cost': df['total_cost'].sum()}

    df = pd.concat([df, pd.DataFrame([total_row])], ignore_index=True)
    # Save the dataframe to a csv file
    if save:
        output_path = f'../Analysis_results/{scenario}'
        if not os.path.exists(output_path):
            os.makedirs(output_path)
            
        df.to_csv(f'{output_path}/result.csv', index=False)

    return df

def extract_var_cost_array(data, scenario=None, save=True):
    df = extract(data, scenario, save=False)
    prod = data['solution']['elements']['FT_Treatment']['variables']['output']['values']
    total_prod = sum(prod)
    ## remove the last row and first row
    df = df.iloc[:df.shape[0]-1]
    array = (df['var_cost'].values * 1e6)/total_prod
    columns = df['element'].values[:]   
    return array, columns

def extract_fix_cost_array(data, scenario=None, save=True):
    df = extract(data, scenario, save=False)
    prod = data['solution']['elements']['FT_Treatment']['variables']['output']['values']
    total_prod = sum(prod)
    ## remove the last row
    df = df.iloc[0:df.shape[0]-1]
    array = (df['fix_cost'].values * 1e6)/total_prod
    columns = df['element'].values
    return array, columns


def capacity_plot(df, scenario):
    y_pos = np.arange(len(df["element"]))
    colors = sns.color_palette("coolwarm", len(df["capacity"]))

    # Plot
    fig, ax = plt.subplots(figsize=(8, 6))
    bars = ax.barh(y_pos, df["capacity"], color=colors)

    # Formatting
    ax.set_yticks(y_pos, labels=df["element"])
    ax.invert_yaxis()
    ax.set_xlabel('Capacity [MW]', fontsize=14)
    ax.set_title('Installed Capacity by Equipment', fontsize=16, pad=20)
    ax.grid(True, axis='x', linestyle='--', alpha=0.6)
    # Annotations
    for bar in bars:
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height()/2, 
                f'{bar.get_width():.1f}', va='center', fontsize=10)

    # Adjust layout and save
    plt.tight_layout()
    plt.xlim(0, df["capacity"].max()*1.1) 
    plt.savefig(f'../Analysis_results/{scenario}/capacity.png')
    
def price_distribution(data, scenario):
    price = data['model']['nodes']['Transmission']['parameters']['electricity_price']
    ## sort the price in descending order
    price = np.sort(price)[::-1] * 1e6
    plt.figure()
    plt.bar(np.arange(len(price)), price, color='skyblue')
    plt.xlabel('Time [h]')
    plt.ylabel('Price [€/MWh]')
    plt.title('Electricity Price Distribution')
    plt.grid()
    plt.savefig(f'../Analysis_results/{scenario}/price_distribution.png')


def cost_plot(df, scenario):
    fig, ax = plt.subplots(figsize=(10, 8))

    df_copy = df.copy().iloc[:df.shape[0]-2]
    y_pos = np.arange(len(df_copy["element"]))
    df_copy["profit"] = -df_copy["profit"]
    df_copy["profit2"] = -df_copy["profit2"]

    ax.barh(y_pos, df_copy["var_cost"], align='center', color='#ff7f0e', label='Variable Cost')
    ax.barh(y_pos, df_copy["fix_cost"], left=df_copy["var_cost"], align='center', color='#1f77b4', label='Fixed Cost')
    
    # get index of element AEC, PEMEC and SOEC
    indexs = df_copy[df_copy['element'].isin(['AEC', 'PEMEC', 'SOEC'])].index.tolist()
    left = [0 if x > 0 else x for x in df_copy["var_cost"].iloc[indexs]]
    ax.barh(y_pos[indexs], df_copy["profit"].iloc[indexs], left=left, align='center', color='#2ca02c', label='profit O2')

    indexs = df_copy[df_copy['element'].isin(['FT_Treatment'])].index.tolist()
    left = [0 if x > 0 else x for x in df_copy["var_cost"].iloc[indexs]]
    ax.barh(y_pos[indexs], df_copy["profit"].iloc[indexs], left=left, align='center', color='#9467bd', label='profit FT')
    ax.barh(y_pos[indexs], df_copy["profit2"].iloc[indexs], left=df_copy["profit"].iloc[indexs], align='center', color='grey', label='profit CO2')

    indexs = df_copy[df_copy['element'].isin(['District'])].index.tolist()
    left = [0 if x > 0 else x for x in df_copy["var_cost"].iloc[indexs]]
    ax.barh(y_pos[indexs], df_copy["profit"].iloc[indexs], left=left, align='center', color='#d62728', label='profit Heat')    

    ax.set_yticks(y_pos)
    ax.set_yticklabels(df_copy["element"], fontsize=12)
    ax.invert_yaxis()  # labels read top-to-bottom
    ax.set_xlabel('Total Cost [M€]', fontsize=14)
    ax.set_title('Cost Breakdown by Element', fontsize=16)
    ax.legend()

    # for i in range(len(df_copy)):
    #     ax.text(df_copy["fix_cost"].iloc[i] / 2, i, f'{df_copy["fix_cost"].iloc[i]:.2f}', va='center', ha='center', color='white', fontsize=10)
    #     ax.text(df_copy["fix_cost"].iloc[i] + df_copy["var_cost"].iloc[i] / 2, i, f'{df_copy["var_cost"].iloc[i]:.2f}', va='center', ha='center', color='white', fontsize=10)

    plt.grid(axis='x', linestyle='--', alpha=0.7)
    plt.subplots_adjust(left=0.25, right=0.95, top=0.9, bottom=0.1)
    plt.savefig(f'../Analysis_results/{scenario}/cost.png')

def ft_liq_report(data, df):
    solution = data['solution']["elements"]

    prod = solution['FT_Treatment']['variables']['output']['values']
    total_prod = sum(prod)

    df_copy = df.copy()
    df_copy = df_copy.apply(lambda x: round(x, 2) if x.name != 'element' else x)

    total_cost = df[df["element"] == 'Total']['total_cost'].values[0]
    mean_cost = total_cost * 1e6 / total_prod
    
    profit_o2 = 0
    if "SOEC" in solution:
        profit_o2 += solution["SOEC"]["objectives"]["named"]["profit"]
    if "PEMEC" in solution:
        profit_o2 += solution["PEMEC"]["objectives"]["named"]["profit"]
    if "AEC" in solution:
        profit_o2 += solution["AEC"]["objectives"]["named"]["profit"]
    profit_o2 = profit_o2 * 1e6 / total_prod

    profit_heat = solution["District"]["objectives"]["named"]["profit"] * 1e6 / total_prod
    profit_ft = solution["FT_Treatment"]["objectives"]["named"]["profit_FT"] * 1e6 / total_prod
    profit_co2 = solution["FT_Treatment"]["objectives"]["named"]["profit_CO2"] * 1e6 / total_prod

    Pi_Ft_liq_qt = solution["FT_Treatment"]["constraints"]["FT_liq_qt"]["Pi"][0]
    ft_marg_cost = -Pi_Ft_liq_qt

    print(f'Total production: {total_prod} MWH/year')
    print(f'Total cost: {round(total_cost, 2)} M€')
    print(f'Mean cost: {round(mean_cost, 2)} €/MWh')

    dic = {
        'total_prod': total_prod,
        'total_cost': total_cost,
        'mean_cost': mean_cost,
        'profit_o2': profit_o2,
        'profit_heat': profit_heat,
        'profit_ft': profit_ft,
        'profit_co2': profit_co2,
        'ft_marginal_cost': ft_marg_cost
    }

    return dic