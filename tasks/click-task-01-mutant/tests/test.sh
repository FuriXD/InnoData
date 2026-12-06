#!/bin/bash

# The task environment contains pytest and the editable Click checkout.
if pytest -q /tests/test_outputs.py -rA; then
  echo 1 > /logs/verifier/reward.txt
else
  echo 0 > /logs/verifier/reward.txt
fi
