#!/usr/bin/env bash
# Reproduce the entire six-culture chart from BIRTH_INPUT.json.
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -d .venv ]; then
  python3 -m venv .venv
  .venv/bin/pip install -q --upgrade pip
  .venv/bin/pip install -q -r requirements.txt
fi

# Swiss Ephemeris data files
mkdir -p ephe
for f in sepl_18.se1 semo_18.se1 seas_18.se1; do
  [ -f "ephe/$f" ] || curl -sSL -o "ephe/$f" \
    "https://raw.githubusercontent.com/aloistr/swisseph/master/ephe/$f"
done
# Independent JPL kernel for the validator
[ -f ephe/de421.bsp ] || curl -sSL -o ephe/de421.bsp \
  "https://raw.githubusercontent.com/skyfielders/python-skyfield/master/ci/de421.bsp"

# Canonical iztro (JavaScript) for Zi Wei Dou Shu
[ -d js/node_modules/iztro ] || ( cd js && npm install --silent )

PYTHONPATH=src .venv/bin/python src/reading.py
echo "artefacts regenerated"
