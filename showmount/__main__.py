from . import cli


def init() -> None:
    cli.main()


init()


__all__ = ("init",)
