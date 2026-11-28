import pygame

import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from pgcooldown import Cooldown

import zegame.config as C
import zegame.compsys as zcs

from zegame.launchers import mk_text_blinker, mk_text_label


class Title(GameState):
    def __init__(self, app):
        self.app = app
        self.cooldown = Cooldown(5)

    def reset(self, *args, **kwargs):
        ecs.reset()
        self.cooldown.reset()

        r = self.app.logical_rect

        pos = (r.centerx, r.height // 3)
        mk_text_label('TNABXPR', pos, C.FONTS.huge, C.COLORS.default,
                      self.app.renderer)

        pos = (r.centerx, r.centery)
        mk_text_label('Totally Not a Ball X Pit Ripoff', pos, C.FONTS.small,
                      C.COLORS.default, self.app.renderer)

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
            elif e.key == pygame.K_RETURN:
                raise StateExit(1)

    def update(self, dt):
        if self.cooldown.cold():
            raise StateExit(0)

    def draw(self):
        ecs.run_system(cs.sys_draw_sprite, cs.Comp.SPRITE, cs.Comp.PRSA)
        ecs.run_system(zcs.sys_draw_blinktext, cs.Comp.PRSA, cs.Comp.BLINK_TEXT)
