#!/usr/bin/env bash
set -euo pipefail

export PYTHONPATH=.
python3 -m unittest discover -s day-1-vision-grounding -v
python3 -m unittest discover -s day-2-gestures-biometrics -v
python3 -m unittest discover -s day-3-vision-action-loops -v
python3 -m unittest discover -s day-4-thermal-network-profiles -v
python3 -m unittest discover -s day-5-semantic-visual-regression -v
python3 -m unittest discover -s day-6-offline-crdt-sync -v
python3 -m unittest discover -s day-7-device-farm-ci-gate -v
python3 day-7-device-farm-ci-gate/gate.py
