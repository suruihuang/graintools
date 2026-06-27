import numpy as np
import pyvista as pv
import argparse
from scipy.io import savemat
import tempfile
import zipfile
import sys
from pathlib import Path

def vtk_to_array(infile):
    # read from the vtk file
    grid = pv.read(str(infile))
    arr = grid.active_scalars
    dims = np.array(grid.dimensions)

    if arr.size == np.prod(dims):
        shape = dims          # point data
    elif arr.size == np.prod(dims - 1):
        shape = dims - 1      # cell data
    else:
        raise ValueError(
            f"{arr.size} values fit neither points {tuple(dims)} nor cells {tuple(dims-1)}"
        )
    # return 3d array in fortran order 
    return arr.reshape(shape, order="F"), grid.active_scalars_name

def save_array(arr, dst, fmt, name="data"):
    if fmt == "npy":
        np.save(str(dst), arr)
    elif fmt == "mat":
        savemat(str(dst), {name or "data":arr})
    else:
        raise ValueError(f"Unknown format {fmt!r} (use 'npy' or 'mat')")
        
def convert_one(src, dst=None, fmt="npy"):
    src = Path(src)
    dst = Path(dst) if dst else src.with_suffix("."+fmt)
    arr, name = vtk_to_array(src)
    save_array(arr, dst, fmt, name)
    return dst

"""
Batch process for zip files
"""
def convert_zip(src_zip, dst_zip=None, fmt="npy"):
    src_zip = Path(src_zip)
    dst_zip = Path(dst_zip or src_zip.with_name(f"{src_zip.stem}_{fmt}.zip"))
    out_ext = "." + fmt
    n = 0 # counter for vtks
    
    with zipfile.ZipFile(src_zip) as zin, zipfile.ZipFile(dst_zip, "w", zipfile.ZIP_DEFLATED) as zout:
        for name in zin.namelist():
            # skip non vtk files
            if not name.lower().endswith(".vtk"):
                continue
            with tempfile.TemporaryDirectory() as tmp:
                in_file = Path(tmp) / Path(name).name
                in_file.write_bytes(zin.read(name))
                out_file = convert_one(in_file, Path(tmp) / ("o"  + out_ext), fmt)
                zout.write(out_file, arcname=str(Path(name).with_suffix(out_ext)))
                n += 1
    if n == 0:
        print(f"Warning: no .vtk files found in {src_zip}", file=sys.stderr)
    return dst_zip

def convert(src, dst=None, fmt="npy"):
    if zipfile.is_zipfile(src):
        return convert_zip(src, dst, fmt)
    return convert_one(src, dst, fmt)

"""
Parse args and call converter
"""
def main(argv=None):
    p = argparse.ArgumentParser(description="Convert vtk files into .npy/.mat foirmat")
    p.add_argument("input", help="a .vtk file or a .zip of vtks")
    p.add_argument("-f", "--format", choices=["npy","mat"],default="npy")
    p.add_argument("-o", "--output", default=None)
    args = p.parse_args(argv)
    
    out = convert(args.input, args.output, fmt=args.format)
    print(f"wrote {out}")

if __name__ == "__main__":
    main()