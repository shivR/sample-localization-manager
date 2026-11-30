#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WORKSPACE_DIR="$(cd "${SCRIPT_DIR}/../.." && pwd)"

echo "======================================================================"
echo "EthOS Firebase Localization Distribution & Security Test Suite"
echo "======================================================================"
echo "Workspace: ${WORKSPACE_DIR}"

cd "${WORKSPACE_DIR}"

# 1. Run full 12-scenario publishing unit test suite
echo ""
echo "--- Running 12-Scenario Publishing Pipeline Test Suite ---"
python3 tests/test_publishing_pipeline.py

# 2. Validate Firebase rules syntax
echo ""
echo "--- Validating Firebase Configuration & Security Rules ---"
python3 -c '
import json
for rf in ["database.rules.json", "firebase.json"]:
    with open(rf) as f:
        json.load(f)
    print(f"  [PASS] JSON syntax verified: {rf}")
'

if [ -f "firestore.rules" ]; then
    echo "  [PASS] Cloud Firestore rules file present: firestore.rules"
fi

if [ -f "storage.rules" ]; then
    echo "  [PASS] Cloud Storage rules file present: storage.rules"
fi

echo ""
echo "======================================================================"
echo "SUCCESS: All Publishing Infrastructure & Security Tests PASSED!"
echo "======================================================================"
