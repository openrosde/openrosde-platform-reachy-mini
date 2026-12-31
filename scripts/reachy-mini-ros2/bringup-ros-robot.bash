#!/bin/bash

# This script brings up the Reachy Mini Wireless robot on ROS 2 by SSH, as 'BRINGUP-ROS-ROBOT.bash' calls it when 'reachy-mini-ros2' is the active platform.
# It runs with every 'OPENROSDE_*' variable exported by 'scripts/load-openrosde-env.bash'.
# The robot runs ROS 2 in the container 'reachy-mini-ros' of the SocialMinds Lab on its own computer, set up as its guide describes, with the user 'pollen', and shares the domain 'OPENROSDE_ROS2_DOMAIN_ID' of the container.
# https://github.com/socialminds-ai/reachy-mini-ros2#1-installation-turn-a-reachy-mini-into-a-ros-robot
# The driver turns the motors on and moves the robot as soon as it starts, so run this script only beside the robot.
# ROS 2 has no master, so the argument that 'BRINGUP-ROS-ROBOT.bash' passes is not read.
#
# Usage: bash ./scripts/reachy-mini-ros2/bringup-ros-robot.bash [rosmaster-hostname]

################################################################################

# Check that a person holds the terminal, since 'Ctrl+C' in it is what sends the robot to sleep.
if ! [ -t 0 ]; then
  echo "Error: The bringup of the Reachy Mini needs a terminal, where 'Ctrl+C' sends the robot to sleep and turns its motors off."
  exit 1
fi

# Take the motors from the software of Pollen Robotics, and from the service of the driver where it is installed, stop the driver of an earlier bringup and wait until it has sent the robot to sleep, then start the driver, the robot model, and the camera.
# The driver speaks the default middleware of ROS 2, as the container of OpenRoSDE does, rather than Zenoh, which the container of the robot takes by default.
# The microphones and the speaker stay off, and so do the taps on the head that would wake the robot up.
# The driver stays in the foreground, so that 'Ctrl+C' stops it, which sends the robot to sleep and turns its motors off.
# Only the computer of the robot says that the driver has stopped, since a lost connection leaves it running.
echo "Starting the driver on '${OPENROSDE_ROBOT_HOSTNAME}', which moves the robot. Press 'Ctrl+C' to send it to sleep and to turn its motors off."
if ! ssh -t -l pollen "${OPENROSDE_ROBOT_HOSTNAME}" '
sudo systemctl stop reachy-mini-daemon || exit 1;
if systemctl cat reachy-mini-driver-docker > /dev/null 2>&1; then sudo systemctl stop reachy-mini-driver-docker || exit 1; fi;
docker exec reachy-mini-ros pkill -INT -f "ros2 launch reachy_mini";
for waited_seconds in $(seq 1 20); do docker exec reachy-mini-ros pgrep -x driver_node > /dev/null || break; sleep 1; done;
if docker exec reachy-mini-ros pgrep -x driver_node > /dev/null; then echo "Error: An earlier driver still holds the motors."; exit 1; fi;
docker exec -it -e RMW_IMPLEMENTATION=rmw_fastrtps_cpp -e ROS_AUTOMATIC_DISCOVERY_RANGE=SUBNET -e ROS_DOMAIN_ID='"${OPENROSDE_ROS2_DOMAIN_ID}"' reachy-mini-ros bash -c "exec ros2 launch reachy_mini driver.launch.py audio:=false" || exit 1;
echo "The driver has stopped. Run '\''sudo systemctl start reachy-mini-daemon'\'' on the robot to give it back to the software of Pollen Robotics."
'; then
  echo "Error: The bringup failed or lost its connection to '${OPENROSDE_ROBOT_HOSTNAME}', so the driver may still run and hold the motors. Run this script again to take it back, then press 'Ctrl+C' to send the robot to sleep."
  echo "Once the driver has stopped, run 'sudo systemctl start reachy-mini-daemon' on the robot to give it back to the software of Pollen Robotics."
  exit 1
fi
