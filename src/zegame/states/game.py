from enum import StrEnum, auto
from random import choice

import glm
import pygame
import pygame._sdl2 as sdl2

import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from ddframework.gridlayout import GridLayout
from ddframework.statemachine import StateMachine
from ddframework.cache import cache as CACHE
from glm import vec2
from pgcooldown import Cooldown

import zegame.config as C
import zegame.globals as G

from zegame.launchers import mk_ball, mk_crosshair, mk_player
from zegame.types import Entity, SpriteLayer

cs.register()


class Phases(StrEnum):
    CREATE = auto()
    PLAY = auto()
    LINGER = auto()


sm = StateMachine()
sm.add(Phases.CREATE, Phases.PLAY)
sm.add(Phases.PLAY, Phases.LINGER)
sm.add(Phases.LINGER, None)


def mk_sprite(texture, srcrect, pos, layer=None, eid=None):
    if eid is None:
        eid = ecs.create_entity()
    prsa = cs.PRSA(pos=vec2(pos))
    if layer is not None:
        sprite = cs.TSprite(texture, srcrect, layer=layer)
    else:
        sprite = cs.TSprite(texture, srcrect)

    ecs.add_component(eid, cs.Comp.SPRITE, sprite)
    ecs.add_component(eid, cs.Comp.PRSA, prsa)


def mk_playfield(grid):
    texture = CACHE['texture']['tileset_legacy']
    atlas = CACHE['atlas']['tileset_legacy']

    mk_sprite(texture, atlas[C.WALLS['nw']], grid(0, 0).center, SpriteLayer.GROUND)
    mk_sprite(texture, atlas[C.WALLS['sw']], grid(0, C.ROWS - 1).center, SpriteLayer.GROUND)
    mk_sprite(texture, atlas[C.WALLS['ne']], grid(C.COLUMNS - 1, 0).center, SpriteLayer.GROUND)
    mk_sprite(texture, atlas[C.WALLS['se']], grid(C.COLUMNS - 1, C.ROWS - 1).center, SpriteLayer.GROUND)

    for x in range(1, C.COLUMNS - 1):
        mk_sprite(texture, atlas[C.WALLS['n']], grid(x, 0).center, SpriteLayer.GROUND)
        mk_sprite(texture, atlas[C.WALLS['s']], grid(x, C.ROWS - 1).center, SpriteLayer.GROUND)

    for y in range(1, C.ROWS - 1):
        mk_sprite(texture, atlas[C.WALLS['w']], grid(0, y).center, SpriteLayer.GROUND)
        mk_sprite(texture, atlas[C.WALLS['e']], grid(C.COLUMNS - 1, y).center, SpriteLayer.GROUND)

    for y in range(1, C.ROWS - 1):
        for x in range(1, C.COLUMNS - 1):
            mk_sprite(texture, atlas['16-0'], grid(x, y).center, SpriteLayer.GROUND)


def mk_mobs(grid):
    texture = CACHE['texture']['colored_tilemap']
    atlas = CACHE['atlas']['colored_tilemap']

    for x in range(3, 13):
        for y in range(5, 10):
            idx = choice(C.MOBS_1BIT)
            mk_sprite(texture, atlas[idx], grid(x, y).center, SpriteLayer.ENEMIES)


class Game(GameState):
    def __init__(self, app):
        self.app = app

        self.playfield_grid = GridLayout.from_cells(C.COLUMNS, C.ROWS, C.TILESIZE)
        self.playfield_grid.center = self.app.logical_rect.center

        self.screen_grid = GridLayout.from_cellsize(self.app.logical_rect, 16, 16)

        G.keys = pygame.key.get_pressed()
        G.mp = self.app.renderer.coordinates_from_window(pygame.mouse.get_pos())
        G.mb = pygame.mouse.get_pressed()
        self.emouse_pos = (0, 0)

        self.max_balls = self.available_balls = C.DEFAULT_MAX_BALLS
        self.fire_cooldown = Cooldown(C.DEFAULT_SHOOT_COOLDOWN)
        self.ball_speed = C.DEFAULT_BALL_SPEED

    def reset(self, *args, **kwargs):
        ecs.reset()
        self.walker = sm.walker()
        self.state = next(self.walker)

        mk_player(self.playfield_grid)
        mk_crosshair(G.mp)

        # pygame.mouse.set_pos(self.app.logical_rect.center)

    def restart(self, from_state, result):
        ...

    def dispatch_event(self, e):
        if e.type == pygame.QUIT:
            raise StateExit(-1)
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                raise StateExit(0)
        elif e.type == pygame.MOUSEMOTION:
            self.emouse_pos = e.pos

    def update_create(self, dt):
        mk_playfield(self.playfield_grid)

        self.balls = [mk_ball(self.screen_grid(i, 0).center)
                      for i in range(self.max_balls)]
        self.available_balls = len(self.balls)

        self.state = next(self.walker)

    def update_play(self, dt):
        v = vec2()
        if G.keys[pygame.K_w]: v += (0, -1)
        if G.keys[pygame.K_s]: v += (0, 1)
        if G.keys[pygame.K_a]: v += (-1, 0)
        if G.keys[pygame.K_d]: v += (1, 0)
        if glm.length(v): v = glm.normalize(v)
        ecs.update_component(Entity.PLAYER, cs.Comp.MOMENTUM, v * C.PLAYER_SPEED)

        if G.mb[0] and self.fire_cooldown.cold() and self.available_balls > 0:
            self.fire_cooldown.reset()
            self.available_balls -= 1

            slot_prsa = ecs.comp_of_eid(self.balls[self.available_balls], cs.Comp.PRSA)
            slot_prsa.alpha = 128

            pprsa = ecs.comp_of_eid(Entity.PLAYER, cs.Comp.PRSA)
            eid = mk_ball(pprsa.pos)
            delta = G.mp - pprsa.pos
            if glm.length(delta):
                v = glm.normalize(delta) * C.DEFAULT_BALL_SPEED
                ecs.add_component(eid, cs.Comp.MOMENTUM, v)

    def update_linger(self, dt):
        ...

    def update(self, dt):
        G.keys = pygame.key.get_pressed()
        G.mp = vec2(self.app.renderer.coordinates_from_window(pygame.mouse.get_pos()))
        G.mb = pygame.mouse.get_pressed()

        {Phases.CREATE: self.update_create,
         Phases.PLAY: self.update_play,
         Phases.LINGER: self.update_linger}[self.state](dt)

        ecs.run_system(cs.sys_momentum, cs.Comp.PRSA, cs.Comp.MOMENTUM, dt=dt)
        ecs.run_system(cs.sys_mouse, cs.Comp.PRSA, cs.Comp.WANTS_MOUSE, mouse=G.mp)

    def draw(self):
        ecs.run_bulk_system(cs.sys_bulk_draw_sprites, cs.Comp.SPRITE, cs.Comp.PRSA, layered=True)
