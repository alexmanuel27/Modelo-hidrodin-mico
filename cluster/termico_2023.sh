#!/bin/bash -l
#SBATCH --job-name=hb_T23_v5
#SBATCH --nodes=1
#SBATCH --ntasks=11
#SBATCH --mem-per-cpu=4000
#SBATCH --time=12:00:00
#SBATCH --output=thermal_%j.log
# Four computation ranks as in anios/m0012. Seven writers for 2-D and 3-D fields.
set -eo pipefail
cd "${SLURM_SUBMIT_DIR:-$PWD}"
if [[ -n "${SLURM_JOB_ID:-}" ]]; then
  module purge >/dev/null 2>&1 || true
  module load releases/2024a foss/2024a netCDF-Fortran/4.6.1-gompi-2024a
  launcher=(srun)
else
  launcher=(mpiexec -np 11)
fi
bin=${SCHISM_BIN:-$HOME/schism/build/bin}
exe="$bin/pschism_AGE_BLD_STANDALONE_SH_MEM_COMM_TVD-VL"
test -x "$exe" && test -x "$bin/combine_hotstart7" || exit 2
if command -v sha256sum >/dev/null; then sha256sum -c inputs.sha256; else shasum -a 256 -c inputs.sha256; fi
mkdir simulation
cd simulation
mkdir outputs
for f in ../*.ic ../*.gr3 ../*.ll ../*.in ../*.th ../*.prop ../sflux; do ln -s "$f" .; done
for end in 20 40 60 80 100 120; do
  restart=0
  if ((end > 20)); then
    step=$(( (end-20)*864 ))
    (cd outputs && "$bin/combine_hotstart7" -i "$step" > "combine_$step.log" 2>&1)
    mv "outputs/hotstart_it=$step.nc" hotstart.nc
    restart=2
    mv outputs/mirror.out "outputs/mirror_$((end-20)).out"
  fi
  sed -E "s/^( *rnday *=).*/\\1 $end/; s/^( *ihot *=).*/\\1 $restart/" ../param.nml > param.nml
  echo "Starting segment ending at day $end, $(date -u)"
  "${launcher[@]}" "$exe" 7 > "outputs/run_$end.log" 2>&1 || {
    grep -q 'Run completed successfully' outputs/mirror.out || exit 3
  }
  grep -q 'Run completed successfully' outputs/mirror.out
  for ((d=end-19; d<=end; d++)); do test -s "outputs/temperature_$d.nc"; done
  echo "Completed day $end, $(date -u)"
done
touch COMPLETE
