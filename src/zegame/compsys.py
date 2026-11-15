from aenum import extend_enum

import tinyecs.compsys as cs

import zegame.config as C


extend_enum(cs.Comp, 'IS_MOB')
extend_enum(cs.Comp, 'MARCH_COOLDOWN')


def sys_march(eid, prsa, march_cooldown):
    print('march')
    if march_cooldown.cold():
        march_cooldown.reset()
        prsa.pos += (0, C.MOB_STEP_LENGTH)
