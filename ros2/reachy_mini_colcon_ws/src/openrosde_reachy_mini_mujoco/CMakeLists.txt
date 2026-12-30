cmake_minimum_required(VERSION 3.10)
project(openrosde_reachy_mini_mujoco)

find_package(ament_cmake REQUIRED)

# Install the node of the simulation.
install(PROGRAMS scripts/mujoco_reachy_mini.py
  DESTINATION lib/${PROJECT_NAME}
)

ament_package()
