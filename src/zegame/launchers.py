from random import choice, random

import glm
import nova
import tinyecs as ecs
import tinyecs.compsys as cs

from aenum import extend_enum
from ddframework.cache import cache as CACHE
from ddframework.dynamicsprite import PRSA
from glm import vec2
from pgcooldown import Cooldown, LerpThing, LTRepeat
from rpeasings import easings

import zegame.config as C
import zegame.globals as G

from zegame.types import Entity, NovaCollisionGroup, SpriteLayer


def mk_ball(pos, eid=None) -> ecs.EntityID:
    prsa = PRSA(pos=vec2(pos))

    texture = CACHE['texture']['tileset_legacy']
    srcrect = CACHE['atlas']['tileset_legacy'][C.BALLS_1BIT[0]]
    sprite = cs.TSprite(texture, srcrect, layer=SpriteLayer.BULLETS, scale=0.5)

    if eid is None:
        eid = ecs.create_entity()
    else:
        ecs.create_entity(eid)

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


def mk_mob(sprite, prsa):
    prsa.alpha = 255
    eid = ecs.create_entity()
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)
    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.IS_SQUADRON, True)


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
        sprite = cs.TSprite(texture, srcrect, layer=SpriteLayer.FX_GROUND)

        space = G.space
        body = nova.RigidBody(type=nova.RigidBodyType.STATIC,
                              material=C.ZE_ELASTIC_MATERIAL,
                              position=nova.Vector2(prsa.pos))
        shape = nova.ShapeFactory.circle(8)
        body.add_shape(shape)
        body.collision_filter.group = NovaCollisionGroup.ENEMIES
        space.add_rigidbody(body)

        def followup(eid):
            body = ecs.comp_of_eid(eid, cs.Comp.NOVA_BODY)
            ecs.remove_component(eid, cs.Comp.NOVA_BODY)
            print(f'removing body {body} from mob {eid}')
            for b in G.space.iter_bodies():
                if b is body:
                    print('found!')
                    break
            else:
                print('not found!')
            G.space.remove_rigidbody(body)

        eid = ecs.create_entity()
        ecs.add_component(eid, cs.Comp.SPRITE, sprite)
        ecs.add_component(eid, cs.Comp.PRSA, prsa)
        ecs.add_component(eid, cs.Comp.LERP_ALPHA, lerp_alpha)
        ecs.add_component(eid, cs.Comp.LERP_SCALE, lerp_scale)
        ecs.add_component(eid, cs.Comp.LERP_POSITION, lerp_pos)
        ecs.add_component(eid, cs.Comp.NOVA_BODY, body)
        ecs.add_component(eid, cs.Comp.FOLLOWUP, followup)


def mk_mob_drop(pos, mob_id=None):
    drop_duration = 0.5

    lerp_scale = LerpThing(2, 1, drop_duration, repeat=LTRepeat.OFF)
    lifetime = Cooldown(drop_duration)

    if mob_id is None:
        mob_id = choice(C.MOBS_1BIT)

    texture = CACHE['texture']['tileset_legacy']
    srcrect = CACHE['atlas']['tileset_legacy'][mob_id]

    sprite = cs.TSprite(texture, srcrect, layer=SpriteLayer.ENEMIES)
    prsa = cs.PRSA(pos=pos)

    def followup(eid):
        sprite, prsa = ecs.comps_of_eid(eid, cs.Comp.SPRITE, cs.Comp.PRSA)
        mk_mob_impact(prsa.pos)
        mk_mob(sprite, prsa)

    eid = ecs.create_entity()
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)
    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.LERP_SCALE, lerp_scale)
    ecs.add_component(eid, cs.Comp.LIFETIME, lifetime)
    ecs.add_component(eid, cs.Comp.FOLLOWUP, followup)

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
