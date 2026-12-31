# openrosde_reachy_mini_launch

The `openrosde_reachy_mini_launch` package provides launch files for the Pollen Robotics Reachy Mini platform on ROS 2, `reachy-mini-ros2`.

- Maintainer: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).
- Author: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).

## Simulated Robot

Recommended startup order:

```shell
ros2 launch openrosde_reachy_mini_launch reachy_mini_bringup_default_mujoco.launch.xml
ros2 launch openrosde_reachy_mini_launch reachy_mini_rviz_default.launch.xml
```

To start the same stack in the `tmux` session of the platform:

```shell
bash ./RUN-TMUX-SESSION.bash "${USER}" default-mujoco
```

## Real Robot

> [!CAUTION]
> The driver on the robot turns the motors on and moves the robot as soon as it starts, so clear the space around the robot and stay beside it.

The driver of a Reachy Mini Wireless runs on the robot itself, where the bringup script of the platform starts it, so this package only shows the robot in RViz:

```shell
bash ./BRINGUP-ROS-ROBOT.bash <robot-hostname> #[docker-project]
ros2 launch openrosde_reachy_mini_launch reachy_mini_rviz_default.launch.xml
```

## Launch Files

| Launch File                                         | Description                                                         |
| --------------------------------------------------- | ------------------------------------------------------------------- |
| `reachy_mini_bringup_default_mujoco.launch.xml`     | Robot in MuJoCo and its driver, with `gui:=false` to open no window |
| `reachy_mini_bringup_default_simulation.launch.xml` | Driver on simulated motors, without physics                         |
| `reachy_mini_rviz_default.launch.xml`               | RViz visualization, whose tools move nothing                        |
