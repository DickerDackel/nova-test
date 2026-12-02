from functools import partial

import pygame

import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from ddframework.gridlayout import GridLayout, debug_grid
from glm import vec2
from pgcooldown import Cooldown, CronD, LerpThing
from rpeasings import easings

import tnabxpr.config as C
import tnabxpr.globals as G
import tnabxpr.compsys as zcs

from tnabxpr.launchers import mk_base_sprite, mk_text_blinker, mk_text_label
from tnabxpr.utils import sprite_from_text


class _BaseState(GameState):
    def __init__(self, app, press_enter=True):
        super().__init__(app)
        self.press_enter = press_enter
        self.crond = CronD()
        self.cd_state = Cooldown(C.STATE_SWITCH_COOLDOWN)
        self.grid = GridLayout(self.app.logical_rect, 3, 12)

    def reset(self, *args, **kwargs):
        ecs.reset()
        self.crond.heap.clear()
        self.cd_state.reset()

        if self.press_enter:
            pos = self.grid(1, 9).center
            mk_text_blinker('Press <ENTER> to start', pos, C.FONTS.large, C.COLORS.default, self.app.renderer)

    def dispatch_event(self, e):
        if e.type == pygame.QUIT:
            raise StateExit(-1)
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                raise StateExit(-1)
            elif e.key == pygame.K_SPACE:
                raise StateExit(0)
            elif e.key == pygame.K_RETURN and self.press_enter:
                raise StateExit(1)

    def update(self, dt):
        if self.cd_state.cold():
            raise StateExit(0)

        self.crond.update()

    def draw(self):
        ecs.run_system(cs.sys_draw_sprite, cs.Comp.SPRITE, cs.Comp.PRSA)
        ecs.run_system(zcs.sys_draw_blinktext, cs.Comp.PRSA, cs.Comp.BLINK_TEXT)
        # debug_grid(self.app.renderer, self.grid)
