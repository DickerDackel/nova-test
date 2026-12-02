from random import random
import pygame

import nova
import patternengine as pe
import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from ddframework.cache import cache as CACHE
from ddframework.gridlayout import GridLayout, debug_grid
from ddframework.soundpool import play_sound
from glm import vec2
from pgcooldown import Cooldown, LerpThing

import tnabxpr.config as C
import tnabxpr.compsys as zcs
import tnabxpr.globals as G

from tnabxpr.launchers import mk_ball, mk_blast, mk_explosion, mk_text_blinker, mk_text_label
from tnabxpr.states.basestate import _BaseState
from tnabxpr.types import Entity, NovaCollisionGroup, SpriteLayer
from tnabxpr.utils import add_followup, nova_update_collision_filter


def setup_nova(space, grid):
    space.clear()
    space.gravity = nova.Vector2(0, 0)

    def nova_object_from_rect(space, r):
        body = nova.RigidBody(type=nova.RigidBodyType.STATIC,
                              material=C.ZE_ELASTIC_MATERIAL,
                              position=nova.Vector2(*r.center))
        shape = nova.ShapeFactory.box(*r.size)

        body.add_shape(shape)

        nova_update_collision_filter(body, group=NovaCollisionGroup.OBSTACLES)
        nova_update_collision_filter(body, category=NovaCollisionGroup.OBSTACLES,
                                     mask=(NovaCollisionGroup.BALLS
                                           | NovaCollisionGroup.PLAYER))

        space.add_rigidbody(body)

    inner = grid.canvas.scale_by(0.9)

    # ground
    rect = pygame.Rect(inner.left, inner.bottom, inner.width, 10)
    nova_object_from_rect(space, rect)

    # ceiling
    rect = pygame.Rect(inner.left, inner.top - 10, inner.width, 10)
    nova_object_from_rect(space, rect)

    # left side
    rect = pygame.Rect(inner.left - 10, inner.top, 10, inner.height)
    nova_object_from_rect(space, rect)

    # right side
    rect = pygame.Rect(inner.right, inner.top - 10, 10, inner.height)
    nova_object_from_rect(space, rect)

    return space


class Title(_BaseState):
    def __init__(self, app):
        super().__init__(app, press_enter=True)
        self.cd_state.reset(15)

    def reset(self, *args, **kwargs):
        super().reset()
        setup_nova(G.space, self.grid)

        pos = self.grid(1, 2).center
        mk_text_label('TNABXPR', pos, C.FONTS.huge, C.COLORS.default, self.app.renderer)

        pos = self.grid(1, 4).center
        mk_text_label('(Totally Not a Ball X Pit Ripoff)', pos, C.FONTS.large,
                      C.COLORS.default, self.app.renderer)

        def explode(eid):
            prsa = ecs.comp_of_eid(eid, cs.Comp.PRSA)
            if random() < 0.1:
                play_sound(CACHE['audio']['explosion'])
            mk_blast(prsa.pos,
                     duration=0.75,
                     r_min=8, r_max=16,
                     scale_t0=0.125, scale_t1=1,
                     alpha_t0=255, alpha_t1=0,
                     shapes=C.BLAST_SPRITES,
                     layer=SpriteLayer.FX_GROUND)

        def factory(pos, momentum):
            momentum *= 150
            eid = mk_ball(pos, momentum)
            followup = ecs.comp_of_eid(eid, cs.Comp.FOLLOWUP)
            ecs.update_component(eid, cs.Comp.FOLLOWUP, [followup, explode])

        pos = self.grid.canvas.center
        prsa = cs.PRSA(pos=pos)

        ring = pe.Ring(32, 64)
        heartbeat = pe.Heartbeat(0.01)
        bullet_source = pe.BulletSource(1, ring, heartbeat, max_emits=360)
        emitter = cs.patternengine.Emitter(bullet_source, factory)

        eid = ecs.create_entity()
        ecs.add_component(eid, cs.Comp.PRSA, prsa)
        ecs.add_component(eid, cs.Comp.EMITTER, emitter)

    def update(self, dt):
        super().update(dt)

        G.space.step(dt)

        ecs.run_system(cs.sys_lerp_alpha, cs.Comp.LERP_ALPHA, cs.Comp.PRSA)
        ecs.run_system(cs.sys_lerp_angle, cs.Comp.LERP_ANGLE, cs.Comp.PRSA)
        ecs.run_system(cs.sys_lerp_momentum, cs.Comp.LERP_MOMENTUM, cs.Comp.PRSA)
        ecs.run_system(cs.sys_lerp_position, cs.Comp.LERP_POSITION, cs.Comp.PRSA)
        ecs.run_system(cs.sys_lerp_scale, cs.Comp.LERP_SCALE, cs.Comp.PRSA)
        ecs.run_system(cs.sys_emitter, cs.Comp.EMITTER, cs.Comp.PRSA)
        ecs.run_system(zcs.sys_prsa_from_nova, cs.Comp.PRSA, cs.Comp.NOVA_BODY, cs.Comp.PRSA_FROM_NOVA)
        ecs.run_system(cs.sys_lifetime, cs.Comp.LIFETIME)
        ecs.run_system(cs.sys_followup, cs.Comp.IS_KILLED, cs.Comp.FOLLOWUP)
        ecs.run_system(cs.sys_reap, cs.Comp.IS_KILLED)

    def draw(self):
        super().draw()

        # debug_grid(self.app.renderer, self.grid)
