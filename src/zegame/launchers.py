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


def _mk_base_sprite(spritesheet, name, pos, *, eid=None, **kwargs):
    prsa = cs.PRSA(pos=vec2(pos))

    texture = CACHE['texture'][spritesheet]
    srcrect = CACHE['atlas'][spritesheet][name]

    sprite = cs.TSprite(texture, srcrect, **kwargs)

    eid = ecs.create_entity(eid) if eid is not None else ecs.create_entity()

    eid = ecs.create_entity(eid)
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)
    ecs.add_component(eid, cs.Comp.PRSA, prsa)

    return eid


def mk_explosion(pos):
    BLAST_DURATION = 0.25

    for i in range(5):
        lerp_alpha = LerpThing(255, 0, BLAST_DURATION, ease=easings['out_quint'], repeat=LTRepeat.OFF)
        lerp_scale = LerpThing(0.125, 0.5, BLAST_DURATION, ease=easings['out_quint'], repeat=LTRepeat.OFF)

        direction = glm.rotate(vec2(1, 0), glm.two_pi() * random())
        distance = 8 + 8 * random()
        ltpos = LerpThing(0, distance, BLAST_DURATION, ease=easings['out_quint'], repeat=LTRepeat.OFF)
        lerp_pos = cs.LerpPosition(vec2(pos), direction, ltpos)

        dust = choice(('19-23', '20-23', '21-23'))

        eid = _mk_base_sprite('tileset_legacy', dust, pos, layer=SpriteLayer.FX_GROUND)
        ecs.add_component(eid, cs.Comp.LERP_ALPHA, lerp_alpha)
        ecs.add_component(eid, cs.Comp.LERP_SCALE, lerp_scale)
        ecs.add_component(eid, cs.Comp.LERP_POSITION, lerp_pos)

    eid = ecs.create_entity()

def mk_ball(pos, eid=None) -> ecs.EntityID:
    eid = _mk_base_sprite('tileset_legacy', C.BALLS_1BIT[0], pos, eid=eid, layer=SpriteLayer.BULLETS, scale=0.5)
    return eid


def mk_crosshair(pos) -> ecs.EntityID:
    eid = _mk_base_sprite('tileset_legacy', C.CURSORS_1BIT[1], pos, layer=SpriteLayer.HUD)
    ecs.add_component(eid, cs.Comp.WANTS_MOUSE, True)

    return eid


# sprite is recycled from previous entity
def mk_mob(pos, sprite):
    prsa = PRSA(pos=vec2(pos))

    space = G.space
    body = nova.RigidBody(type=nova.RigidBodyType.STATIC,
                          material=C.ZE_ELASTIC_MATERIAL,
                          position=nova.Vector2(prsa.pos))
    shape = nova.ShapeFactory.circle(8)
    body.add_shape(shape)
    body.collision_filter.group = NovaCollisionGroup.ENEMIES
    space.add_rigidbody(body)

    def followup(eid):
        prsa, body = ecs.comps_of_eid(eid, cs.Comp.PRSA, cs.Comp.NOVA_BODY)

        print(f'removing body {body} from mob {eid}')
        G.space.remove_rigidbody(body)
        print('still alive')

        mk_explosion(pos)

    eid = ecs.create_entity()
    ecs.add_component(eid, cs.Comp.SPRITE, sprite)
    ecs.add_component(eid, cs.Comp.PRSA, prsa)
    ecs.add_component(eid, cs.Comp.IS_SQUADRON, True)
    ecs.add_component(eid, cs.Comp.NOVA_BODY, body)
    ecs.add_component(eid, cs.Comp.FOLLOWUP, followup)


