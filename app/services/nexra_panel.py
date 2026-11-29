"""HTTP client for calling Nexra Panel's bot-facing API (shared-secret auth)."""

from __future__ import annotations

import httpx

from ..config import settings


class NexraPanelError(Exception):
    pass


class DeductUnsupported(NexraPanelError):
    """The panel is running a build without /bot/admin/deduct."""


class SubPanelError(NexraPanelError):
    """The panel refused to make a reseller's sub-panel. `message` is the
    panel's own reason (English), `status` its HTTP status, so the flow can
    tell a taken username or a short balance from everything else."""

    def __init__(self, status: int, message: str) -> None:
        super().__init__(f"{status}: {message}")
        self.status = status
        self.message = message


class NexraPanelClient:
    def __init__(self) -> None:
        self._base_url = settings.nexra_panel_api_url.rstrip("/")
        self._headers = {"X-Bot-Api-Key": settings.nexra_panel_bot_api_key}

    def _client(self, timeout: float = 15.0) -> httpx.AsyncClient:
        return httpx.AsyncClient(base_url=self._base_url, headers=self._headers, timeout=timeout)

    async def _request(
        self, method: str, path: str, *, timeout: float = 15.0, **kwargs
    ) -> httpx.Response:
        """Every call goes through here, so a panel that can't be reached — timed
        out, refused, DNS gone — arrives as NexraPanelError like any other
        failure. Raw httpx errors escape the handler instead, and whoever pressed
        the button is met with silence and no idea why.
        """
        try:
            async with self._client(timeout) as client:
                return await client.request(method, path, **kwargs)
        except httpx.HTTPError as exc:
            raise NexraPanelError(
                f"ارتباط با پنل برقرار نشد ({type(exc).__name__})"
            ) from exc

    @staticmethod
    def _ok(resp: httpx.Response) -> dict | list:
        if resp.status_code >= 400:
            raise NexraPanelError(f"{resp.status_code}: {resp.text}")
        return resp.json()["data"]

    async def get_admins(self, telegram_id: int) -> list[dict]:
        """Every panel this Telegram account owns — empty list if none.

        Tolerates a panel still running the pre-multi-panel code, which answers
        with a single admin object instead of a list; without this, a bot
        deployed ahead of its panel breaks for every non-superadmin.
        """
        resp = await self._request("GET", f"/bot/admin/{telegram_id}")
        if resp.status_code == 404:
            return []
        data = self._ok(resp)
        if isinstance(data, dict):
            return [data]
        return data or []

    async def get_admin(self, telegram_id: int) -> dict | None:
        """Their single panel, or None. Returns None when they own several, since
        no one panel is 'the' answer — callers needing that case use get_admins."""
        admins = await self.get_admins(telegram_id)
        return admins[0] if len(admins) == 1 else None

    async def list_all_admins(self) -> list[dict]:
        resp = await self._request("GET", "/bot/admins", timeout=30.0)
        return self._ok(resp)

    async def topup(self, telegram_id: int, added_gb: float, username: str | None = None) -> dict:
        resp = await self._request(
            "POST",
            "/bot/admin/topup",
            json={"telegram_id": telegram_id, "added_gb": added_gb, "username": username},
        )
        return self._ok(resp)

    async def create_admin(
        self,
        username: str,
        password: str,
        panel: str,
        traffic_gb: float,
        expiry_days: int | None,
        telegram_id: int | None,
    ) -> dict:
        resp = await self._request(
            "POST",
            "/bot/admin/create",
            timeout=30.0,
            json={
                "username": username,
                "password": password,
                "panel": panel,
                "traffic_gb": traffic_gb,
                "expiry_days": expiry_days,
                "telegram_id": telegram_id,
            },
        )
        return self._ok(resp)

    async def create_sub_admin(
        self,
        telegram_id: int,
        source_username: str,
        username: str,
        password: str,
        white_label: bool,
        traffic_gb: float = 0,
        dry_run: bool = False,
    ) -> dict:
        """A reseller's panel for a colleague of theirs, on the same server as
        `source_username` (one of their own panels), made with `traffic_gb`
        once that has been paid for. `dry_run` only checks it would work."""
        resp = await self._request(
            "POST",
            "/bot/admin/create-sub",
            timeout=30.0,
            json={
                "telegram_id": telegram_id,
                "source_username": source_username,
                "username": username,
                "password": password,
                "white_label": white_label,
                "traffic_gb": traffic_gb,
                "dry_run": dry_run,
            },
        )
        if resp.status_code >= 400:
            try:
                body = resp.json()
                message = body.get("message") or body.get("detail") or resp.text
            except ValueError:
                message = resp.text
            # A panel too old to have the endpoint answers FastAPI's bare 404.
            if resp.status_code in (404, 405) and "success" not in resp.text:
                message = "This feature needs the latest Nexra panel update"
            raise SubPanelError(resp.status_code, str(message))
        return resp.json()["data"]

    async def set_subpanels(self, telegram_id: int, enabled: bool) -> list[str]:
        """Turn panel-making on or off for every panel this Telegram account
        owns; returns their usernames."""
        resp = await self._request(
            "POST", "/bot/admin/subpanels", json={"telegram_id": telegram_id, "enabled": enabled}
        )
        if resp.status_code in (404, 405) and "success" not in resp.text:
            raise NexraPanelError("این قابلیت به آخرین نسخه‌ی پنل نکسرا نیاز دارد")
        return self._ok(resp)["usernames"]

    async def list_sales_bots(self) -> list[dict]:
        """Every sales bot assigned to a customer, with when it was made and
        the customer's Telegram ID."""
        resp = await self._request("GET", "/bot/sales-bots")
        if resp.status_code in (404, 405) and "success" not in resp.text:
            raise NexraPanelError("این قابلیت به آخرین نسخه‌ی پنل نکسرا نیاز دارد")
        return self._ok(resp) or []

    async def list_panels(self) -> list[str]:
        """Names of the Marzban panels a new reseller can be created on.

        Falls back to deriving the names from existing admins when the panel is
        still running a build without /bot/panels, so the bot keeps working if it
        is deployed ahead of the panel.
        """
        resp = await self._request("GET", "/bot/panels")
        if resp.status_code == 404:
            admins = await self.list_all_admins()
            return sorted({a["panel"] for a in admins if a.get("panel")})
        return sorted(self._ok(resp) or [])

    async def grant(self, username: str, added_gb: float) -> dict:
        resp = await self._request(
            "POST", "/bot/admin/grant", json={"username": username, "added_gb": added_gb}
        )
        return self._ok(resp)

    async def deduct(self, username: str, removed_gb: float) -> dict:
        """Take traffic off a panel — the reverse of grant, so its total quota
        shrinks as well as what's left of it.

        A panel too old to have the endpoint answers FastAPI's bare 404, which is
        told apart from "no such panel" so the superadmin knows to update it
        rather than doubting the username.
        """
        resp = await self._request(
            "POST", "/bot/admin/deduct", json={"username": username, "removed_gb": removed_gb}
        )
        if resp.status_code in (404, 405) and "success" not in resp.text:
            raise DeductUnsupported(resp.text)
        return self._ok(resp)

    async def change_password(
        self, telegram_id: int, current_password: str, new_password: str, username: str | None = None
    ) -> dict:
        resp = await self._request(
            "POST",
            "/bot/admin/change-password",
            json={
                "telegram_id": telegram_id,
                "current_password": current_password,
                "new_password": new_password,
                "username": username,
            },
        )
        return self._ok(resp)

    async def set_suspension(
        self, telegram_id: int, username: str, reason: str | None
    ) -> dict:
        """Record why a panel is locked (None: it isn't any more), so the panel's
        login page can tell its admin instead of just rejecting the password."""
        resp = await self._request(
            "POST",
            "/bot/admin/suspension",
            json={"telegram_id": telegram_id, "username": username, "reason": reason},
        )
        return self._ok(resp)

    async def get_all_credentials(self) -> list[dict]:
        resp = await self._request("GET", "/bot/admins/credentials")
        return self._ok(resp)

    async def get_festival(self) -> dict | None:
        """The festival as the panel has it set ({enabled, ends_at, active}), so
        one switch in the panel's Settings runs it in both places. None from a
        panel too old to have one."""
        resp = await self._request("GET", "/dashboard/branding", timeout=10.0)
        data = self._ok(resp)
        festival = (data or {}).get("festival") if isinstance(data, dict) else None
        return festival if isinstance(festival, dict) else None

    async def sync_telegram_ids(self) -> dict:
        resp = await self._request("POST", "/bot/admins/sync-telegram-ids", timeout=30.0)
        return self._ok(resp)


nexra_panel = NexraPanelClient()
