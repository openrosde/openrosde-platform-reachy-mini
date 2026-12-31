#!/bin/bash

# This script checks the driver of the Reachy Mini and the example behavior in both simulations of the platform, as part of the CI of OpenRoSDE.
# It starts the bringup of MuJoCo without its viewer, then that of the simulated motors, and runs 'ci/check-simulated-robot.py' against each, which checks the topics, the skills, the targets, and a cancel, then the example behavior of FlexBE.
# It starts nothing in a container with a network interface other than the loopback that is up, so that only a simulated robot can move, as in the container of the CI, which is disconnected from every network before any check runs.
# 'ci/check-no-motion.bash' of the core allows its launch files, since 'ci/allowed-simulation-launches.txt' names them.
#
# Usage: bash ./ci/check-simulated-robot.bash

################################################################################

# Resolve the folder of the checks, and name the logs of the bringup and of the behavior.
OPENROSDE_REACHY_MINI_CI_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPENROSDE_REACHY_MINI_LAUNCH_LOG_FILE="$(mktemp /tmp/openrosde-reachy-mini-bringup-XXXXXX.log)"
OPENROSDE_REACHY_MINI_BEHAVIOR_LOG_FILE="$(mktemp /tmp/openrosde-reachy-mini-behavior-XXXXXX.log)"
OPENROSDE_REACHY_MINI_STARTED_PIDS=()

# Refuse to start any node while a network interface other than the loopback is up, whose flags carry 'IFF_UP' (0x1).
# An entry of '/sys/class/net/' without flags, such as 'bonding_masters', is no interface.
for OPENROSDE_REACHY_MINI_NETWORK_INTERFACE_DIR in /sys/class/net/*; do
  OPENROSDE_REACHY_MINI_NETWORK_INTERFACE="$(basename "${OPENROSDE_REACHY_MINI_NETWORK_INTERFACE_DIR}")"
  if [ "${OPENROSDE_REACHY_MINI_NETWORK_INTERFACE}" = "lo" ] || [ ! -f "${OPENROSDE_REACHY_MINI_NETWORK_INTERFACE_DIR}/flags" ]; then
    continue
  fi
  if (( $(cat "${OPENROSDE_REACHY_MINI_NETWORK_INTERFACE_DIR}/flags") & 0x1 )); then
    echo "Error: The network interface '${OPENROSDE_REACHY_MINI_NETWORK_INTERFACE}' is up, so this check starts no node: run it in a container without network, as the CI does."
    exit 1
  fi
done

################################################################################

# Keep the discovery of ROS 2 on the loopback, in a domain of its own, apart from the nodes that an earlier check of the job left.
export ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST
export ROS_DOMAIN_ID=77
export PYTHONUNBUFFERED=1
unset ROS_STATIC_PEERS

# Stop everything this script started, process group after process group, since the driver puts the robot to sleep before it ends.
function openrosde-reachy-mini-stop-started-processes () {
  local OPENROSDE_REACHY_MINI_STARTED_PID OPENROSDE_REACHY_MINI_WAITED_SECONDS
  for OPENROSDE_REACHY_MINI_STARTED_PID in "${OPENROSDE_REACHY_MINI_STARTED_PIDS[@]}"; do
    kill -INT -- "-${OPENROSDE_REACHY_MINI_STARTED_PID}" > /dev/null 2>&1
    for OPENROSDE_REACHY_MINI_WAITED_SECONDS in $(seq 1 15); do
      kill -0 -- "-${OPENROSDE_REACHY_MINI_STARTED_PID}" > /dev/null 2>&1 || break
      sleep 1
    done
    kill -KILL -- "-${OPENROSDE_REACHY_MINI_STARTED_PID}" > /dev/null 2>&1
  done
  OPENROSDE_REACHY_MINI_STARTED_PIDS=()
}

# Print the end of the logs when the check failed, before the shutdown fills them, then stop everything.
function openrosde-reachy-mini-end-check () {
  local OPENROSDE_REACHY_MINI_CHECK_EXIT_CODE=$?
  if [ "${OPENROSDE_REACHY_MINI_CHECK_EXIT_CODE}" -ne 0 ]; then
    echo "End of the log of the bringup:"
    tail -n 60 "${OPENROSDE_REACHY_MINI_LAUNCH_LOG_FILE}"
    echo "End of the log of the behavior:"
    tail -n 60 "${OPENROSDE_REACHY_MINI_BEHAVIOR_LOG_FILE}"
  fi
  openrosde-reachy-mini-stop-started-processes
  rm -f "${OPENROSDE_REACHY_MINI_LAUNCH_LOG_FILE}" "${OPENROSDE_REACHY_MINI_BEHAVIOR_LOG_FILE}"
  exit "${OPENROSDE_REACHY_MINI_CHECK_EXIT_CODE}"
}
trap openrosde-reachy-mini-end-check EXIT

################################################################################

# Start the simulation in MuJoCo, without its viewer, in a process group of its own, then run the client.
echo "Starting the Reachy Mini in MuJoCo, with no network..."
setsid ros2 launch openrosde_reachy_mini_launch reachy_mini_bringup_default_mujoco.launch.xml gui:=false < /dev/null > "${OPENROSDE_REACHY_MINI_LAUNCH_LOG_FILE}" 2>&1 &
OPENROSDE_REACHY_MINI_STARTED_PIDS+=($!)
timeout 240 python3 "${OPENROSDE_REACHY_MINI_CI_DIR}/check-simulated-robot.py" --behavior-log "${OPENROSDE_REACHY_MINI_BEHAVIOR_LOG_FILE}" || exit 1
openrosde-reachy-mini-stop-started-processes

# Start the driver on its simulated motors in the same way, then run the client again.
echo "Starting the Reachy Mini on simulated motors, with no network..."
setsid ros2 launch openrosde_reachy_mini_launch reachy_mini_bringup_default_simulation.launch.xml < /dev/null > "${OPENROSDE_REACHY_MINI_LAUNCH_LOG_FILE}" 2>&1 &
OPENROSDE_REACHY_MINI_STARTED_PIDS+=($!)
timeout 240 python3 "${OPENROSDE_REACHY_MINI_CI_DIR}/check-simulated-robot.py" --behavior-log "${OPENROSDE_REACHY_MINI_BEHAVIOR_LOG_FILE}"
