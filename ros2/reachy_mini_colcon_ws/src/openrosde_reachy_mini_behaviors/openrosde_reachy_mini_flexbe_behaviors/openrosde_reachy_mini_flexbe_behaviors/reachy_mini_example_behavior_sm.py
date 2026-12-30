#!/usr/bin/env python3
# -*- coding: utf-8 -*-

###########################################################
#               WARNING: Generated code!                  #
#              **************************                 #
# Manual changes may get lost if file is generated again. #
# Only code inside the [MANUAL] tags will be kept.        #
###########################################################

"""
Define Reachy Mini Example Behavior.

Example of a FlexBE behavior for a Reachy Mini robot.
The robot wakes up, plays a recorded motion, and goes back to sleep.

Created on Wed Dec 30 2026
@author: Lotfi El Hafi
"""


from flexbe_core import Autonomy
from flexbe_core import Behavior
from flexbe_core import ConcurrencyContainer
from flexbe_core import Logger
from flexbe_core import OperatableStateMachine
from flexbe_core import PriorityContainer
from flexbe_core import initialize_flexbe_core
from openrosde_reachy_mini_flexbe_states.reachy_mini_skill_state import ReachyMiniSkillState

# Additional imports can be added inside the following tags
# [MANUAL_IMPORT]

# [/MANUAL_IMPORT]


class ReachyMiniExampleBehaviorSM(Behavior):
    """
    Define Reachy Mini Example Behavior.

    Example of a FlexBE behavior for a Reachy Mini robot.
    The robot wakes up, plays a recorded motion, and goes back to sleep.
    """

    def __init__(self, node):
        super().__init__()
        self.name = 'Reachy Mini Example Behavior'

        # parameters of this behavior
        self.add_parameter('motion', 'cheerful1')

        # references to used behaviors
        initialize_flexbe_core(node)

        # Additional initialization code can be added inside the following tags
        # [MANUAL_INIT]

        # [/MANUAL_INIT]

        # Behavior comments:

    def create(self):
        # x:833 y:90, x:433 y:290
        _state_machine = OperatableStateMachine(outcomes=['finished', 'failed'])

        # Additional creation code can be added inside the following tags
        # [MANUAL_CREATE]

        # [/MANUAL_CREATE]
        with _state_machine:
            # x:125 y:74
            OperatableStateMachine.add('WakeUp',
                                       ReachyMiniSkillState(skill='wake_up'),
                                       transitions={'done': 'ReplayMotion', 'failed': 'failed'},
                                       autonomy={'done': Autonomy.Off, 'failed': Autonomy.Off})

            # x:350 y:74
            OperatableStateMachine.add('ReplayMotion',
                                       ReachyMiniSkillState(skill='replay_motion', motion=self.motion),
                                       transitions={'done': 'GoToSleep', 'failed': 'failed'},
                                       autonomy={'done': Autonomy.Off, 'failed': Autonomy.Off})

            # x:575 y:74
            OperatableStateMachine.add('GoToSleep',
                                       ReachyMiniSkillState(skill='go_to_sleep'),
                                       transitions={'done': 'finished', 'failed': 'failed'},
                                       autonomy={'done': Autonomy.Off, 'failed': Autonomy.Off})

        return _state_machine

    # Private functions can be added inside the following tags
    # [MANUAL_FUNC]

    # [/MANUAL_FUNC]
