"""Base entity for Backrest integration."""

from __future__ import annotations

from typing import TYPE_CHECKING

from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

if TYPE_CHECKING:
    from .coordinator import BackrestCoordinator

# HA 2026.8 replaced the identifier based `via_device` (removed in 2027.8)
# with the device registry id based `via_device_id`.
VIA_DEVICE_ID_SUPPORTED = "via_device_id" in DeviceInfo.__annotations__


class BackrestEntity(CoordinatorEntity["BackrestCoordinator"]):
    """Base entity for Backrest."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: BackrestCoordinator,
        device_info: DeviceInfo,
    ) -> None:
        """Initialize base entity."""
        super().__init__(coordinator)
        self._attr_device_info = device_info


@callback
def async_link_to_parent(
    hass: HomeAssistant,
    entry_id: str,
    device: DeviceInfo,
    parent: DeviceInfo,
) -> DeviceInfo:
    """Link device info to its parent device, registering the parent first."""
    if not VIA_DEVICE_ID_SUPPORTED:
        device["via_device"] = next(iter(parent["identifiers"]))  # type: ignore[typeddict-unknown-key]
        return device
    parent_device = dr.async_get(hass).async_get_or_create(
        config_entry_id=entry_id, **parent
    )
    device["via_device_id"] = parent_device.id
    return device


@callback
def async_plan_device_info(
    hass: HomeAssistant,
    entry_id: str,
    plan_id: str,
    plan_name: str,
    repo_id: str,
    base_url: str,
) -> DeviceInfo:
    """Return device info for a backup plan, linked to its repository."""
    return async_link_to_parent(
        hass,
        entry_id,
        DeviceInfo(
            identifiers={(DOMAIN, f"{entry_id}_plan_{plan_id}")},
            name=plan_name,
            manufacturer="Backrest",
            model="Backup Plan",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=base_url,
        ),
        repo_device_info(entry_id, repo_id, base_url),
    )


def repo_device_info(
    entry_id: str,
    repo_id: str,
    base_url: str,
) -> DeviceInfo:
    """Return device info for a repository."""
    return DeviceInfo(
        identifiers={(DOMAIN, f"{entry_id}_repo_{repo_id}")},
        name=f"Repository: {repo_id}",
        manufacturer="Backrest",
        model="Repository",
        entry_type=DeviceEntryType.SERVICE,
        configuration_url=base_url,
    )
