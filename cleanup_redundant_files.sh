#!/bin/bash

echo "=========================================="
echo "Cleaning Up Redundant Files"
echo "=========================================="
echo ""

cd ~/Desktop/Kiro

# Files to KEEP (Essential for submission):
# - README.md (main entry point)
# - PROJECT_SUMMARY.md (project overview)
# - ASSESSMENT_SUBMISSION.md (submission guide)
# - QUICK_REFERENCE.md (command reference)
# - docs/* (all documentation)
# - services/* (all source code)
# - frontend/* (dashboard code)
# - infra/* (infrastructure)
# - demo/* (demo materials)
# - tests/* (test scripts)
# - REAL_OUTPUT/* (real system output)

# Files to REMOVE (Redundant/Helper files):
echo "Removing redundant documentation files..."

# Remove duplicate/redundant instruction files
rm -f INSTRUCTIONS.md              # Redundant - info in README.md and docs/
rm -f START_HERE.md                # Redundant - info in README.md
rm -f SETUP_AND_RUN.md             # Redundant - info in docs/setup_local.md
rm -f IMPLEMENTATION_COMPLETE.md   # Redundant - info in PROJECT_SUMMARY.md
rm -f RUN_ME_FIRST.txt             # Redundant - info in README.md
rm -f VISUAL_GUIDE.txt             # Redundant - nice to have but not essential
rm -f DEMO_RESULTS.md              # Redundant - results in REAL_OUTPUT/

echo "✓ Removed redundant documentation files"

# Remove helper scripts (keep only essential ones)
echo "Removing redundant helper scripts..."

rm -f run_demo_without_docker.sh   # Was for simulation - not needed now
rm -f run_complete_demo.sh         # Redundant - use capture_real_output.sh
rm -f generate_final_report.sh     # Redundant - use capture_real_output.sh
rm -f fix_and_start.sh             # Temporary helper - not needed
rm -f check_system.sh              # Redundant - commands in QUICK_REFERENCE.md
rm -f verify_setup.sh              # Redundant - setup verified

echo "✓ Removed redundant helper scripts"

# Remove simulated evidence (keep only REAL_OUTPUT)
echo "Removing simulated evidence..."

rm -rf evidence/                   # Simulated data - we have REAL_OUTPUT now
rm -rf final_submission/           # Redundant - will be in submission package

echo "✓ Removed simulated evidence"

# Keep only essential scripts
echo ""
echo "Essential scripts kept:"
echo "  ✓ capture_real_output.sh       - Captures real system output"
echo "  ✓ create_submission_package.sh - Creates final submission"
echo "  ✓ demo/run_local_demo.sh       - Demo launcher"
echo "  ✓ tests/*.sh                   - Test scripts"

echo ""
echo "Essential documentation kept:"
echo "  ✓ README.md                    - Main entry point"
echo "  ✓ PROJECT_SUMMARY.md           - Project overview"
echo "  ✓ ASSESSMENT_SUBMISSION.md     - Submission guide"
echo "  ✓ QUICK_REFERENCE.md           - Command reference"
echo "  ✓ docs/*                       - All documentation"

echo ""
echo "Essential code kept:"
echo "  ✓ services/*                   - All 8 microservices"
echo "  ✓ frontend/*                   - React dashboard"
echo "  ✓ infra/*                      - Docker Compose + Terraform"
echo "  ✓ grafana/*                    - Dashboard configs"
echo "  ✓ demo/*                       - Demo materials"
echo "  ✓ tests/*                      - Test scripts"

echo ""
echo "Real output kept:"
echo "  ✓ REAL_OUTPUT/*                - All real system output"

echo ""
echo "=========================================="
echo "✅ Cleanup Complete!"
echo "=========================================="
echo ""
echo "Project structure is now clean and organized."
echo ""
echo "What remains:"
echo "  - Essential documentation (4 files)"
echo "  - Complete source code"
echo "  - Real system output"
echo "  - Demo materials"
echo "  - Test scripts"
echo ""
echo "Ready for final submission package!"
echo ""
