#!/bin/bash -l
#SBATCH --job-name=hb_extract23
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --mem=4G
#SBATCH --time=00:20:00
#SBATCH --output=extract_%j.log
set -eo pipefail
module purge >/dev/null 2>&1 || true
module load releases/2024a foss/2024a netcdf4-python/1.7.1.post2-foss-2024a
cd "$SLURM_SUBMIT_DIR"
test -f simulation/COMPLETE
python extraer_termico_2023.py simulation/outputs ../../datos/conjunto/posproceso_malla.npz ../anios/m0012 reduced
cd reduced
sha256sum model_2023.npz snapshot_2023.nc > SHA256SUMS
