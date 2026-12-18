#!/usr/bin/env bash
# Graphical sudo askpass helper for Unity Ambiance Configurator.
# SPDX-License-Identifier: MIT
set -euo pipefail

prompt="${1:-Administrator password required for Unity Ambiance setup:}"

if command -v kdialog >/dev/null 2>&1; then
  exec kdialog --title "Unity Ambiance Configurator" --password "$prompt"
elif command -v ksshaskpass >/dev/null 2>&1; then
  exec ksshaskpass "$prompt"
elif command -v zenity >/dev/null 2>&1; then
  exec zenity --password --title="Unity Ambiance Configurator"
else
  printf 'No graphical askpass helper (kdialog/ksshaskpass/zenity) found.\n' >&2
  exit 1
fi
