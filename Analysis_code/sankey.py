import matplotlib.pyplot as plt
import pandas as pd
import holoviews as hv
import plotly.graph_objs as go
import json


def remove_zero_edges(edge_list):
    return [edge for edge in edge_list if edge[2] != 0]

def energy_sankey_holo(data):
    # Not finished
    hv.extension('bokeh')

    edge_list = []
    edge_list += [["RE", "PCC", 10]]
    edge_list += [["RE", "SOEC", 0]]
    edge_list += [["RE", "PEMEC", 0]]
    edge_list += [["RE", "AEC", 30]]
    edge_list += [["RE", "PCC", 0]]
    edge_list += [["RE", "DAC_solid", 0]]
    edge_list += [["RE", "DAC", 0]]
    edge_list += [["SOEC", "District Heating", 0]]
    edge_list += [["PEMEC", "District Heating", 0]]
    edge_list += [["AEC", "District Heating", 15]]
    edge_list += [["PCCC", "District Heating", 5]]
    edge_list += [["DAC_solid", "District Heating", 0]]
    edge_list += [["DAC", "District Heating", 0]]
    edge_list += [["FT_plant", "District Heating ", 7]]
    edge_list += [["SOEC", "FT_plant", 0]]
    edge_list += [["PEMEC", "FT_plant", 0]]
    edge_list += [["AEC", "FT_plant", 15]]
    edge_list += [["PCC", "FT_plant", 5]]
    edge_list += [["DAC_solid", "FT_plant", 0]]
    edge_list += [["DAC", "FT_plant", 0]]
    edge_list += [["FT_plant", "Losses", 4]]
    edge_list += [["District Heating", "Losses", 4]]
    

    edge_list = remove_zero_edges(edge_list)

    sankey_df = pd.DataFrame(edge_list, columns=['source', 'target', 'value'])

    sankey = hv.Sankey(sankey_df, label='Breakdown of Energy Flow')
    sankey.opts(label_position='left', edge_color='target', node_color='index', cmap='tab20')
    
    hv.save(sankey, '../Analysis_results/energy_sankey.html')

