from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    bot_token: str = ""
    # CSV of Telegram numeric IDs allowed to approve/reject top-up requests.
    superadmin_ids: str = ""

    # Must include the panel's URLPATH segment, e.g. https://panel.example.com/dashboard
    nexra_panel_api_url: str = ""
    # Must match nexra-panel's BOT_API_KEY setting.
    nexra_panel_bot_api_key: str = ""

    # Where a new reseller is told to log in. Left empty it is derived from
    # the API URL, which already carries the panel's URLPATH segment.
    panel_login_url: str = ""
    alarm_bot: str = "@NexraAlarmBot"
    manager_bot: str = "@NexraPanelsBot"

    sqlite_path: str = "data/topup_bot.db"
    media_dir: str = "data/media"

    # Allowed range for a single top-up request.
    min_gb: float = 200.0
    max_gb: float = 10000.0

    # How often to check every panel's remaining traffic for warnings.
    warning_scan_interval_seconds: int = 3600

    # Hour (Asia/Tehran) at which the daily backup is sent to the superadmins.
    backup_hour: int = 0
    # Hour (Asia/Tehran) for the nightly summary.
    digest_hour: int = 22

    # The management API the Nexra panel uses to run this bot (texts, buttons,
    # settings). 0 turns it off. The panel authenticates with
    # management_api_key, or with the key it already shares with the bot
    # (nexra_panel_bot_api_key) when that is left empty.
    management_port: int = 8090
    management_host: str = "0.0.0.0"
    management_api_key: str = ""

    # Sales bots (nexra-mirzabot) installed from this bot over SSH.
    nexrabot_install_url: str = "https://raw.githubusercontent.com/MHBehzadian/nexra-mirzabot/main/install.sh"
    # "latest", or a release such as v6.0.12 (a pre-release works too)
    nexrabot_release: str = "latest"
    # The secret code that gates panel management in every new sales bot.
    # Empty: each new bot gets a random one, shown when it is made.
    nexra_secret_code: str = ""
    # Email for the SSL certificate of a sales bot made on a domain (optional).
    cert_email: str = ""
    # Nexra Panel superadmin login, so a new sales bot is connected to the
    # panel (and given to its admin) by itself. Not needed when the panel runs
    # on the same server as the bot: install.sh finds it there.
    nexra_panel_owner_username: str = ""
    nexra_panel_owner_password: str = ""

    @property
    def management_key(self) -> str:
        return self.management_api_key or self.nexra_panel_bot_api_key

    @property
    def panel_login_link(self) -> str:
        return (self.panel_login_url or self.nexra_panel_api_url).rstrip("/") + (
            "" if self.panel_login_url else "/login"
        )

    @property
    def superadmin_id_list(self) -> list[int]:
        return [
            int(x) for x in self.superadmin_ids.split(",") if x.strip().lstrip("-").isdigit()
        ]


settings = Settings()
