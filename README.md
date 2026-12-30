<p align="center">
  <a href="https://openrosde.org/">
    <img src="https://raw.githubusercontent.com/openrosde/.github/main/profile/assets/robots/reachy-mini.svg" alt="Silhouette of the Reachy Mini" width="192" height="192">
  </a>
</p>

# OpenRoSDE Platform Reachy Mini

The Pollen Robotics Reachy Mini platform of [OpenRoSDE](https://github.com/openrosde/openrosde), read "Open Robotic SDE", the open-source Software Development Environment for collaborative robotics research maintained by [Coarobo GK](https://coarobo.com/): `reachy-mini-ros2` on ROS 2 Lyrical.
It is an extension that OpenRoSDE finds by name once it is cloned into `extensions/openrosde-platform-reachy-mini/` of the core.

[![Test with OpenRoSDE](https://github.com/openrosde/openrosde-platform-reachy-mini/actions/workflows/test-with-openrosde.yml/badge.svg?branch=main)](https://github.com/openrosde/openrosde-platform-reachy-mini/actions/workflows/test-with-openrosde.yml)
[![ROS 2 Lyrical](https://img.shields.io/badge/ROS_2_Lyrical-Framework-blue?logo=ros&logoColor=white)](https://docs.ros.org/en/lyrical/)
[![MuJoCo](https://img.shields.io/badge/MuJoCo-Simulator-blue)](https://mujoco.org/)
[![Docker](https://img.shields.io/badge/Docker-Image-blue?logo=docker&logoColor=white)](https://www.docker.com/)
[![OpenRoSDE](https://img.shields.io/badge/OpenRoSDE-Platform-blue)](https://github.com/openrosde/openrosde)

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-green)](LICENSE)

> [!WARNING]
> This platform has only run in simulation, and never with a real Reachy Mini yet.

## 🤖 Robot Platform

| Platform           | Robot                                                                         | ROS           | Documentation                                                                        |
| ------------------ | ----------------------------------------------------------------------------- | ------------- | ------------------------------------------------------------------------------------ |
| `reachy-mini-ros2` | [Pollen Robotics Reachy Mini](https://github.com/pollen-robotics/reachy_mini) | ROS 2 Lyrical | [docs/robot-platforms/reachy-mini-ros2.md](docs/robot-platforms/reachy-mini-ros2.md) |

The layout `default-mujoco` simulates the robot in MuJoCo, and `default-simulation` runs its driver on simulated motors without physics.
The layout `default-realworld` reaches a Reachy Mini Wireless over the network, and has never run with a real one.

## 🚀 Quick Start

> [!IMPORTANT]
> The core runs this platform from its branch `feat/run-platforms-on-ros2`, until this pull request brings the branch into `dev`: https://github.com/openrosde/openrosde/pull/29

1. Clone and set up the core of OpenRoSDE on the Ubuntu development machine, as its [Quick Start](https://github.com/openrosde/openrosde#-quick-start) describes:

    ```shell
    git clone --branch feat/run-platforms-on-ros2 https://github.com/openrosde/openrosde.git && cd openrosde/
    bash ./SETUP-DEVEL-MACHINE.bash
    ```

    Reboot the machine, or log out and in again, so that your account may use Docker, then go back into `openrosde/`.

2. Clone this platform into `extensions/` of the core:

    ```shell
    git clone https://github.com/openrosde/openrosde-platform-reachy-mini.git extensions/openrosde-platform-reachy-mini
    ```

3. Switch to the platform:

    ```shell
    bash ./SWITCH-ROBOT-PLATFORM.bash reachy-mini-ros2
    ```

4. Build the Docker images, then run the container:

    ```shell
    bash ./BUILD-DOCKER-IMAGE.bash
    bash ./RUN-DOCKER-CONTAINER.bash
    ```

5. Inside the container, build the colcon workspaces:

    ```shell
    openrosde-initialize-new-container
    ```

6. Exit the container (`Ctrl+d`) and open the `tmux` session of the simulated robot:

    ```shell
    bash ./RUN-TMUX-SESSION.bash
    ```

The core needs no change to find the platform, since `bash ./SWITCH-ROBOT-PLATFORM.bash` lists every platform of the cloned extensions.
Update the platform with `git -C extensions/openrosde-platform-reachy-mini pull`.

## 📁 Directory Structure

| Path                                          | Content                                                                                                                                         |
| --------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------- |
| `env/reachy-mini-ros2.env`                    | Default setup of the platform, which `bash ./SWITCH-ROBOT-PLATFORM.bash reachy-mini-ros2` copies to `.env.custom` of the core.                  |
| `docker/docker-compose-reachy-mini-ros2.yaml` | Docker Compose overlay of the platform.                                                                                                         |
| `docker/reachy-mini-ros2-devel/Dockerfile`    | Platform image `reachy-mini-ros2-devel`, built on the image `openrosde-base-ros2` of the core.                                                  |
| `ros2/reachy_mini_colcon_ws/`                 | Colcon workspace with `openrosde_reachy_mini_launch`, `openrosde_reachy_mini_mujoco`, and `openrosde_reachy_mini_behaviors`.                    |
| `scripts/reachy-mini-ros2/`                   | Script that starts the driver on a real Reachy Mini Wireless by SSH, which `bash ./BRINGUP-ROS-ROBOT.bash` runs.                                |
| `tmux/reachy-mini-ros2.panes`                 | Panes of the `tmux` sessions of the platform.                                                                                                   |
| `ci/check-in-container.bash`                  | Check of the driver and of the example behavior in both simulations, through `ci/check-simulated-robot.bash` and `ci/check-simulated-robot.py`. |
| `ci/allowed-simulation-launches.txt`          | Launch files of the simulations that the check may start, which the CI of the core reads.                                                       |
| `docs/robot-platforms/reachy-mini-ros2.md`    | Documentation of the platform.                                                                                                                  |
| `.github/workflows/test-with-openrosde.yml`   | Workflow that tests this platform with the core of OpenRoSDE, as [Continuous Integration](#-continuous-integration) describes.                  |
| `LICENSE`                                     | Text of the Apache License 2.0.                                                                                                                 |
| `NOTICE`                                      | Notices of third-party software.                                                                                                                |

The layout is the one of the core, which the [Extensions](https://github.com/openrosde/openrosde/blob/dev/docs/extensions.md) guide of OpenRoSDE describes.

## 📖 Documentation

| Document                                                                                                      | Description                                                              |
| ------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| [Robot Platforms / Reachy Mini on ROS 2](docs/robot-platforms/reachy-mini-ros2.md)                            | Pollen Robotics Reachy Mini on ROS 2 Lyrical: simulation, driver, and CI |
| [`openrosde_reachy_mini_launch`](ros2/reachy_mini_colcon_ws/src/openrosde_reachy_mini_launch/README.md)       | Launch files of the platform                                             |
| [`openrosde_reachy_mini_mujoco`](ros2/reachy_mini_colcon_ws/src/openrosde_reachy_mini_mujoco/README.md)       | Reachy Mini in MuJoCo                                                    |
| [`openrosde_reachy_mini_behaviors`](ros2/reachy_mini_colcon_ws/src/openrosde_reachy_mini_behaviors/README.md) | FlexBE states and behaviors of the platform                              |
| [ROS 2](https://github.com/openrosde/openrosde/blob/dev/docs/ros2.md)                                         | How OpenRoSDE runs a platform on ROS 2 beside those on ROS 1             |
| [Basic Usage](https://github.com/openrosde/openrosde/blob/dev/docs/basic-usage.md)                            | Full setup guide of the core of OpenRoSDE                                |
| [Extensions](https://github.com/openrosde/openrosde/blob/dev/docs/extensions.md)                              | How OpenRoSDE finds the files of a cloned extension and tests it         |

## 🧪 Continuous Integration

`.github/workflows/test-with-openrosde.yml` runs on every push to `dev` or `main`, on every pull request, and by hand (`workflow_dispatch`).
It calls the reusable workflow `extension.yml` of the core, `openrosde/openrosde/.github/workflows/extension.yml@dev` with `core-ref: dev`, which publishes nothing:

- It checks out the core on `dev`, then the commit under test into `extensions/`, so that a pull request from a fork is tested too.
- It builds the image of the platform on the base image of the core for ROS 2, then builds the colcon workspace in it.
- It checks every launch entry point of the panes and the robot model.
- It runs `ci/check-in-container.bash` in a container with no network, which starts the robot in MuJoCo, then on simulated motors, and checks the topics, the skills, a cancel, and the example behavior in each.
- It also checks that no script of the CI can move a real robot.

The workflow cannot pass before `dev` of the core supports platforms on ROS 2, which the pull request of the [Quick Start](#-quick-start) brings.

## 🔗 External Resources

- OpenRoSDE: [https://github.com/openrosde/openrosde](https://github.com/openrosde/openrosde)
- OpenRoSDE website: [https://openrosde.org/](https://openrosde.org/)
- Coarobo GK: [https://coarobo.com/](https://coarobo.com/)
- Pollen Robotics Reachy Mini: [https://github.com/pollen-robotics/reachy_mini](https://github.com/pollen-robotics/reachy_mini)
- ROS 2 driver of the SocialMinds Lab, IIIA-CSIC: [https://github.com/socialminds-ai/reachy-mini-ros2](https://github.com/socialminds-ai/reachy-mini-ros2)
- MuJoCo: [https://mujoco.org/](https://mujoco.org/)

## 🐛 Reporting Issues

Please report any issue of this platform using the GitHub issue tracker: [https://github.com/openrosde/openrosde-platform-reachy-mini/issues](https://github.com/openrosde/openrosde-platform-reachy-mini/issues).
Report any issue of the scripts, the images, or the CI of OpenRoSDE in the issue tracker of the core: [https://github.com/openrosde/openrosde/issues](https://github.com/openrosde/openrosde/issues).

## 🤝 Contributing

- This repository uses explicit commit messages following the [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/) specification.
- Open pull requests into `dev`, where the workflow of [Continuous Integration](#-continuous-integration) tests them with the core.
- [`AGENTS.md`](AGENTS.md) holds the rules of this repository, for people and AI agents alike.
- This repository follows the conventions of the core, which [https://github.com/openrosde/openrosde/blob/dev/AGENTS.md](https://github.com/openrosde/openrosde/blob/dev/AGENTS.md) and [https://github.com/openrosde/openrosde/blob/dev/CONTRIBUTING.md](https://github.com/openrosde/openrosde/blob/dev/CONTRIBUTING.md) describe.
- The contributing guide of the organization applies to this repository, which has none of its own: [https://github.com/openrosde/.github/blob/main/CONTRIBUTING.md](https://github.com/openrosde/.github/blob/main/CONTRIBUTING.md).
- Report a security vulnerability privately, as the security policy of the organization describes: [https://github.com/openrosde/.github/blob/main/SECURITY.md](https://github.com/openrosde/.github/blob/main/SECURITY.md).

## 👥 Authors & Acknowledgment

OpenRoSDE is maintained by [Coarobo GK](https://coarobo.com/).
Its maintainers, authors, and contributors are listed in the README of the core: [https://github.com/openrosde/openrosde#-authors--acknowledgment](https://github.com/openrosde/openrosde#-authors--acknowledgment).
The driver for ROS 2 is the work of the SocialMinds Lab, IIIA-CSIC, and the recorded motions are those of Pollen Robotics.
Reachy Mini is a product of Pollen Robotics, which neither endorses nor maintains this repository, and neither does the SocialMinds Lab.

## ⚖️ License

```
Copyright 2026 Coarobo GK

Licensed under the Apache License, Version 2.0
```

See [`LICENSE`](LICENSE) for the license, and [`NOTICE`](NOTICE) for the notices of third-party software.

## 📜 Third-Party Software

This repository holds no third-party code.
The image `reachy-mini-ros2-devel` brings the third-party software below, each under its own license, as [`NOTICE`](NOTICE) records.

| Component                                                               | Source                                                                                                            | License                                                 |
| ----------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------- |
| Driver, robot model, and recorded motions of the Reachy Mini for ROS 2  | Debian packages `socialminds-ros-lyrical-*` of the SocialMinds Lab, from https://socialminds.doc.iiia.csic.es/apt | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| MuJoCo model of the Reachy Mini                                         | Python package `reachy_mini` 1.16.0 of Pollen Robotics, from https://github.com/pollen-robotics/reachy_mini       | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| MuJoCo 4.2.0 of Google DeepMind                                         | Python package `mujoco`, from https://github.com/google-deepmind/mujoco                                           | [Apache-2.0](https://spdx.org/licenses/Apache-2.0.html) |
| ROS 2 Lyrical and the other packages of the image `openrosde-base-ros2` | The core of OpenRoSDE, https://github.com/openrosde/openrosde                                                     | Per upstream, such as BSD, Apache-2.0, or MIT           |