def energy_sankey_pyplot(data, disctrict=True, save=False, savename=None):
    solution = data['solution']["elements"]

    H2_LHV = 33.33

    RE_to_PEMEC = sum(solution["PEMEC"]["variables"]["electricity"]["values"])
    RE_to_AEC = sum(solution["AEC"]["variables"]["electricity"]["values"])
    RE_to_FT = sum(solution["FT_Treatment"]["variables"]["electricity"]["values"])
    RE_to_PCC = 0
    if "PCC" in solution:
        RE_to_PCC = sum(solution["PCC"]["variables"]["electricity"]["values"])
    RE_to_DAC = 0
    if "DAC" in solution:
        RE_to_DAC = sum(solution["DAC"]["variables"]["electricity"]["values"])
    PEMEC_to_FT_plant = sum(solution["PEMEC"]["variables"]["hydrogen"]["values"]) * H2_LHV
    AEC_to_FT_plant = sum(solution["AEC"]["variables"]["hydrogen"]["values"]) * H2_LHV
    PCC_to_FT_plant = 0
    if "PCC" in solution:
        PCC_to_FT_plant = sum(solution["PCC"]["variables"]["co2_captured"]["values"])
    DAC_to_FT_plant = 0
    if "DAC" in solution:
        DAC_to_FT_plant = sum(solution["DAC"]["variables"]["co2_captured"]["values"])
    PEMEC_to_District_Heating = sum(solution["PEMEC"]["variables"]["heat_out"]["values"])
    AEC_to_District_Heating = sum(solution["AEC"]["variables"]["heat_out"]["values"])
    PCC_to_District_Heating = 0
    if "PCC" in solution:
        PCC_to_District_Heating = sum(solution["PCC"]["variables"]["heat_out"]["values"])
    DAC_to_District_Heating = 0
    if "DAC" in solution:
        DAC_to_District_Heating = sum(solution["DAC"]["variables"]["heat_out"]["values"])
    FT_plant_to_District_Heating = sum(solution["FT_Treatment"]["variables"]["heat_to_District"]["values"])
    FT_plant_to_PCC = 0
    if "PCC" in solution:
        FT_plant_to_PCC = sum(solution["FT_Treatment"]["variables"]["heat_to_PCC"]["values"])
    FT_plant_to_liq = sum(solution["FT_Treatment"]["variables"]["output"]["values"])

    print(PCC_to_FT_plant)
    print(DAC_to_FT_plant)

    PEMEC_loss = RE_to_PEMEC - PEMEC_to_FT_plant - PEMEC_to_District_Heating
    AEC_loss = RE_to_AEC - AEC_to_FT_plant - AEC_to_District_Heating
    PCC_loss = RE_to_PCC - PCC_to_District_Heating
    DAC_loss = RE_to_DAC - DAC_to_FT_plant - DAC_to_District_Heating
    FT_loss = PEMEC_to_FT_plant + AEC_to_FT_plant + RE_to_FT - FT_plant_to_District_Heating - FT_plant_to_PCC - FT_plant_to_liq

    total_loss = PEMEC_loss + AEC_loss + PCC_loss + DAC_loss + FT_loss

    RE = RE_to_PEMEC + RE_to_AEC + RE_to_PCC + RE_to_DAC + RE_to_FT

    FT = PEMEC_to_FT_plant + AEC_to_FT_plant + PCC_to_FT_plant  + DAC_to_FT_plant

    District_Heating = PEMEC_to_District_Heating + AEC_to_District_Heating + PCC_to_District_Heating + DAC_to_District_Heating + FT_plant_to_District_Heating
    if not disctrict:
        total_loss += District_Heating
        District_Heating = 0
        DAC_loss += DAC_to_District_Heating
        DAC_to_District_Heating = 0
        PCC_loss += PCC_to_District_Heating
        PCC_to_District_Heating = 0
        AEC_loss += AEC_to_District_Heating
        AEC_to_District_Heating = 0
        PEMEC_loss += PEMEC_to_District_Heating
        PEMEC_to_District_Heating = 0
        FT_loss += FT_plant_to_District_Heating
        FT_plant_to_District_Heating = 0



    edge_list = []
    edge_list += [[0, 1, RE_to_PEMEC, "#edad08"]]
    edge_list += [[0, 2, RE_to_AEC, "#edad08"]]
    edge_list += [[0, 5, RE_to_FT, "#edad08"]]
    if RE_to_PCC != 0:
        edge_list += [[0, 3, RE_to_PCC, "#edad08"]]
    if RE_to_DAC != 0:
        edge_list += [[0, 4, RE_to_DAC, "#edad08"]]
    edge_list += [[1, 5, PEMEC_to_FT_plant, "#0f8554"]]
    edge_list += [[2, 5, AEC_to_FT_plant, "#0f8554"]]
    if RE_to_PCC != 0:
        edge_list += [[3, 5, PCC_to_FT_plant, "#666666"]]
    if RE_to_DAC != 0:
        edge_list += [[4, 5, DAC_to_FT_plant, "#666666"]]
    edge_list += [[1, 6, PEMEC_to_District_Heating, "#e17c05"]]
    edge_list += [[2, 6, AEC_to_District_Heating, "#e17c05"]]
    if RE_to_PCC != 0:
        edge_list += [[3, 6, PCC_to_District_Heating, "#e17c05"]]
    if RE_to_DAC != 0:
        edge_list += [[4, 6, DAC_to_District_Heating, "#e17c05"]]
    edge_list += [[5, 6, FT_plant_to_District_Heating, "#e17c05"]]
    if RE_to_PCC != 0:
        edge_list += [[5, 3, FT_plant_to_PCC, "#cc503e"]]
    edge_list += [[5, 7, FT_plant_to_liq, "#994e95"]]
    # edge_list += [[1, 12, SOEC_loss]]
    # edge_list += [[2, 13, PEMEC_loss]]
    # edge_list += [[3, 14, AEC_loss]]
    # edge_list += [[4, 15, PCC_loss]]
    # edge_list += [[5, 16, DAC_solid_loss]]
    # edge_list += [[6, 17, DAC_loss]]
    # edge_list += [[7, 18, FT_loss]]
    edge_list += [[1, 8, PEMEC_loss, "#b3b3b3"]]
    edge_list += [[2, 8, AEC_loss, "#b3b3b3"]]
    edge_list += [[3, 8, PCC_loss, "#b3b3b3"]]
    edge_list += [[4, 8, DAC_loss, "#b3b3b3"]]
    edge_list += [[5, 8, FT_loss, "#b3b3b3"]]

    labels = [
        "RE: {0:.2f}MWh".format(RE),
        "PEMEC: {0:.2f}MWh".format(RE_to_PEMEC), 
        "AEC: {0:.2f}MWh".format(RE_to_AEC), 
        "PCC: {0:.2f}tCO2".format(PCC_to_FT_plant), 
        "DAC: {0:.2f}tCO2".format(DAC_to_FT_plant), 
        "FT_plant: {0:.2f}MWh".format(FT), 
        "District Heating: {0:.2f}MWh".format(District_Heating),
        "FT Liquids: {0:.2f}MWh".format(FT_plant_to_liq),
        "losses: {0:.2f}MWh".format(total_loss),
    ]

    edge_list = remove_zero_edges(edge_list)

    sankey_df = pd.DataFrame(edge_list, columns=['source', 'target', 'value', "color"])

    source = sankey_df["source"].values.tolist()
    target = sankey_df["target"].values.tolist()
    value = sankey_df["value"].values.tolist()
    color_list = sankey_df["color"].values.tolist()
    

    link = dict(arrowlen=15, source=source, target=target, value=value,
    color=color_list)
    node = dict(label=labels, pad=15, thickness=10, color="grey")
    chart = go.Sankey(link=link, node=node, arrangement="snap")
    fig = go.Figure(chart)

    fig.update_layout(
    font_size=30,
    )

    if save:
        filepath = '../Analysis_results/'
        savename = savename if savename is not None else "energy_sankey"
        fig.write_html(filepath + savename + ".html")
    else:
        fig.show()


if __name__ == '__main__':
    data = None
    with open('../GBOML_results/S5.json') as f:
        data = json.load(f)
        energy_sankey_pyplot(data, save=True, savename="energy_sankey_S5")
    
    with open('../GBOML_results/S2.json') as f:
        data = json.load(f)
        energy_sankey_pyplot(data, False, save=True, savename="energy_sankey_S2")

