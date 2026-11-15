from random import choice, random

import glm
import tinyecs as ecs
import tinyecs.compsys as cs

from aenum import extend_enum
from ddframework.cache import cache as CACHE
from ddframework.dynamicsprite import PRSA
from glm import vec2
from pgcooldown import Cooldown, LerpThing, LTRepeat
from rpeasings import easings

import zegame.config as C

from zegame.types import Entity, SpriteLayer


def mk_mob_impact(pos):
    FADE_DURATION = 2

    for i in range(5):
        lerp_alpha = LerpThing(255, 0, FADE_DURATION, ease=easings['out_quint'], repeat=LTRepeat.OFF)
        lerp_scale = LerpThing(0.25, 2, FADE_DURATION, ease=easings['out_quint'], repeat=LTRepeat.OFF)
        prsa = PRSA(pos=vec2(pos))

        direction = glm.rotate(vec2(1, 0), glm.two_pi() * random())
        distance = 16 + 16 * random()
        ltpos = LerpThing(0, distance, FADE_DURATION, ease=easings['out_quint'], repeat=LTRepeat.OFF)
        lerp_pos = cs.LerpPosition(vec2(pos), direction, ltpos)

        dust = choice(('19-23', '20-23'))
        texture = CACHE['texture']['tileset_legacy']
        srcrect = CACHE['atlas']['tileset_legacy'][dust]
        sprite = cs.TSprite(texture, srcrect)

        eid = ecs.create_entity()
        ecs.add_component(eid, cs.Comp.SPRITE, sprite)
        ecs.add_component(eid, cs.Comp.PRSA, prsa)
        ecs.add_component(eid, cs.Comp.LERP_ALPHA, lerp_alpha)
        ecs.add_component(eid, cs.Comp.LERP_SCALE, lerp_scale)
        ecs.add_component(eid, cs.Comp.LERP_POSITION, lerp_pos)


def mk_mob(sprite, prsa, march_cooldown):
    eid = ecs.create_entity()
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)
    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.MARCH_COOLDOWN, march_cooldown)


def mk_mob_drop(pos, march_cooldown, mob_id=None):
    # lerp_scale = LerpThing(5, 1, 2, ease=easings['out_quint'], repeat=LTRepeat.OFF)
    lerp_scale = LerpThing(5, 1, 0.5, repeat=LTRepeat.OFF)
    lifetime = Cooldown(0.5)

    if mob_id is None:
        mob_id = choice(C.MOBS_1BIT)

    texture = CACHE['texture']['tileset_legacy']
    srcrect = CACHE['atlas']['tileset_legacy'][mob_id]

    sprite = cs.TSprite(texture, srcrect)
    prsa = cs.PRSA(pos=pos, alpha=128)

    def followup(eid):
        sprite, prsa = ecs.comps_of_eid(eid, cs.Comp.SPRITE, cs.Comp.PRSA)
        mk_mob_impact(prsa.pos)
        mk_mob(sprite, prsa, Cooldown(march_cooldown))

    eid = ecs.create_entity()
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)
    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    # ecs.add_component(eid, cs.Comp.LERP_SCALE, lerp_scale)
    ecs.add_component(eid, cs.Comp.LIFETIME, lifetime)
    ecs.add_component(eid, cs.Comp.FOLLOWUP, followup)

    return eid


def mk_ball(pos) -> ecs.EntityID:
    prsa = PRSA(pos=vec2(pos))

    texture = CACHE['texture']['tileset_legacy']
    srcrect = CACHE['atlas']['tileset_legacy'][C.BALLS_1BIT[0]]
    sprite = cs.TSprite(texture, srcrect, layer=SpriteLayer.BULLETS, scale=0.5)

    eid = ecs.create_entity()

    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)

    return eid


def mk_crosshair(pos) -> ecs.EntityID:
    prsa = PRSA(pos=vec2(pos))

    texture = CACHE['texture']['tileset_legacy']
    srcrect = CACHE['atlas']['tileset_legacy'][C.CURSORS_1BIT[1]]
    sprite = cs.TSprite(texture, srcrect, layer=SpriteLayer.HUD)

    eid = ecs.create_entity(Entity.CROSSHAIR)

    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)
    ecs.add_component(eid, cs.Comp.WANTS_MOUSE, True)

    return eid


def mk_player(pos) -> ecs.EntityID:
    prsa = PRSA(pos=(C.SCREEN.centerx, 3 * (C.SCREEN.height / 4)))

    texture = CACHE['texture']['tileset_legacy']
    srcrect = CACHE['atlas']['tileset_legacy'][C.MOBS_1BIT[1]]
    sprite = cs.TSprite(texture, srcrect, layer=SpriteLayer.PLAYER)

    eid = ecs.create_entity(Entity.PLAYER)

    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)

    return eid
