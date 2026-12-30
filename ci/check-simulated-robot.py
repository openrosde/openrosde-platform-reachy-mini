#!/usr/bin/env python3
"""Check the driver of the Reachy Mini and the example behavior in simulation, as part of the CI of OpenRoSDE.

'ci/check-simulated-robot.bash' starts a simulated robot and the driver, in a container without network, then runs this client, which checks:
- that the driver brings the nine joints, the pose of the head, the robot model, and the transforms, and that the robot rests until a skill moves it,
- that the robot wakes up, and that its body and its antennas follow the topics of their targets,
- that the robot plays a recorded motion, refuses an unknown one, and stops one at once on a cancel,
- that the robot goes back to sleep,
- and that the example behavior of FlexBE goes through its three states, and fails on an unknown motion.

Usage: check-simulated-robot.py [--behavior-log <file>]
"""
import argparse
import contextlib
import math
import sys
import threading
import time

import rclpy
from action_msgs.msg import GoalStatus
from flexbe_core.proxy import shutdown_proxies
from geometry_msgs.msg import PoseStamped
from motions_skills.action import ReplayMotion
from motions_skills.srv import ListMotions
from openrosde_reachy_mini_flexbe_behaviors.reachy_mini_example_behavior_sm import ReachyMiniExampleBehaviorSM
from rclpy.action import ActionClient
from rclpy.executors import ExternalShutdownException
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from reachy_mini_msgs.msg import AntennasTarget
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64, String
from std_skills.action import Empty
from tf2_msgs.msg import TFMessage

DRIVER = "/reachy_mini_driver/"
TOPICS = {
    "/joint_states": (JointState, qos_profile_sensor_data),
    "/tf": (TFMessage, QoSProfile(depth=100)),
    "/robot_description": (String, QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)),
    DRIVER + "head_pose": (PoseStamped, qos_profile_sensor_data),
}
JOINTS = {"body_yaw", "right_antenna", "left_antenna"} | {f"stewart_{number}" for number in range(1, 7)}
MOTION = "cheerful1"

# Angle under which a joint counts as still, or as on its target, in radians.
STILL = 0.03
ON_TARGET = 0.1


