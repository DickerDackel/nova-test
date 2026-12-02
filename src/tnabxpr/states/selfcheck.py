from random import choice, random

import pygame

import pygame._sdl2 as sdl2
import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from ddframework.gridlayout import GridLayout, debug_grid
from ddframework.cache import cache as CACHE
from pgcooldown import Cooldown, CronD, LerpThing

import tnabxpr.config as C
import tnabxpr.compsys as zcs

from tnabxpr.states.basestate import _BaseState

from tnabxpr.launchers import mk_text_blinker, mk_text_label, mk_base_sprite


def _get_random_sprite(sprite_list):
    sheet, name = choice(sprite_list)
    texture = CACHE['texture'][sheet]
    srcrect = CACHE['atlas'][sheet][name]
    return cs.TSprite(texture, srcrect, scale=6)


class SelfCheck(_BaseState):
    def __init__(self, app):
        super().__init__(app, press_enter=False)

    def reset(self, *args, **kwargs):
        super().reset()

        pos = self.grid(1, 2).center
        mk_text_blinker('SELFCHECK', pos, C.FONTS.huge, C.COLORS.default, self.app.renderer)

        sheet = 'tileset_legacy'
        self.sprites = [(sheet, sprite) for sprite in CACHE['atlas'][sheet]]

        prsa = cs.dynamics.PRSA(self.grid.canvas.center)
        sprite = _get_random_sprite(self.sprites)
        cd = Cooldown(0.1)

        eid = ecs.create_entity()
        ecs.add_component(eid, cs.Comp.PRSA, prsa)
        ecs.add_component(eid, cs.Comp.SPRITE, sprite)
        ecs.add_component(eid, 'cd_sprite', cd)


    def sys_update_sprite(self, eid, sprite, cd_sprite):
        if not cd_sprite.cold(): return

        cd_sprite.reset()
        ecs.update_component(eid, cs.Comp.SPRITE, _get_random_sprite(self.sprites))

    def update(self, dt):
        super().update(dt)

        ecs.run_system(self.sys_update_sprite, cs.Comp.SPRITE, 'cd_sprite')
