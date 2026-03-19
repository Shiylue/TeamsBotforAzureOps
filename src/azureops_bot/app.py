from __future__ import annotations

import sys
from http import HTTPStatus

from aiohttp import web
from botbuilder.core import BotFrameworkAdapterSettings, TurnContext
from botbuilder.integration.aiohttp import BotFrameworkHttpAdapter
from botbuilder.schema import Activity

from azureops_bot.bot import AzureOpsBot
from azureops_bot.command_router import CommandRouter
from azureops_bot.config import get_settings
from azureops_bot.providers import build_provider


SETTINGS = get_settings()
ADAPTER = BotFrameworkHttpAdapter(
    BotFrameworkAdapterSettings(SETTINGS.microsoft_app_id, SETTINGS.microsoft_app_password)
)
PROVIDER = build_provider(SETTINGS)
ROUTER = CommandRouter(PROVIDER, SETTINGS)
BOT = AzureOpsBot(ROUTER)


async def on_error(context: TurnContext, error: Exception) -> None:
    print(f"[on_turn_error] {error}", file=sys.stderr)
    await context.send_activity("The bot hit an unexpected error. Check the service logs.")


ADAPTER.on_turn_error = on_error


async def messages(request: web.Request) -> web.Response:
    if "application/json" not in request.headers.get("Content-Type", ""):
        return web.Response(status=HTTPStatus.UNSUPPORTED_MEDIA_TYPE)

    body = await request.json()
    activity = Activity().deserialize(body)
    auth_header = request.headers.get("Authorization", "")

    invoke_response = await ADAPTER.process_activity(activity, auth_header, BOT.on_turn)
    if invoke_response:
        return web.json_response(data=invoke_response.body, status=invoke_response.status)
    return web.Response(status=HTTPStatus.OK)


async def health(_: web.Request) -> web.Response:
    return web.json_response(
        {
            "status": "ok",
            "provider": SETTINGS.provider,
            "allowed_subscriptions": SETTINGS.allowed_subscriptions,
            "allowed_resource_groups": SETTINGS.allowed_resource_groups,
        }
    )


def create_app() -> web.Application:
    app = web.Application()
    app.router.add_post("/api/messages", messages)
    app.router.add_get("/healthz", health)
    return app


def main() -> None:
    web.run_app(create_app(), host="0.0.0.0", port=SETTINGS.port)


if __name__ == "__main__":
    main()
