from dataclasses import dataclass, field

from environs import Env


@dataclass
class Bots:
    bot_token: str
    admins: list[int] = field(default_factory=list)


@dataclass
class Finder:
    min_spread_percent: float
    scan_interval_sec: float


@dataclass
class Settings:
    bots: Bots
    finder: Finder


def get_settings(path: str = ".env") -> Settings:
    env = Env()
    env.read_env(path)

    return Settings(
        bots=Bots(
            bot_token=env.str("BOT_TOKEN"),
            admins=[int(admin) for admin in env.list("ADMINS", [])],
        ),
        finder=Finder(
            min_spread_percent=env.float("MIN_SPREAD_PERCENT", 1.0),
            scan_interval_sec=env.float("SCAN_INTERVAL_SEC", 5.0),
        ),
    )


settings = get_settings()
