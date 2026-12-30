# openrosde_reachy_mini_behaviors

The `openrosde_reachy_mini_behaviors` directory contains the FlexBE packages for the Pollen Robotics Reachy Mini platform on ROS 2.

- Maintainer: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).
- Author: Lotfi El Hafi ([lotfi@coarobo.com](mailto:lotfi@coarobo.com)).

## Usage

Start the FlexBE behavior engine and WebUI:

```shell
ros2 launch openrosde_launch flexbe_webui_default.launch.xml
```

The behavior moves the robot through the driver, so start the bringup first.

## States

| State                  | Description                                                                                                                                                                |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ReachyMiniSkillState` | Has the robot do one skill, `wake_up`, `replay_motion`, or `go_to_sleep`, waits until it is done, and cancels it when the state ends before, such as on an operator's stop |

## Behaviors

| Behavior                       | Description                                                                          |
| ------------------------------ | ------------------------------------------------------------------------------------ |
| `Reachy Mini Example Behavior` | Example that wakes the robot up, plays a recorded motion, and sends it back to sleep |

## External Resources

- FlexBE Behavior Engine: [https://github.com/FlexBE/flexbe_behavior_engine](https://github.com/FlexBE/flexbe_behavior_engine)
- FlexBE WebUI: [https://github.com/FlexBE/flexbe_webui](https://github.com/FlexBE/flexbe_webui)
