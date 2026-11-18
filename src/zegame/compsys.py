from dataclasses import dataclass
from random import random

import glm
import nova
import pygame
import tinyecs.compsys as cs

from aenum import extend_enum
from glm import vec2

import zegame.config as C


extend_enum(cs.Comp, 'DAMAGE')
extend_enum(cs.Comp, 'HEALTH')
extend_enum(cs.Comp, 'IS_MOB')
extend_enum(cs.Comp, 'IS_SQUADRON')
extend_enum(cs.Comp, 'MARCH_COOLDOWN')
extend_enum(cs.Comp, 'SHAKE')
extend_enum(cs.Comp, 'NOVA_BODY')


@dataclass
class Shake:
    anchor: vec2
    distance: float


def sys_bulk_draw_nova_entities(entities, *, renderer):
    bkp_draw_color = renderer.draw_color
    renderer.draw_color = 'yellow'
    r = pygame.Rect(0, 0, 16, 16)

    for eid, body in entities:
        pos = vec2(*body.position)
        renderer.draw_rect(r.move_to(center=pos))

    renderer.draw_color = bkp_draw_color


def sys_march(eid, prsa, body, march_cooldown):
    if march_cooldown.cold():
        march_cooldown.reset()
        prsa.pos += (0, C.MOB_MARCH_STEP)
        body.position = nova.Vector2(*prsa.pos)


def sys_nova_to_prsa(eid, prsa, body):
    prsa.pos = vec2(*body.position)


def sys_shake(eid, shake, prsa):
    angle = glm.two_pi() * random()
    offset = glm.rotate(vec2(shake.distance), angle)
    prsa.pos = vec2(shake.anchor) + offset
