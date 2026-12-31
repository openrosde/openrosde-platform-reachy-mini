# Pollen Robotics Reachy Mini on ROS 2

Platform-specific documentation for the [Pollen Robotics Reachy Mini](https://pollen-robotics.com/reachy-mini/) on ROS 2 Lyrical Luth within OpenRoSDE.
The Reachy Mini is a small desktop robot with a head on six rods, a body that turns, and two antennas, which nine motors move.

> [!WARNING]
> **This platform is experimental: it was only tested in simulation, and never on a real Reachy Mini.**
> Read the section [Real Robot](#-real-robot) before you start anything that reaches a real one.

## 🔗 External Resources

- Reachy Mini: [https://github.com/pollen-robotics/reachy_mini](https://github.com/pollen-robotics/reachy_mini)
- ROS 2 driver of the SocialMinds Lab, IIIA-CSIC: [https://github.com/socialminds-ai/reachy-mini-ros2](https://github.com/socialminds-ai/reachy-mini-ros2)
- MuJoCo: [https://mujoco.org/](https://mujoco.org/)
- ROS 2 in OpenRoSDE: [https://github.com/openrosde/openrosde/blob/dev/docs/ros2.md](https://github.com/openrosde/openrosde/blob/dev/docs/ros2.md)

## ⚙️ Platform Configuration

Clone this platform into `extensions/` of the core of OpenRoSDE, then switch to the platform:

```shell
git clone https://github.com/openrosde/openrosde-platform-reachy-mini.git extensions/openrosde-platform-reachy-mini
bash ./SWITCH-ROBOT-PLATFORM.bash reachy-mini-ros2
```

| Item      | Value                                                                                                                                     |
| --------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Image     | `reachy-mini-ros2-devel`, built from `docker/reachy-mini-ros2-devel/Dockerfile` on `openrosde-base-ros2`                                  |
| Workspace | `ros2/reachy_mini_colcon_ws/`, with `openrosde_reachy_mini_launch`, `openrosde_reachy_mini_mujoco`, and `openrosde_reachy_mini_behaviors` |
| Panes     | `tmux/reachy-mini-ros2.panes`, in the layouts `default-mujoco`, `default-simulation`, and `default-realworld`                             |
| Domain    | `OPENROSDE_ROS2_DOMAIN_ID=0`, which every machine of the session must share                                                               |

## 🧸 Simulated Robot

Two layouts run the same driver as a real robot, `reachy_mini_driver_cpp`, and neither opens a serial port:

| Layout               | Motors                                                                                  |
| -------------------- | --------------------------------------------------------------------------------------- |
| `default-mujoco`     | MuJoCo moves the model of Pollen Robotics, with its masses and with ideal motors        |
| `default-simulation` | The driver keeps nine motors in memory, which reach every goal at once, without physics |

The ideal motors of MuJoCo push with up to 20 N·m, far more than those of the robot.
Only the body and the six rods have a limit on their angles there, while the antennas turn without an end.
A motion that works in MuJoCo can thus still be too fast or too heavy for a real robot.

Open the `tmux` session in MuJoCo, whose panes start the bringup and RViz, each after you press `l`:

```shell
bash ./RUN-TMUX-SESSION.bash "${USER}" default-mujoco
```

The robot starts asleep, with its head down, and takes the skills and the targets below:

- Wake it up:

    ```shell
    ros2 action send_goal /skill/wake_up motions_skills/action/ReplayMotion "{}"
    ```

- Play a recorded motion, whose name `/skill/list_motions` gives:

    ```shell
    ros2 action send_goal /skill/replay_motion motions_skills/action/ReplayMotion "{name: 'cheerful1'}"
    ```

- Send it back to sleep:

    ```shell
    ros2 action send_goal /skill/go_to_sleep std_skills/action/Empty "{}"
    ```

> [!NOTE]
> The simulation covers the motors alone, so it publishes no camera image and plays no sound.

## 🤖 Robot Driver

| Name                                   | Type                                        | Content                                                                     |
| -------------------------------------- | ------------------------------------------- | --------------------------------------------------------------------------- |
| `/joint_states`                        | `sensor_msgs/msg/JointState`                | Positions of the nine motors, 50 times per second                           |
| `/reachy_mini_driver/head_pose`        | `geometry_msgs/msg/PoseStamped`             | Pose of the head, counted from its rest pose                                |
| `/tf`                                  | `tf2_msgs/msg/TFMessage`                    | Transforms of the head and of the six rods, beside those of the robot model |
| `/skill/list_motions`                  | Service `motions_skills/srv/ListMotions`    | Names of the recorded motions                                               |
| `/skill/wake_up`                       | Action `motions_skills/action/ReplayMotion` | **Moves the robot**: wakes it up                                            |
| `/skill/replay_motion`                 | Action `motions_skills/action/ReplayMotion` | **Moves the robot**: plays a recorded motion                                |
| `/skill/go_to_sleep`                   | Action `std_skills/action/Empty`            | **Moves the robot**: sends it to sleep                                      |
| `/skill/look_at`                       | Action `interaction_skills/action/LookAt`   | **Moves the robot**: looks at a point                                       |
| `/reachy_mini_driver/target_head_pose` | `geometry_msgs/msg/PoseStamped`             | **Moves the robot**: pose of the head, counted from its rest pose           |
| `/reachy_mini_driver/target_antennas`  | `reachy_mini_msgs/msg/AntennasTarget`       | **Moves the robot**: angles of the antennas                                 |
| `/reachy_mini_driver/target_body_yaw`  | `std_msgs/msg/Float64`                      | **Moves the robot**: angle of the body                                      |

The rest pose is the one that `/skill/wake_up` ends in, with the head upright and centered, and both poses of the head count from it, in meters along the axes of `base_link`.
The transform `head` of `/tf` counts from `base_link` itself, 0.177 m lower, so never send a pose read from `/tf` as a target of the head.

The driver comes from the package repository of the SocialMinds Lab, a community project that Pollen Robotics does not maintain.
That repository keeps only the newest version of its packages, so the image takes the version of the day it is built, and the checks of this platform passed with the version `1.13.0`.

> [!WARNING]
> On a real Reachy Mini, this driver turns the motors on and moves the robot as soon as it starts, so never start it on one without a person beside it.
> No launch file of this platform opens the serial port of a robot, and only the bringup script of the section [Real Robot](#-real-robot) starts the driver on one.

## 📡 Real Robot

> [!CAUTION]
> This layout has never run with a real Reachy Mini, only with a second container that took the place of the robot.
> Clear the space around the robot and stay beside it, since its driver turns the motors on and moves the robot as soon as it starts.

The layout `default-realworld` is for the Reachy Mini Wireless, whose motors hang on the computer inside the robot, so the driver runs there, in the container `reachy-mini-ros` of the SocialMinds Lab.
The Reachy Mini Lite, whose motors hang on a USB cable, has no layout yet.

1. Set up the computer of the robot once, as section 1 of the guide of the driver describes, and keep the software of Pollen Robotics as the default at boot, its option A: [https://github.com/socialminds-ai/reachy-mini-ros2](https://github.com/socialminds-ai/reachy-mini-ros2).
2. Set the address of the robot in `.env.custom`, as a host name such as `reachy-mini.local` or as an IP address, then run the container again:

    ```shell
    OPENROSDE_ROS_REMOTE_HOSTNAME=reachy-mini.local
    OPENROSDE_ROBOT_HOSTNAME=reachy-mini.local
    ```

3. Bring up the robot, which asks for the password of its user `pollen`, takes the motors from the software of Pollen Robotics, and starts the driver, the robot model, and the camera:

    ```shell
    bash ./BRINGUP-ROS-ROBOT.bash <robot-hostname> #[docker-project]
    ```

    The script connects to the robot that `OPENROSDE_ROBOT_HOSTNAME` names, whatever `<robot-hostname>` says, so check the address that it prints before you type the password.
    The robot lowers its head, then moves its antennas twice, which says that it is ready.

4. Keep that terminal open, and open the `tmux` session of the real robot in another one, with RViz, which also shows the images of the camera, from `/camera/image_raw/ffmpeg`:

    ```shell
    bash ./RUN-TMUX-SESSION.bash "${USER}" default-realworld
    ```

5. Press `Ctrl+C` in the terminal of the bringup to stop, which sends the robot to sleep and turns its motors off.
6. Give the robot back to the software of Pollen Robotics with `sudo systemctl start reachy-mini-daemon` on the robot.

> [!WARNING]
> The driver keeps running on the robot and holds its motors when the connection to the robot is lost.
> Run the bringup again to take the robot back, then press `Ctrl+C` to send it to sleep.

> [!IMPORTANT]
> The container and the robot must run the same middleware, Fast DDS by default, in the same domain.
> The container of the robot takes Zenoh by default, so the bringup script starts the driver with Fast DDS, and a driver that anything else started stays invisible to OpenRoSDE.

The skills and the targets of the section [Robot Driver](#-robot-driver) then move the real robot, and so does the example behavior.
The microphones, the speaker, and the taps on the head that would wake the robot up stay off.

## 📋 Launch Files Reference

The [`openrosde_reachy_mini_launch`](../../ros2/reachy_mini_colcon_ws/src/openrosde_reachy_mini_launch/README.md) package lists the launch files of the platform.

## 🧪 FlexBE Behavior

The `openrosde_reachy_mini_flexbe_behaviors` package provides an example behavior that wakes the robot up, plays a recorded motion, and sends it back to sleep, with `ReachyMiniSkillState` of `openrosde_reachy_mini_flexbe_states`.

```shell
ros2 launch openrosde_launch flexbe_webui_default.launch.xml
```

Start the bringup of a simulation, then load the `Reachy Mini Example Behavior` behavior in the WebUI and start it.
Set its parameter `motion` to another name that `/skill/list_motions` gives to play another motion.

> [!WARNING]
> The behavior moves the robot, and has never run on a real Reachy Mini.
> Beside a real one, clear the space around its head and its antennas, and stay beside it.

## 🧪 Continuous Integration

- `ci/check-in-container.bash` runs `ci/check-simulated-robot.bash` in a container with no network, which starts the robot in MuJoCo without a window, then on simulated motors.
- `ci/check-simulated-robot.py` checks the topics, the skills, the targets, an unknown motion, a cancel, and the example behavior in each.
- The workflow `test-with-openrosde.yml` also builds the workspace, checks the robot model through `rosbridge`, and resolves every launch entry point of the panes, with the files that it includes and the programs that it runs.
