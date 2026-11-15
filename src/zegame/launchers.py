from rando import choice

import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.cache import cache as CACHE
from ddframework.dynamicsprite import PRSA
from glm import vec2
from pgcooldown import LerpThing, LTRepeat

import zegame.config as C

from zegame.types import Entity, SpriteLayer


def mk_mob_impact(mob_id=None):
    for i in range(3):
        lerp_alpha = lerp_pos = LerpThing(0, 16, 0.25, ease=easings['out_quint'], repeat=LTRepeat.OFF)
        lerp_scale = LerpThing(3, 1, 0.5, ease=easings['out_quint'], repeat=LTRepeat.OFF)

        dust = choice(('19-23', '20-23'))
        texture = CACHE['texture']['tileset_legacy']
        srcrect = CACHE['atlas']['tileset_legacy'][dust]

        if mob_id is None:
            mob_id = choice(C.MOBS_1BIT)


def mk_mob(eid):
    ...


def mk_mob_drop(pos, mob_id=None):
    lerp_scale = LerpThing(3, 1, 0.5, ease=easings['out_quint'], repeat=LTRepeat.OFF)
    lifetime = Cooldown(0.5)

    if mob_id is None:
        mob_id = choice(C.MOBS_1BIT)

    texture = CACHE['texture']['tileset_legacy']
    srcrect = CACHE['atlas']['tileset_legacy'][mob_id]

    sprite = cs.TSprite(texture, srcrect)
    prsa = cs.PRSA(pos=pos)

    eid = ecs.create_entity()
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)
    ecs.add_component(eid, cs.PRSA, prsa)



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