def mk_mob_impact(pos):
    FADE_DURATION = 1

    for i in range(5):
        lerp_alpha = LerpThing(255, 0, FADE_DURATION, ease=easings['out_quint'], repeat=LTRepeat.OFF)
        lerp_scale = LerpThing(0.25, 2, FADE_DURATION, ease=easings['out_quint'], repeat=LTRepeat.OFF)
        prsa = PRSA(pos=vec2(pos))

        direction = glm.rotate(vec2(1, 0), glm.two_pi() * random())
        distance = 16 + 16 * random()
        ltpos = LerpThing(0, distance, FADE_DURATION, ease=easings['out_quint'], repeat=LTRepeat.OFF)
        lerp_pos = cs.LerpPosition(vec2(pos), direction, ltpos)

        dust = choice(('19-23', '20-23'))
        eid = _mk_base_sprite('tileset_legacy', dust, pos, layer=SpriteLayer.FX_GROUND)
        ecs.add_component(eid, cs.Comp.LERP_ALPHA, lerp_alpha)
        ecs.add_component(eid, cs.Comp.LERP_SCALE, lerp_scale)
        ecs.add_component(eid, cs.Comp.LERP_POSITION, lerp_pos)


def mk_mob_drop(pos, mob_id=None):
    DROP_DURATION = 0.5

    lerp_scale = LerpThing(5, 1, DROP_DURATION, repeat=LTRepeat.OFF)
    lifetime = Cooldown(DROP_DURATION)

    if mob_id is None:
        mob_id = choice(C.MOBS_1BIT)

    def followup(eid):
        print('2:', ecs.eidx[eid])
        prsa, sprite = ecs.comps_of_eid(eid, cs.Comp.PRSA, cs.Comp.SPRITE)
        mk_mob_impact(prsa.pos)
        mk_mob(prsa.pos, sprite)

    eid = _mk_base_sprite('tileset_legacy', mob_id, pos, layer=SpriteLayer.ENEMIES)
    ecs.add_component(eid, cs.Comp.LERP_SCALE, lerp_scale)
    ecs.add_component(eid, cs.Comp.LIFETIME, lifetime)
    ecs.add_component(eid, cs.Comp.FOLLOWUP, followup)

    return eid


def mk_player(pos) -> ecs.EntityID:
    pos = C.PLAYER_INITIAL_POS

    eid = _mk_base_sprite('tileset_legacy', C.MOBS_1BIT[1], pos,
                          eid=Entity.PLAYER, layer=SpriteLayer.PLAYER)

    return eid


def mk_playfield(grid):
    _mk_base_sprite('tileset_legacy', C.WALLS['nw'], grid(0, 0).center, layer=SpriteLayer.GROUND)
    _mk_base_sprite('tileset_legacy', C.WALLS['sw'], grid(0, C.ROWS - 1).center, layer=SpriteLayer.GROUND)
    _mk_base_sprite('tileset_legacy', C.WALLS['ne'], grid(C.COLUMNS - 1, 0).center, layer=SpriteLayer.GROUND)
    _mk_base_sprite('tileset_legacy', C.WALLS['se'], grid(C.COLUMNS - 1, C.ROWS - 1).center, layer=SpriteLayer.GROUND)

    for x in range(1, C.COLUMNS - 1):
        _mk_base_sprite('tileset_legacy', C.WALLS['n'], grid(x, 0).center, layer=SpriteLayer.GROUND)
        _mk_base_sprite('tileset_legacy', C.WALLS['s'], grid(x, C.ROWS - 1).center, layer=SpriteLayer.GROUND)

    for y in range(1, C.ROWS - 1):
        _mk_base_sprite('tileset_legacy', C.WALLS['w'], grid(0, y).center, layer=SpriteLayer.GROUND)
        _mk_base_sprite('tileset_legacy', C.WALLS['e'], grid(C.COLUMNS - 1, y).center, layer=SpriteLayer.GROUND)

    for y in range(1, C.ROWS - 1):
        for x in range(1, C.COLUMNS - 1):
            _mk_base_sprite('tileset_legacy', '16-0', grid(x, y).center, layer=SpriteLayer.GROUND)
