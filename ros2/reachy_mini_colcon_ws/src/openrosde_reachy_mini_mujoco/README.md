# openrosde_reachy_mini_mujoco

The `openrosde_reachy_mini_mujoco` package simulates the Pollen Robotics Reachy Mini in MuJoCo for the platform `reachy-mini-ros2`, with the model of its maker, in place of the motors of the robot.

- Maintainer: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).
- Author: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).

## Usage

`reachy_mini_bringup_default_mujoco.launch.xml` of `openrosde_reachy_mini_launch` starts it with the driver:

```shell
ros2 launch openrosde_reachy_mini_launch reachy_mini_bringup_default_mujoco.launch.xml
```

| Parameter | Description                                                                                   |
| --------- | --------------------------------------------------------------------------------------------- |
| `gui`     | Opens the viewer of MuJoCo, `false` by default                                                |
| `model`   | MuJoCo model to load, `/opt/mujoco/reachy_mini/mjcf/scenes/empty.xml` of the image by default |

## Simulated Motors

- The node reads the goals of the nine motors from `sim/joint_command`, and publishes their positions on `sim/joint_states`, 50 times per second.
- `reachy_mini_driver_cpp` takes these topics in place of the serial port when its parameter `serial_port` is `sim`.
- The antennas turn the other way in the model of MuJoCo, so the node changes the sign of their angles.
- The robot starts asleep.
