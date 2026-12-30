# Pollen Robotics Reachy Mini on ROS 2

Platform-specific documentation for the [Pollen Robotics Reachy Mini](https://pollen-robotics.com/reachy-mini/) on ROS 2 Lyrical Luth within OpenRoSDE.
The Reachy Mini is a small desktop robot with a head on six rods, a body that turns, and two antennas, which nine motors move.

> [!IMPORTANT]
> This platform runs in simulation alone, and has not run with a real Reachy Mini yet.

## 🔗 External Resources

- Reachy Mini: [https://github.com/pollen-robotics/reachy_mini](https://github.com/pollen-robotics/reachy_mini)
- ROS 2 driver of the SocialMinds Lab, IIIA-CSIC: [https://github.com/socialminds-ai/reachy-mini-ros2](https://github.com/socialminds-ai/reachy-mini-ros2)
- MuJoCo: [https://mujoco.org/](https://mujoco.org/)
- ROS 2 in OpenRoSDE: [https://github.com/openrosde/openrosde/blob/dev/docs/ros2.md](https://github.com/openrosde/openrosde/blob/dev/docs/ros2.md)

## ⚙️ Platform Configuration

Switch to the platform:

```shell
bash ./SWITCH-ROBOT-PLATFORM.bash reachy-mini-ros2
```

| Item      | Value                                                                                                                                     |
| --------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Image     | `reachy-mini-ros2-devel`, built from `docker/reachy-mini-ros2-devel/Dockerfile` on `openrosde-base-ros2`                                  |
| Workspace | `ros2/reachy_mini_colcon_ws/`, with `openrosde_reachy_mini_launch`, `openrosde_reachy_mini_mujoco`, and `openrosde_reachy_mini_behaviors` |
| Panes     | `tmux/reachy-mini-ros2.panes`, in the layouts `default-mujoco` and `default-simulation`                                                   |
| Domain    | `OPENROSDE_ROS2_DOMAIN_ID=0`, which every machine of the session must share                                                               |

## 🧸 Simulated Robot

Both layouts run the same driver as a real robot, `reachy_mini_driver_cpp`, and neither opens a serial port:

| Layout               | Motors                                                                                  |
| -------------------- | --------------------------------------------------------------------------------------- |
| `default-mujoco`     | MuJoCo moves the model of Pollen Robotics, with its masses and the limits of its motors |
| `default-simulation` | The driver keeps nine motors in memory, which reach every goal at once, without physics |

Open the `tmux` session in MuJoCo, whose panes start the bringup and RViz, each after a key press:

```shell
bash ./RUN-TMUX-SESSION.bash #[docker-project] default-mujoco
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
| `/reachy_mini_driver/head_pose`        | `geometry_msgs/msg/PoseStamped`             | Pose of the head                                                            |
| `/tf`                                  | `tf2_msgs/msg/TFMessage`                    | Transforms of the head and of the six rods, beside those of the robot model |
| `/skill/list_motions`                  | Service `motions_skills/srv/ListMotions`    | Names of the recorded motions                                               |
| `/skill/wake_up`                       | Action `motions_skills/action/ReplayMotion` | **Moves the robot**: wakes it up                                            |
| `/skill/replay_motion`                 | Action `motions_skills/action/ReplayMotion` | **Moves the robot**: plays a recorded motion                                |
| `/skill/go_to_sleep`                   | Action `std_skills/action/Empty`            | **Moves the robot**: sends it to sleep                                      |
| `/skill/look_at`                       | Action `interaction_skills/action/LookAt`   | **Moves the robot**: looks at a point                                       |
| `/reachy_mini_driver/target_head_pose` | `geometry_msgs/msg/PoseStamped`             | **Moves the robot**: pose of the head                                       |
| `/reachy_mini_driver/target_antennas`  | `reachy_mini_msgs/msg/AntennasTarget`       | **Moves the robot**: angles of the antennas                                 |
| `/reachy_mini_driver/target_body_yaw`  | `std_msgs/msg/Float64`                      | **Moves the robot**: angle of the body                                      |

The driver comes from the package repository of the SocialMinds Lab, a community project that Pollen Robotics does not maintain.

> [!WARNING]
> On a real Reachy Mini, this driver turns the motors on and moves the robot as soon as it starts, so never start it on one without a person beside it.
> Neither launch file of this platform can reach a real robot.

## 📋 Launch Files Reference

The [`openrosde_reachy_mini_launch`](../../ros2/reachy_mini_colcon_ws/src/openrosde_reachy_mini_launch/README.md) package lists the launch files of the platform.

## 🧪 FlexBE Behavior

The `openrosde_reachy_mini_flexbe_behaviors` package provides an example behavior that wakes the robot up, plays a recorded motion, and sends it back to sleep, with `ReachyMiniSkillState` of `openrosde_reachy_mini_flexbe_states`.

```shell
ros2 launch openrosde_launch flexbe_webui_default.launch.xml
```

Start the bringup, then load the `Reachy Mini Example Behavior` behavior in the WebUI and start it.
Set its parameter `motion` to another name that `/skill/list_motions` gives to play another motion.

## 🧪 Continuous Integration

- `ci/check-in-container.bash` runs `ci/check-simulated-robot.bash` in a container with no network, which starts the robot in MuJoCo without a window, then on simulated motors.
- `ci/check-simulated-robot.py` checks the topics, the skills, the targets, an unknown motion, a cancel, and the example behavior in each.
- The CI of the core also builds the workspace, checks the robot model through `rosbridge`, and loads every launch entry point of the panes with `ros2 launch --show-args`.
