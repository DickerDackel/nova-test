from enum import IntEnum, StrEnum, auto
from typing import Sequence, TypeAlias

import pygame
import glm

Vector: TypeAlias = (pygame.Vector2 | glm.vec2 | Sequence[float])


class Entity(StrEnum):
    PLAYER = auto()
    CROSSHAIR = auto()


class SpriteLayer(IntEnum):
    BACKGROUND = auto()
    FX_BACKGROUND = auto()
    GROUND = auto()
    FX_GROUND = auto()
    DEBRIS = auto()
    ENEMIES = auto()
    PLAYER = auto()
    FX_ACTORS = auto()
    LOOT = auto()
    BULLETS = auto()
    FX_TOP = auto()
    HUD = auto()
    FX_HUD = auto()


class NovaCollisionGroup(IntEnum):
    PLAYER = auto()
    ENEMIES = auto()
    OBSTACLES = auto()
