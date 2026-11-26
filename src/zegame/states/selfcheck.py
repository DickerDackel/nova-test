from random import choice

import pygame

import pygame._sdl2 as sdl2

from ddframework.app import GameState, StateExit
from ddframework.cache import cache as CACHE
from pgcooldown import Cooldown

import zegame.config as C


class SelfCheck(GameState):
    def __init__(self, app):
        self.app = app

        label = C.FONTS.huge.render('SelfCheck', False, C.COLORS.default)
        self.texture = sdl2.Texture.from_surface(self.app.renderer, label)
        self.rect = label.get_rect(center=C.SCREEN.center)

    def reset(self, *args, **kwargs):
        self.cd_state = Cooldown(5)
        self.sprites = [(sheet, srcrect)
                        for sheet, sprites in CACHE['atlas'].items()
                        for srcrect in sprites.values()]
        self.cd_sprites = Cooldown(0.1)
        self.current_sprite = choice(self.sprites)

    def restart(self, from_state, result):
        ...

    def dispatch_event(self, e):
        if e.type == pygame.QUIT:
            raise StateExit(-1)
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                raise StateExit(-1)
            elif e.key == pygame.K_SPACE:
                raise StateExit(0)

    def update(self, dt):
        if self.cd_state.cold():
            raise StateExit(0)

        if self.cd_sprites.cold():
            self.cd_sprites.reset()
            self.current_sprite = choice(self.sprites)

        pos = (self.app.logical_rect.centerx,
               self.app.logical_rect.centery / 2)
        sheet, srcrect = self.current_sprite
        texture = CACHE['texture'][sheet]
        dstrect = srcrect.move_to(center=pos).scale_by((8, 8))
        texture.draw(srcrect=srcrect, dstrect=dstrect)

    def draw(self):
        self.texture.draw(dstrect=self.rect)
