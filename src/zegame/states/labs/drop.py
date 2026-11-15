import pygame
import tinyecs as ecs
import tinyecs.compsys as cs

from ddframework.app import GameState, StateExit
from ddframework.statemachine import StateMachine
from pgcooldown import CronD

import zegame.globals as G

sm = StateMachine()
sm.add('setup', 'run')
sm.add('run', None)


class State(GameState):
    def __init__(self, app):
        self.app = app
        self.crond = CronD()
        self.paused = None

    def reset(self, *args, **kwargs):
        ecs.reset()
        self.paused = False
        self.crond.heap = []

        self.walker = sm.walker()
        self.state = next(self.walker)

    def restart(self, from_state, result):
        ...

    def dispatch_event(self, e):
        if e.type == pygame.QUIT:
            raise StateExit(-1)
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                raise StateExit(0)
            if e.key == pygame.K_q and e.mod & pygame.KMOD_CTRL:
                raise StateExit(-1)
            elif e.key == pygame.K_p:
                self.paused = not self.paused
        elif e.type == pygame.MOUSEBUTTONDOWN:
            ...
        elif e.type == pygame.MOUSEBUTTONUP:
            ...

        G.mp = self.app.renderer.coordinates_from_window(pygame.mouse.get_pos())
        G.mb = pygame.mouse.get_pressed()
        G.keys = pygame.key.get_pressed()

    def update_setup(self, dt):
        self.state = next(self.walker)

    def update_run(self, dt):
        ...

    def update(self, dt):
        if self.paused: return

        {'setup': self.update_setup,
         'run':   self.update_run}[self.state](dt)

        self.crond.update()

        # global -------------------------------------------------------
        ecs.run_system(cs.sys_mouse, cs.Comp.PRSA, cs.Comp.WANTS_MOUSE, mouse=G.mp)

        # Time based ---------------------------------------------------
        ecs.run_system(cs.sys_crond, cs.Comp.CROND)
        ecs.run_system(cs.sys_timer, cs.Comp.TIMER)
        ecs.run_system(cs.sys_emitter, cs.Comp.EMITTER, cs.Comp.PRSA)

        # Dynamics and mutators ----------------------------------------
        ecs.run_system(cs.sys_lerp_alpha, cs.Comp.LERP_ALPHA, cs.Comp.PRSA)
        ecs.run_system(cs.sys_lerp_angle, cs.Comp.LERP_ANGLE, cs.Comp.PRSA)
        ecs.run_system(cs.sys_lerp_momentum, cs.Comp.LERP_MOMENTUM, cs.Comp.PRSA)
        ecs.run_system(cs.sys_lerp_position, cs.Comp.LERP_POSITION, cs.Comp.PRSA)
        ecs.run_system(cs.sys_lerp_scale, cs.Comp.LERP_SCALE, cs.Comp.PRSA)
        ecs.run_system(cs.sys_sprite_anim, cs.Comp.SPRITE_ANIM)

        # Aiming and tracking ------------------------------------------
        ecs.run_system(cs.sys_anchor, cs.Comp.PRSA, cs.Comp.ANCHOR)
        ecs.run_system(cs.sys_aim_at, cs.Comp.PRSA, cs.Comp.ANCHOR)
        ecs.run_system(cs.sys_align_momentum, cs.Comp.PRSA, cs.Comp.MOMENTUM, cs.Comp.ALIGN_MOMENTUM)
        ecs.run_system(cs.sys_align_with, cs.Comp.PRSA, cs.Comp.ALIGN_WITH)
        ecs.run_system(cs.sys_track_direct, cs.Comp.PRSA, cs.Comp.MOMENTUM, cs.Comp.TRACK_DIRECT, dt=dt)
        ecs.run_system(cs.sys_track_propnav, cs.Comp.PRSA, cs.Comp.MOMENTUM, cs.Comp.TRACK_PROPNAV, dt=dt)
        ecs.run_system(cs.sys_bounce, cs.Comp.PRSA, cs.Comp.SPRITE, cs.Comp.MOMENTUM, cs.Comp.WORLD)

        # Momentum mutators --------------------------------------------
        ecs.run_system(cs.sys_friction, cs.Comp.MOMENTUM, cs.Comp.FRICTION, dt=dt)
        ecs.run_system(cs.sys_gravity, cs.Comp.MOMENTUM, cs.Comp.GRAVITY, dt=dt)
        ecs.run_system(cs.sys_momentum, cs.Comp.PRSA, cs.Comp.MOMENTUM, dt=dt)

        # Lifecycle and reaping ----------------------------------------
        ecs.run_system(cs.sys_container, cs.Comp.PRSA, cs.Comp.CONTAINER)
        ecs.run_system(cs.sys_lifetime, cs.Comp.LIFETIME)
        ecs.run_system(cs.sys_followup, cs.Comp.IS_KILLED, cs.Comp.FOLLOWUP)
        ecs.run_system(cs.sys_kill_with_parent, cs.Comp.KILL_WITH_PARENT)
        ecs.run_system(cs.sys_reap, cs.Comp.IS_KILLED)

    def draw(self):
        ecs.run_bulk_system(cs.sys_bulk_draw_sprites, cs.Comp.SPRITE, cs.Comp.PRSA, layered=True)
        # ecs.run_system(0, cs.sys_draw_sprite, cs.Comp.SPRITE, cs.Comp.PRSA)

        self.app.window.title = f'{self.app.title} - FPS: {self.app.current_fps:.3f}  Entities: {len(ecs.eidx)} cs.Components: {len(ecs.oidx)}'
