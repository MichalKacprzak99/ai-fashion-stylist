#!/usr/bin/env bash
set -euo pipefail

script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo_root=$(cd -- "${script_dir}/../../../../" && pwd)
cd "$repo_root"

heartbeat_interval=10
last_heartbeat=$(date +%s)

printf '[verification] running make format\n'
make format

declare -A pids=()
declare -A logs=()
declare -A reaped=()

start_task() {
  local name=$1
  local log_file
  log_file=$(mktemp)
  logs["$name"]=$log_file
  (
    set -euo pipefail
    make "$name"
  ) >"$log_file" 2>&1 &
  pids["$name"]=$!
  printf '[verification] started make %s (pid %s)\n' "$name" "${pids[$name]}"
}

print_log() {
  local name=$1
  local log_file=${logs[$name]}
  printf '\n[%s]\n' "$name"
  cat "$log_file"
}

cleanup() {
  local pid
  for pid in "${pids[@]}"; do
    if kill -0 "$pid" 2>/dev/null; then
      kill "$pid" 2>/dev/null || true
    fi
  done
}

trap cleanup EXIT INT TERM

start_task lint
start_task typecheck
start_task test

failed_task=""
completed=0

while (( completed < 3 )); do
  running=false

  for name in lint typecheck test; do
    if [[ -n ${reaped[$name]:-} ]]; then
      continue
    fi

    pid=${pids[$name]}
    if kill -0 "$pid" 2>/dev/null; then
      running=true
      continue
    fi

    if wait "$pid"; then
      print_log "$name"
      printf '[verification] make %s passed\n' "$name"
    else
      print_log "$name"
      printf '[verification] make %s failed\n' "$name"
      failed_task=$name
    fi

    reaped[$name]=1
    ((completed++))

    if [[ -n $failed_task ]]; then
      break
    fi
  done

  if [[ -n $failed_task ]]; then
    break
  fi

  if [[ $running == true ]]; then
    now=$(date +%s)
    if (( now - last_heartbeat >= heartbeat_interval )); then
      printf '[heartbeat] verification checks still running...\n'
      last_heartbeat=$now
    fi
    sleep 1
  fi
done

if [[ -n $failed_task ]]; then
  cleanup
  for name in lint typecheck test; do
    if [[ -z ${reaped[$name]:-} ]]; then
      pid=${pids[$name]}
      wait "$pid" 2>/dev/null || true
    fi
  done
  exit 1
fi

printf '\n[verification] all checks passed\n'
