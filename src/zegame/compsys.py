from dataclasses import dataclass
from random import random

import glm
import nova
import pygame
import tinyecs as ecs
import tinyecs.compsys as cs

from aenum import extend_enum
from glm import vec2
from pgcooldown import Cooldown

import zegame.config as C


extend_enum(cs.Comp, 'CATCHABLE')
extend_enum(cs.Comp, 'DAMAGE')
extend_enum(cs.Comp, 'HEALTH')
extend_enum(cs.Comp, 'IS_BALL')
extend_enum(cs.Comp, 'IS_MOB')
extend_enum(cs.Comp, 'IS_SQUADRON')
extend_enum(cs.Comp, 'MARCH_COOLDOWN')
extend_enum(cs.Comp, 'NOVA_BODY')
extend_enum(cs.Comp, 'POINTS')
extend_enum(cs.Comp, 'SHAKE')


@dataclass
class Shake:
    anchor: vec2
    distance: float
    duration: Cooldown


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
    if shake.duration.cold():
        ecs.remove_component(eid, cs.Comp.SHAKE)

    angle = glm.two_pi() * random()
    offset = glm.rotate(vec2(shake.distance), angle)
    prsa.pos = vec2(shake.anchor) + offset


def sys_catch_ball(eid, prsa, body, is_ball, *, player):
    print('=' * 72)
    print('Catching...')
    if ecs.eid_has(eid, cs.Comp.TRACK_PROPNAV): return

    pprsa = ecs.comp_of_eid(player, cs.Comp.PRSA)
    delta = prsa.pos - pprsa.pos
    momentum = vec2(*body.linear_velocity)
    print(f'{delta=}  {momentum=}')

    if glm.dot(delta, momentum) > 0 and glm.length(delta) < C.PLAYER_CATCH_RADIUS:
        track = cs.TrackPropNav(player, allowed_angle=720, splash_radius=16)
        ecs.add_component(eid, cs.Comp.TRACK_PROPNAV, track)
