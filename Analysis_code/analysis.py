from cost import *
from powerflow import *
import argparse
import json
import numpy as np

def transportation_cost(data, scenario):
    # Transportation cost
    capex_pipe = 9400
    fom_pipe = 106
    vom_pipe = 0
    capex_truck = 174668
    fom_truck = 7200
    vom_truck = 0.12

    Energy_cost =  (9.3/LHV_diesel) * diesel_price
    LHV_diesel = 36
    diesel_price = 1.7

    MWH_to_transport = 25000
    t_to_transport = MWH_to_transport / 12.61

    t_per_truck = 26
    yearly_t_truck = t_per_truck * 365
    nb_truck = int(t_to_transport / yearly_t_truck)
    nb_trip = int(t_to_transport / t_per_truck)

    X = np.linspace(0, 1000, 1001)
    pipe_cost = np.zeros(1001)
    truck_cost = np.zeros(1001)
    
    truck_cost[0] = nb_truck * (capex_truck + fom_truck)

    for x in X[1:]:
        pipe_cost[x] = pipe_cost[x-1] + fom_pipe + capex_pipe + vom_pipe
        truck_cost[x] = truck_cost[x-1] + nb_trip* (vom_truck + Energy_cost)

    plt.figure()
    plt.plot(X, pipe_cost, label='Pipe')
    plt.plot(X, truck_cost, label='Truck')
    plt.xlabel('Distance (km)')
    plt.ylabel('Cost (EUR)')
    plt.legend()
    plt.grid()
    plt.show()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Extract cost data from the solution')
    parser.add_argument('--scenario', type=str, required=True, help='Scenario name')
    parser.add_argument('--path', type=str, required=True, help='Data file')
    args = parser.parse_args()

    if args.path is None or args.scenario is None:
        print('Please provide the data file and the scenario name')
    
    data = None
    with open(args.path) as f:
        data = json.load(f)

    df = extract(data, args.scenario)
    ft_liq_report(data, df)
    capacity_plot(df, args.scenario)
    cost_plot(df, args.scenario)
    power_flow_plot(data, args.scenario, 0, 24)
    stacked_power_flow_plot(data, args.scenario, save=True, show=False, sorted=True, aggregated="Daily") 
    price_distribution(data, args.scenario)
    dic = extract_power_sources(data)
    ## print dictionnary with formatting
    print(json.dumps(dic, indent=4))

    array, columns = extract_var_cost_array(data)
    print(f"var_cost array: {array}")
    print(f"var_cost columns: {columns}")

    