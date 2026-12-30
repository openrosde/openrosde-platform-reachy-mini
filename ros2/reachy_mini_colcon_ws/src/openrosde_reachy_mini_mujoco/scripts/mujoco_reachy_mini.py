#!/usr/bin/env python3
"""Simulate the Reachy Mini in MuJoCo, with the model of its maker, in place of the motors.

The driver of the robot, 'reachy_mini_driver_cpp', runs unchanged with its parameter 'serial_port' set to 'sim': it sends the goals of the nine motors to 'sim/joint_command', and reads their positions from 'sim/joint_states'.
The simulation starts asleep, as the robot does, and opens the viewer of MuJoCo when 'gui' is true.
It never opens a serial port or a network connection, so it cannot reach a real robot.
"""

import mujoco
import mujoco.viewer
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from sensor_msgs.msg import JointState

# Rate of the driver, in hertz.
RATE = 50.0

# Name of each joint in the model, and the sign between the two, since the antennas turn the other way in the model of the maker.
MODEL_JOINTS = {"body_yaw": ("yaw_body", 1.0)}
MODEL_JOINTS.update({f"stewart_{number}": (f"stewart_{number}", 1.0) for number in range(1, 7)})
MODEL_JOINTS.update({"right_antenna": ("right_antenna", -1.0), "left_antenna": ("left_antenna", -1.0)})

# Positions of the motors while the robot sleeps, in radians, as the driver commands them.
SLEEP_POSITIONS = {"body_yaw": 0.0, "stewart_1": -0.170, "stewart_2": 0.836, "stewart_3": -0.123, "stewart_4": 0.088, "stewart_5": -0.812, "stewart_6": 0.178, "right_antenna": -3.041, "left_antenna": 3.041}
SETTLING_SECONDS = 3.0


class MujocoReachyMini(Node):
    """The nine motors of the robot, moved by the physics of MuJoCo in real time."""

    def __init__(self):
        super().__init__("mujoco_reachy_mini")
        self.model = mujoco.MjModel.from_xml_path(self.declare_parameter("model", "/opt/mujoco/reachy_mini/mjcf/scenes/empty.xml").value)
        self.data = mujoco.MjData(self.model)
        self.goals = dict(SLEEP_POSITIONS)
        self.steps_per_tick = round(1.0 / RATE / self.model.opt.timestep)

        # Let the head sink to its pose of sleep before anything reads the motors.
        self.apply_goals()
        mujoco.mj_step(self.model, self.data, round(SETTLING_SECONDS / self.model.opt.timestep))

        self.viewer = mujoco.viewer.launch_passive(self.model, self.data) if self.declare_parameter("gui", False).value else None
        qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.RELIABLE)
        self.states = self.create_publisher(JointState, "sim/joint_states", qos)
        self.create_subscription(JointState, "sim/joint_command", self.receive_command, qos)
        self.create_timer(1.0 / RATE, self.tick)
        self.get_logger().info(f"The Reachy Mini sleeps in MuJoCo {mujoco.__version__}.")

    def receive_command(self, command):
        for name, position in zip(command.name, command.position):
            if name in self.goals:
                self.goals[name] = position

    def apply_goals(self):
        for name, position in self.goals.items():
            model_name, sign = MODEL_JOINTS[name]
            self.data.actuator(model_name).ctrl[0] = sign * position

    def tick(self):
        self.apply_goals()
        mujoco.mj_step(self.model, self.data, self.steps_per_tick)
        state = JointState()
        state.header.stamp = self.get_clock().now().to_msg()
        for name, (model_name, sign) in MODEL_JOINTS.items():
            state.name.append(name)
            state.position.append(sign * float(self.data.joint(model_name).qpos[0]))
            state.velocity.append(sign * float(self.data.joint(model_name).qvel[0]))
        self.states.publish(state)
        if self.viewer:
            # Stop when a person closes the window, as a simulator does.
            if not self.viewer.is_running():
                raise SystemExit
            self.viewer.sync()


def main():
    rclpy.init()
    try:
        rclpy.spin(MujocoReachyMini())
    except (KeyboardInterrupt, ExternalShutdownException, SystemExit):
        pass
    rclpy.try_shutdown()


if __name__ == "__main__":
    main()
