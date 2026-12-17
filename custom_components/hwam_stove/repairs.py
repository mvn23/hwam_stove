from homeassistant.components.repairs import RepairsFlow, RepairsFlowResult
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er


def remove_obsolete_entities(hass: HomeAssistant, entity_ids: list[er.RegistryEntry]):
    """Find and remove obsolete entities from the entity registry."""

    ent_reg = er.async_get(hass)

    for entity in entity_ids:
        ent_reg.async_remove(entity.entity_id)


class RemoveOldEntitiesFlow(RepairsFlow):
    """Remove obsolete entities after confirmation."""

    async def async_step_init(
        self, user_input: dict[str, str] | None = None
    ) -> RepairsFlowResult:
        """Start the fix."""
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, str] | None = None
    ) -> RepairsFlowResult:
        """Ask the user to confirm, then fix it."""
        if user_input is not None:
            remove_obsolete_entities(self.hass, self.data)
            return self.async_create_entry(data={})

        return self.async_show_form(step_id="confirm")


async def async_create_fix_flow(
    hass: HomeAssistant,
    issue_id: str,
    data: dict[str, str | int | float | None] | None,
) -> RepairsFlow:
    """Create the flow that fixes an issue."""
    return RemoveOldEntitiesFlow()
