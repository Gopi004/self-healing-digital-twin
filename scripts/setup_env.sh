#!/usr/bin/env bash
# M1 environment check and optional installer for Ubuntu 22.04+ / WSL2 / Ubuntu VM.
# Safe by default: --check (default) only reports status. --install opts into apt/pip.
# Never touches host network interfaces and has no cloud dependency.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
INSTALL=0
CHECK=1

usage() {
  cat <<'EOF'
Usage: scripts/setup_env.sh [--check|--install]

  --check    Report OS, Python, Mininet/OVS, attack tools and Python deps (default).
  --install  Install missing system packages (via sudo apt-get) and Python deps,
             then run the same checks and unit tests.
EOF
}

for arg in "${@:-}"; do
  case "$arg" in
    --check) CHECK=1; INSTALL=0 ;;
    --install) INSTALL=1 ;;
    -h|--help) usage; exit 0 ;;
    *) echo "Unknown option: $arg" >&2; usage; exit 2 ;;
  esac
done

MISSING_APT=()
MISSING_PY=()

ok()   { printf '  [OK]      %s\n' "$1"; }
miss() { printf '  [MISSING] %s\n' "$1"; }

echo "== OS =="
if grep -qi 'ubuntu' /etc/os-release; then
  ok "$(. /etc/os-release; echo "$PRETTY_NAME")"
else
  echo "  [WARN]    Non-Ubuntu Linux; Mininet/OVS install steps may differ"
fi
uname -a | sed 's/^/  /'

echo "== Python =="
if command -v python3 >/dev/null 2>&1; then
  PY_VER="$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")')"
  ok "python3 $PY_VER"
  python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)' \
    || { echo "Python 3.9+ required" >&2; exit 1; }
else
  echo "python3 is required" >&2
  exit 1
fi

echo "== System tools =="
for cmd in sudo mn ovs-ofctl tcpdump hping3 hydra nmap; do
  if command -v "$cmd" >/dev/null 2>&1; then
    ok "$cmd ($(command -v "$cmd"))"
  else
    miss "$cmd"
    MISSING_APT+=("$cmd")
  fi
done

echo "== Python packages =="
for mod in pandas pyarrow numpy sklearn flask scapy yaml pytest mininet; do
  if python3 -c "import $mod" >/dev/null 2>&1; then
    ok "$mod"
  else
    miss "$mod"
    MISSING_PY+=("$mod")
  fi
done

if [[ "$INSTALL" -eq 1 ]]; then
  echo "== Installing missing dependencies =="
  APT_MAP=(
    "mn:mininet"
    "ovs-ofctl:openvswitch-switch"
    "tcpdump:tcpdump"
    "hping3:hping3"
    "hydra:hydra"
    "nmap:nmap"
  )
  APT_PKGS=()
  for entry in "${APT_MAP[@]}"; do
    cmd="${entry%%:*}"; pkg="${entry#*:}"
    if ! command -v "$cmd" >/dev/null 2>&1; then
      APT_PKGS+=("$pkg")
    fi
  done
  if [[ ${#APT_PKGS[@]} -gt 0 ]]; then
    echo "  apt-get install: ${APT_PKGS[*]}"
    sudo apt-get update -qq
    sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${APT_PKGS[@]}"
  fi
  echo "  pip install -r requirements.txt"
  python3 -m pip install -r "$ROOT/requirements.txt"
  echo "== Rechecking =="
  MISSING_APT=()
  MISSING_PY=()
  for cmd in sudo mn ovs-ofctl tcpdump hping3 hydra nmap; do
    if command -v "$cmd" >/dev/null 2>&1; then
      ok "$cmd"
    else
      miss "$cmd"
      MISSING_APT+=("$cmd")
    fi
  done
  for mod in pandas pyarrow numpy sklearn flask scapy yaml pytest mininet; do
    if python3 -c "import $mod" >/dev/null 2>&1; then
      ok "$mod"
    else
      miss "$mod"
      MISSING_PY+=("$mod")
    fi
  done
fi

echo "== Unit tests (non-Mininet) =="
(cd "$ROOT" && python3 -m pytest -m "not mininet" -q)

echo "== Summary =="
if [[ ${#MISSING_APT[@]} -gt 0 ]]; then
  echo "Missing system tools: ${MISSING_APT[*]} (re-run with --install on Ubuntu/WSL2/VM)"
fi
if [[ ${#MISSING_PY[@]} -gt 0 ]]; then
  echo "Missing Python packages: ${MISSING_PY[*]} (run python3 -m pip install -r requirements.txt)"
fi
echo "Done. Mininet integration tests require sudo and run locally:"
echo "  sudo \$(which python) -m pytest -m mininet"
