# graintools
Tools for Monte Carlo grain-growth simulations


## Usage
`vtk_converter.py` Convert VTK files to `.npy` or `.mat` (single file or a zip of them). 
 
Inside a zip, every `.vtk` is converted and folder structure is
preserved; non-VTK files are skipped.

# Install
The environment is defined in `environment.yml`. For HPC you might need to load `module load miniconda3 ` to get conda. 

```bash
conda env create -f environment.yml -p ./vtkenv # create enviornment from yaml
conda activate ./vtkenv # activate environement
```
Options to run either a single file or a zip file

```bash
python vtk_converter.py input_name.vtk          # -> input_name.npy
python vtk_converter.py input_name.vtk -f mat   # -> input_name.mat
python vtk_converter.py run.zip            # -> run_npy.zip 
python vtk_converter.py run.zip -f mat     # -> run_mat.zip
```