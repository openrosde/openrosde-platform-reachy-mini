"""State that has a Reachy Mini do one of its skills and waits until the robot has done it."""

from flexbe_core import EventState, Logger
from motions_skills.action import ReplayMotion
from openrosde_flexbe_states.action_goal import ActionGoal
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
        self._outcome = None
        self._action_goal = ActionGoal(self._action_topic, SKILLS[skill])

    def on_enter(self, userdata):
        self._outcome = None
        self._action_goal.start()

    def execute(self, userdata):
        """Return the outcome of the state, which stays the same until the state starts again, so that nothing moves the robot while an operator decides about it."""
        if self._outcome is None:
            self._outcome = self._follow_goal()
        return self._outcome

    def _follow_goal(self):
        """Send the skill, wait until the robot is done with it, and return the outcome then."""
        if not self._action_goal.is_sent:
            return self._send_goal()
        if self._action_goal.is_running():
            return None
        result = self._action_goal.get_result()
        if self._action_goal.has_succeeded() and result.result.error_code == 0:
            return 'done'
        reason = "%s (error %d)" % (result.result.error_msg, result.result.error_code) if result else self._action_goal.get_status_string()
        Logger.logwarn("The Reachy Mini did not do the skill '%s': %s", self._skill, reason)
        return 'failed'

    def _send_goal(self):
        """Send the skill to the driver, and return the outcome of the state when that fails."""
        if not self._action_goal.is_ready():
            return None
        try:
            self._action_goal.send(self._goal)
        except Exception as error:  # pylint: disable=broad-except
            Logger.logwarn("Could not send the skill '%s' to '%s': %s", self._skill, self._action_topic, error)
            return 'failed'
        return None

    def on_exit(self, userdata):
        self._action_goal.cancel()

    def on_pause(self):
        self._action_goal.cancel()

    def on_resume(self, userdata):
        if self._outcome is None:
            self.on_enter(userdata)

    def on_stop(self):
        self._action_goal.cancel()
