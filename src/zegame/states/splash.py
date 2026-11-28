from functools import partial

import pygame

import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from glm import vec2
from pgcooldown import Cooldown, CronD, LerpThing
from rpeasings import easings

import zegame.config as C
import zegame.globals as G
import zegame.compsys as zcs

from zegame.launchers import mk_base_sprite, mk_text_blinker, mk_text_label
from zegame.utils import sprite_from_text


def mk_slider(spritesheet, name, p0, p1, duration, *args, **kwargs):
    p0, p1 = vec2(p0), vec2(p1)

    lt = LerpThing(0, 1, duration, ease=easings['out_quint'])
    delta = p1 - p0
    lerp_position = cs.LerpPosition(p0, delta, lt)

    eid = mk_base_sprite(spritesheet, name, p0, *args, **kwargs)
    ecs.add_component(eid, cs.Comp.LERP_POSITION, lerp_position)


class Splash(GameState):
    def __init__(self, app):
        self.app = app
        self.crond = CronD()
        self.cooldown = Cooldown(10)

    def reset(self, *args, **kwargs):
        ecs.reset()
        self.crond.heap.clear()
        self.cooldown.reset()

        r = self.app.logical_rect

        pos = (r.centerx, r.height // 3)
        mk_text_label('Dackelsoft', pos, C.FONTS.huge, C.COLORS.default,
                      self.app.renderer)

        job = partial(mk_slider,
                      'dickerdackel', 'image',
                      (r.left - 100, r.centery),
                      (r.width // 3, r.centery),
                      0.5)
        self.crond.add(Cooldown(0.5), job)

        job = partial(mk_slider,
                      'pygame-ce-logo', 'image',
                      (r.right + 100, r.centery),
                      (2 * r.width // 3, r.centery),
                      0.5, scale=0.5)
        self.crond.add(Cooldown(1.0), job)

        pos = (r.centerx, 2 * r.height // 3)
        mk_text_blinker('Press <RETURN> to start', pos, C.FONTS.large,
                        C.COLORS.default, self.app.renderer)

    def dispatch_event(self, e):
        if e.type == pygame.QUIT:
            raise StateExit(-1)
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                raise StateExit(-1)
            elif e.key == pygame.K_SPACE:
                raise StateExit(0)

    def update(self, dt):
        if self.cooldown.cold():
            raise StateExit(0)

        self.crond.update()

        ecs.run_system(cs.sys_lerp_position, cs.Comp.LERP_POSITION, cs.Comp.PRSA)

    def draw(self):
        ecs.run_system(cs.sys_draw_sprite, cs.Comp.SPRITE, cs.Comp.PRSA)
        ecs.run_system(zcs.sys_draw_blinktext, cs.Comp.PRSA, cs.Comp.BLINK_TEXT)
