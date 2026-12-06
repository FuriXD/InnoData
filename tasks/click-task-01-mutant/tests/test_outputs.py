import click


def get_choices(case_sensitive: bool, incomplete: str) -> list[str]:
    choice = click.Choice(["Straße", "start"], case_sensitive=case_sensitive)
    command = click.Command("cmd")
    argument = click.Argument(["value"], type=choice)
    return [
        item.value
        for item in choice.shell_complete(click.Context(command), argument, incomplete)
    ]


def test_unicode_casefold_completion_matches_expansion():
    assert get_choices(False, "STRASS") == ["Straße"]


def test_ascii_case_insensitive_completion_is_preserved():
    assert get_choices(False, "STA") == ["start"]


def test_case_sensitive_completion_stays_case_sensitive():
    assert get_choices(True, "STR") == []
