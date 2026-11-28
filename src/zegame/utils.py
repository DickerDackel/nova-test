from random import random

import glm
import pygame
import pygame._sdl2.video as sdl2
import tinyecs as ecs
import tinyecs.compsys as cs

import zegame.config as C


def add_followup(eid, followup):
    if ecs.eid_has(eid, cs.Comp.FOLLOWUP):
        # Note, set(set()) doesn't nest but flatten
        f = {ecs.comp_of_eid(eid, cs.Comp.FOLLOWUP)}
        f.add(followup)
        ecs.update_component(eid, cs.Comp.FOLLOWUP, f)
    else:
        ecs.add_component(eid, cs.Comp.FOLLOWUP, followup)


def load_spritesheet(fname, renderer, size, offset, colorkey=None):
    image = pygame.image.load(fname)
    if colorkey is not None:
        image.set_colorkey(colorkey)

    texture = sdl2.Texture.from_surface(renderer, image)

    w, h = image.get_size()
    steps_x = w // size
    steps_y = h // size

    sprites = {f'{x}-{y}': pygame.Rect(x * offset, y * offset, size, size)
               for x in range(steps_x)
               for y in range(steps_y)}

    return texture, sprites


def load_texture(fname, renderer, colorkey=None):
    image = pygame.image.load(fname)
    if colorkey is not None:
        image.set_colorkey(colorkey)

    texture = sdl2.Texture.from_surface(renderer, image)
    atlas = {'image': texture.get_rect()}

    return texture, atlas


def nova_update_collision_filter(body, enabled=None, group=None, category=None, mask=None):
    cf = body.collision_filter
    if enabled  is not None: cf.enabled  = enabled
    if group    is not None: cf.group    = group
    if category is not None: cf.category = category
    if mask     is not None: cf.mask     = mask
    body.collision_filter = cf


def random_vector(min_speed, max_speed):
    angle = glm.radians(random() * 360)
    length = min_speed + random() * (max_speed - min_speed)
    v = glm.vec2(1, 0) * length

    return glm.rotate(v, angle)


def sprite_from_text(txt, font, color, renderer, eid=None):
    label = font.render(txt, False, color)
    texture = sdl2.Texture.from_surface(renderer, label)
    srcrect = label.get_rect()

    return cs.TSprite(texture, srcrect)
