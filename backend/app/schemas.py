"""Pydantic v2-моделі тіл запитів API."""

from __future__ import annotations

from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field, field_validator

Name = Annotated[str, Field(min_length=1, max_length=64)]
Weapon = Annotated[str, Field(min_length=1, max_length=32)]


class PlayerBase(BaseModel):
    """Спільні поля створення/оновлення гравця."""

    name: Name
    best_weapon: Weapon | None = None

    @field_validator("name")
    @classmethod
    def _clean_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("name must not be blank")
        return value

    @field_validator("best_weapon")
    @classmethod
    def _clean_best_weapon(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class PlayerCreate(PlayerBase):
    """Тіло ``POST /api/players``."""


class PlayerUpdate(PlayerBase):
    """Тіло ``PUT /api/players/{id}``."""


class FragBase(BaseModel):
    """Спільні поля створення/оновлення фрагу."""

    round_id: int = Field(gt=0)
    killer_id: int | None = Field(default=None, gt=0)
    victim_id: int = Field(gt=0)
    weapon: Weapon
    time: datetime | None = None

    @field_validator("weapon")
    @classmethod
    def _clean_weapon(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("weapon must not be blank")
        return value


class FragCreate(FragBase):
    """Тіло ``POST /api/frags``."""


class FragUpdate(FragBase):
    """Тіло ``PUT /api/frags/{id}``."""


class UpdateBestWeaponRequest(BaseModel):
    """Тіло ``POST /api/procedures/update-best-weapon``."""

    player_id: int = Field(gt=0)
