"""State that has a Reachy Mini do one of its skills and waits until the robot has done it."""

import time

from action_msgs.msg import GoalStatus
from flexbe_core import EventState, Logger
from flexbe_core.proxy import ProxyActionClient
from motions_skills.action import ReplayMotion
from std_skills.action import Empty

# Type of the action of each skill, which the driver offers in the namespace '/skill'.
SKILLS = {'wake_up': ReplayMotion, 'replay_motion': ReplayMotion, 'go_to_sleep': Empty}


class ReachyMiniSkillState(EventState):
    """
    Have a Reachy Mini do one of its skills and wait until the robot has done it.

    The state stops the skill when it ends before the robot does, such as when an operator stops the behavior.

    -- skill             string  Skill of the driver: 'wake_up', 'replay_motion', or 'go_to_sleep'.
    -- motion            string  Name of the recorded motion, such as 'cheerful1', for 'replay_motion' alone.
    -- skills_namespace  string  Namespace of the actions of the driver.

    <= done                      The robot has done the skill.
    <= failed                    The driver is not available, or it refused the skill or could not finish it.
    """

    # Seconds to wait for the end of the skill before this one, which takes a moment to cancel.
    PREVIOUS_SKILL_TIMEOUT = 5.0

    def __init__(self, skill, motion='', skills_namespace='/skill'):
        super().__init__(outcomes=['done', 'failed'])
        if skill not in SKILLS:
            raise ValueError("The Reachy Mini has no skill '%s', but it has %s." % (skill, ', '.join("'%s'" % name for name in SKILLS)))
        if (skill == 'replay_motion') != (motion != ''):
            raise ValueError("The skill '%s' %s." % (skill, 'needs a motion' if skill == 'replay_motion' else 'takes no motion'))
        self._goal = SKILLS[skill].Goal()
        if motion:
            self._goal.name = motion
        self._skill = skill
        self._action_topic = '%s/%s' % (skills_namespace, skill)
        self._enter_time = 0.0
        self._is_sent = False
        self._client = ProxyActionClient({self._action_topic: SKILLS[skill]})

    def on_enter(self, userdata):
        self._enter_time = time.monotonic()
        self._is_sent = False

    def execute(self, userdata):
        if not self._is_sent:
            return self._send_goal()
        if self._client.is_active(self._action_topic):
            return None
        result = self._client.get_result(self._action_topic)
        if self._client.get_status(self._action_topic) == GoalStatus.STATUS_SUCCEEDED and result.result.error_code == 0:
            return 'done'
        reason = "%s (error %d)" % (result.result.error_msg, result.result.error_code) if result else self._client.get_status_string(self._action_topic)
        Logger.logwarn("The Reachy Mini did not do the skill '%s': %s" % (self._skill, reason))
        return 'failed'

    def _send_goal(self):
        """Send the skill to the driver, and return the outcome of the state when that fails."""
        if self._client.is_active(self._action_topic) and time.monotonic() - self._enter_time < self.PREVIOUS_SKILL_TIMEOUT:
            return None
        try:
            self._client.send_goal(self._action_topic, self._goal)
        except Exception as error:  # pylint: disable=broad-except
            Logger.logwarn("Could not send the skill '%s' to '%s': %s" % (self._skill, self._action_topic, error))
            return 'failed'
        self._is_sent = True
        return None

    def on_exit(self, userdata):
        self._cancel_goal()

    def on_pause(self):
        self._cancel_goal()

    def on_resume(self, userdata):
        self.on_enter(userdata)

    def on_stop(self):
        self._cancel_goal()

    def _cancel_goal(self):
        """Stop the robot when the state ends before the skill does."""
        if self._is_sent and self._client.is_active(self._action_topic):
            self._client.cancel(self._action_topic)
        self._is_sent = False