class Checker:
    """A client of the driver that records the topics and prints the result of each check."""

    def __init__(self):
        self.node = rclpy.create_node("check_simulated_robot")
        self.messages = {}
        self.frames = set()
        self.failures = 0
        for topic, (message_type, qos) in TOPICS.items():
            self.node.create_subscription(message_type, topic, lambda message, topic=topic: self.record(topic, message), qos)
        self.body_yaw = self.node.create_publisher(Float64, DRIVER + "target_body_yaw", 10)
        self.antennas = self.node.create_publisher(AntennasTarget, DRIVER + "target_antennas", 10)
        self.motions = self.node.create_client(ListMotions, "/skill/list_motions")
        self.skills = {name: ActionClient(self.node, action_type, f"/skill/{name}") for name, action_type in (("wake_up", ReplayMotion), ("replay_motion", ReplayMotion), ("go_to_sleep", Empty))}

    def record(self, topic, message):
        self.messages[topic] = message
        if topic == "/tf":
            self.frames.update(transform.child_frame_id for transform in message.transforms)

    def check(self, name, passed, detail=""):
        print(f"  {'ok  ' if passed else 'FAIL'}  {name}{f' ({detail})' if detail else ''}", flush=True)
        self.failures += not passed

    def joints(self):
        state = self.messages["/joint_states"]
        return dict(zip(state.name, state.position))

    def moved_since(self, start):
        """Return how far the joint that moved the most is from where it was, in radians."""
        return max(abs(position - start[name]) for name, position in self.joints().items())

    def is_still(self):
        start = self.joints()
        time.sleep(1)
        return self.moved_since(start) < STILL

    @staticmethod
    def wait_until(condition, timeout):
        deadline = time.monotonic() + timeout
        while not condition() and time.monotonic() < deadline:
            time.sleep(0.02)
        return condition()

    def wait_for(self, future, timeout):
        return future.result() if self.wait_until(future.done, timeout) else None

    def send(self, skill, **fields):
        return self.wait_for(self.skills[skill].send_goal_async((Empty if skill == "go_to_sleep" else ReplayMotion).Goal(**fields)), 5)

    def ends_well(self, handle, timeout):
        """Tell whether the driver took the skill and did it."""
        result = self.wait_for(handle.get_result_async(), timeout) if handle and handle.accepted else None
        return bool(result) and result.status == GoalStatus.STATUS_SUCCEEDED and result.result.result.error_code == 0

    ################################################################################

    def check_topics(self):
        self.wait_until(lambda: len(self.messages) == len(TOPICS) and "head" in self.frames, 60)
        missing = [topic for topic in TOPICS if topic not in self.messages]
        self.check(f"brings data on all {len(TOPICS)} topics", not missing, f"missing: {', '.join(missing)}" if missing else "")
        if missing:
            return False
        self.check("names the nine joints", set(self.joints()) == JOINTS)
        self.check("publishes the transforms of the head and of its rods", {"head"} | {f"rod_{number}" for number in range(1, 7)} <= self.frames)

        # Let the driver bring the motors to their pose of sleep, as it does when it starts, then check that nothing moves any more.
        self.wait_until(self.is_still, 15)
        start = self.joints()
        time.sleep(2)
        self.check("rests until a skill moves it", self.moved_since(start) < STILL, f"{self.moved_since(start):.3f} rad in 2 s")
        return True

    def check_targets(self):
        self.check("offers the skills", all(client.wait_for_server(timeout_sec=10) for client in self.skills.values()) and self.motions.wait_for_service(timeout_sec=10))
        asleep = self.messages[DRIVER + "head_pose"].pose.position.z
        awake = self.ends_well(self.send("wake_up"), 20)
        time.sleep(1)
        raised = self.messages[DRIVER + "head_pose"].pose.position.z - asleep
        self.check("wakes up and raises its head", awake and raised > 0.01, f"{1000 * raised:.0f} mm")
        for value in (0.5, 0.0):
            self.body_yaw.publish(Float64(data=value))
            self.antennas.publish(AntennasTarget(right=value, left=-value))
            self.wait_until(lambda: self.distance_to(value) < ON_TARGET, 5)
            time.sleep(1)
            self.check(f"turns its body and its antennas to {value} rad", self.distance_to(value) < ON_TARGET, f"{self.distance_to(value):.3f} rad away")

    def distance_to(self, value):
        joints = self.joints()
        return max(abs(joints["body_yaw"] - value), abs(joints["right_antenna"] - value), abs(joints["left_antenna"] + value))

    def check_motions(self):
        names = self.wait_for(self.motions.call_async(ListMotions.Request()), 10)
        self.check("lists its recorded motions", bool(names) and MOTION in names.motions, f"{len(names.motions) if names else 0} motions")
        start = self.joints()
        farthest = 0.0
        handle = self.send("replay_motion", name=MOTION)
        result = handle.get_result_async()
        deadline = time.monotonic() + 40
        while not result.done() and time.monotonic() < deadline:
            farthest = max(farthest, self.moved_since(start))
            time.sleep(0.02)
        self.check("plays a recorded motion", self.ends_well(handle, 1) and farthest > 0.2, f"{farthest:.2f} rad at most")
        start = self.joints()
        self.check("refuses an unknown motion", not self.ends_well(self.send("replay_motion", name="nowhere"), 10) and self.moved_since(start) < ON_TARGET)

    def check_cancel(self):
        handle = self.send("replay_motion", name=MOTION)
        time.sleep(1.5)
        asked_time = time.monotonic()
        self.wait_for(handle.cancel_goal_async(), 10)
        result = self.wait_for(handle.get_result_async(), 10)
        answer_seconds = time.monotonic() - asked_time
        time.sleep(1.5)
        start = self.joints()
        time.sleep(1)
        self.check("stops a motion on a cancel", bool(result) and result.status == GoalStatus.STATUS_CANCELED and answer_seconds < 1 and self.moved_since(start) < STILL, f"{answer_seconds:.1f} s")

    def check_sleep(self):
        height = self.messages[DRIVER + "head_pose"].pose.position.z
        slept = self.ends_well(self.send("go_to_sleep"), 20)
        time.sleep(1)
        lowered = height - self.messages[DRIVER + "head_pose"].pose.position.z
        self.check("goes back to sleep and lowers its head", slept and lowered > 0.01, f"{1000 * lowered:.0f} mm")

    def check_behavior(self, log_file):
        # Run the behavior in this process, as the engine of FlexBE does, without the engine, whose start the motion guard of the CI refuses.
        for motion, wanted in ((MOTION, "finished"), ("nowhere", "failed")):
            outcomes = []

            def run():
                with contextlib.redirect_stdout(log_file):
                    behavior = ReachyMiniExampleBehaviorSM(self.node)
                    behavior.set_parameter("motion", motion)
                    behavior.set_up(1, 255, False)
                    behavior.prepare_for_execution()
                    behavior.confirm()
                    outcomes.append(behavior.execute())

            start = self.joints()
            thread = threading.Thread(target=run, daemon=True)
            thread.start()
            farthest = 0.0
            deadline = time.monotonic() + 60
            while thread.is_alive() and time.monotonic() < deadline:
                farthest = max(farthest, self.moved_since(start))
                time.sleep(0.02)
            time.sleep(1)
            back = self.moved_since(start)
            self.check(f"ends the example behavior as '{wanted}' with the motion '{motion}'", outcomes == [wanted] and farthest > 0.2 and (wanted == "failed" or back < ON_TARGET), f"outcome {outcomes}, {farthest:.2f} rad at most, {back:.2f} rad at the end")


def spin(node):
    """Answer the callbacks of the node until ROS shuts down."""
    with contextlib.suppress(ExternalShutdownException):
        rclpy.spin(node)


def main():
    parser = argparse.ArgumentParser(description="Check the driver of the Reachy Mini and the example behavior in simulation.")
    parser.add_argument("--behavior-log", default="/dev/null", help="File that takes the output of the behavior.")
    arguments = parser.parse_args()

    rclpy.init()
    checker = Checker()
    spinner = threading.Thread(target=spin, args=(checker.node,), daemon=True)
    spinner.start()
    if checker.check_topics():
        checker.check_targets()
        checker.check_motions()
        checker.check_cancel()
        checker.check_sleep()
        with open(arguments.behavior_log, "a", encoding="utf-8") as log_file:
            checker.check_behavior(log_file)
    print(f"The check of the simulated Reachy Mini {'failed' if checker.failures else 'passed'}.", flush=True)
    # End the thread of the node before the proxies of FlexBE go, since the process crashes when one of them goes while the thread still waits on it.
    rclpy.try_shutdown()
    spinner.join(10)
    with contextlib.suppress(Exception):
        shutdown_proxies()
    return 1 if checker.failures else 0


if __name__ == "__main__":
    sys.exit(main())
