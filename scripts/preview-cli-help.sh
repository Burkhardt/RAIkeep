#!/usr/bin/env bash
# Preview local builds only. Never installs tools or invokes a mutating verb.
set -euo pipefail
repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
selected="${1:-all}"
case "$selected" in
  all) tools=(pits jpit cava bitola iorg raid rail amafu) ;;
  pits|cava|bitola|umgodi|jpit|jsonpit|iorg|raid|rail|amafu) tools=("$selected") ;;
  *) printf 'Usage: %s [all|pits|cava|bitola|umgodi|jpit|jsonpit|iorg|raid|rail|amafu] [command] [-h|--help]\n' "$0" >&2; exit 2 ;;
esac
# Construct only help invocations. Never pass arbitrary arguments to a writer.
if (( $# )); then shift; fi
verb=""
case "${1:-}" in
  ""|-h|--help) ;;
  *) verb="$1"; shift ;;
esac
if (( $# > 1 )) || [[ $# == 1 && "$1" != -h && "$1" != --help ]]; then
  printf 'Preview accepts only a command name and -h or --help.\n' >&2
  exit 2
fi
if [[ -n "$verb" ]]; then
  case "$selected:$verb" in
    bitola:check) ;;
    pits:*|cava:*|umgodi:*|jpit:*|jsonpit:*)
      case "$verb" in
        list|ls|get|seed|add|export|grep|history|revoke|reinstate|audit|delete-property|del-prop|delete-item|del|maintain) ;;
        *) printf 'Unknown pit command: %s\n' "$verb" >&2; exit 2 ;;
      esac ;;
    *) printf 'No command preview for %s %s\n' "$selected" "$verb" >&2; exit 2 ;;
  esac
  set -- "$verb" --help
else
  set -- --help
fi
for tool in "${tools[@]}"; do
  printf '\n%s local help preview\n\n' "$tool"
  if [[ "$tool" == umgodi || "$tool" == jpit || "$tool" == jsonpit ]]; then
    PYTHONPATH="$repo_root/umgodi-json:$repo_root/inqaba${PYTHONPATH:+:$PYTHONPATH}" \
      "${PYTHON:-python3}" -c 'import sys; sys.argv.pop(0); from umgodi.cli import main; sys.exit(main())' "$tool" "$@"
    continue
  fi
  case "$tool" in
    cava) node "$repo_root/cava-json/dist/cli.js" "$@"; continue ;;
    bitola) node "$repo_root/bitola/dist/cli.js" "$@"; continue ;;
    pits) assembly=PitSeeder/pits/bin/Debug/net11.0/pits.dll ;;
    iorg) assembly=ImgSeeder/bin/Debug/net11.0/ImgSeeder.dll ;;
    raid) assembly=RaidSeeder/raid/bin/Debug/net11.0/raid.dll ;;
    rail) assembly=RaiGuard/rail/bin/Debug/net11.0/rail.dll ;;
    amafu) assembly=Amafu/amafu/bin/Debug/net11.0/amafu.dll ;;
  esac
  if [[ ! -f "$repo_root/$assembly" ]]; then
    printf 'Missing local build. Run dotnet build RAIkeep.slnx first.\n' >&2
    exit 1
  fi
  dotnet "$repo_root/$assembly" "$@"
done
