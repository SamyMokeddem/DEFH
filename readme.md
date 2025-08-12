This repository contains scripts and models for the analysis and comparison of energy scenarios using GBOML.

# Repository Structure

- **Analysis_code/**: Python scripts for analysis, capacity and cost comparison, sensitivity analysis, Sankey diagrams, etc.
    - `analysis.py`: Main analysis script.
    - `compare.py`: Compares capacities and costs between scenarios ([compare.py](Analysis_code/compare.py)).
    - `cost.py`: Cost calculations.
    - `powerflow.py`: Power flow analysis.
    - `sensitivity.py`: Sensitivity analysis ([sensitivity.py](Analysis_code/sensitivity.py)).
    - `Gboml_edit.py`: Utility functions to modify and build GBOML models ([Gboml_edit.py](Analysis_code/Gboml_edit.py)).
    - `Snakefile`: Snakemake pipeline to automate analyses ([Snakefile](Analysis_code/Snakefile)).
- **Analysis_results/**: Analysis results (tables, charts, HTML files).
- **GBOML_model/**: GBOML models, configuration files, and parameters.
- **GBOML_results/**: Results from GBOML simulations.

# Installation

1. Clone the repository:
    ```sh
    git clone https://github.com/SamyMokeddem/DEFH.git
    cd DEFH
    ```
2. Install Python dependencies:
    ```sh
    conda create --name DEFH --file requirement.txt
    ```

# Usage

## Running GBOML models:

### DEFH with PCC:
```sh
cd GBOML_model
gboml RE_onshore.gboml --gurobi --opt gurobi.opt --detailed variables.txt --json --output ../GBOML_results/results.json
```

### DEFH with DAC:
```sh
cd GBOML_model
gboml RE_DAC.gboml --gurobi --opt gurobi.opt --detailed variables.txt --json --output ../GBOML_results/results.json
```

## Running sensitivity analysis with Snakemake:

```sh
cd Analysis_code
nohup snakemake > output.log &
```

## Running the result analysis script

```sh
cd Analysis_code
python analysis.py --scenario S1 --path ../GBOML_results/S1.json
```

## Running the result comparison script

```sh
cd Analysis_code
python compare.py
```
