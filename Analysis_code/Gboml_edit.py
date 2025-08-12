from gboml import GbomlGraph

def modif_gobal(file_name, parameter, new_value):
    with open(file_name, "r") as file:
        lines = file.readlines()

    with open(file_name, "w") as file:
        for line in lines:
            if parameter in line:
                parts = line.split("=")
                parts[1] = f" {new_value};\n"
                line = "=".join(parts)
            file.write(line)

def construct_model(global_imp=False, name="RE_onshore"):
    file_name = f"../GBOML_model/{name}.gboml"
    T = 8760
    model = GbomlGraph(timehorizon=T)
    model.add_global_parameter("number_years_horizon", T/8760)

    nodes_list, hyperedge_list, GP_list = GbomlGraph.import_all_nodes_and_edges(file_name)

    model.add_nodes_in_model(*nodes_list)
    model.add_hyperedges_in_model(*hyperedge_list)
    if global_imp:
        model.add_global_parameters_objects(GP_list)

    return model
    
def solve_model(model, opt_file="../GBOML_model/gurobi.opt"):
    details_path = "../GBOML_model/variables.txt"
    solution, objective, status, solver_info, constraints_information, variables_information = model.solve_gurobi(opt_file, details_path)
    solution = model.turn_solution_to_dictionary(solver_info, status, solution, objective, constraints_information, variables_information)
    return solution

if __name__ == "__main__":
    pass
