# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/2.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [4.0.0-beta.1] - 2026-12-31

The first version of the Reachy Mini, on ROS 2 alone.
It goes with the core 4.0 of OpenRoSDE.
It is a beta, since this version has never run on a real Reachy Mini, so keep a person beside the robot, with its emergency stop at hand, for its first motions.

### Added

- The platform `reachy-mini-ros2` runs the Pollen Robotics Reachy Mini on ROS 2 Lyrical, in MuJoCo or on simulated motors, with a state of FlexBE that runs its skills, and stays experimental, since no real robot has run it (openrosde/openrosde#25).
- The layout `default-realworld` reaches a Reachy Mini Wireless over the network (#2).
- The simulation runs without a screen, such as over SSH (#2).

[Unreleased]: https://github.com/openrosde/openrosde-platform-reachy-mini/compare/v4.0.0-beta.1...dev
[4.0.0-beta.1]: https://github.com/openrosde/openrosde-platform-reachy-mini/releases/tag/v4.0.0-beta.1
