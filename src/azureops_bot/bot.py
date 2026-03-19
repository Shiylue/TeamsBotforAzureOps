from __future__ import annotations

from botbuilder.core import MessageFactory, TurnContext
from botbuilder.core.teams import TeamsActivityHandler

from azureops_bot.command_router import CommandRouter


class AzureOpsBot(TeamsActivityHandler):
    def __init__(self, router: CommandRouter) -> None:
        super().__init__()
        self._router = router

    async def on_message_activity(self, turn_context: TurnContext) -> None:
        response = await self._router.handle(turn_context.activity.text or "")
        await turn_context.send_activity(MessageFactory.text(response))
