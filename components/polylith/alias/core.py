import operator
from functools import reduce


def _to_key_with_values(acc: dict, alias: str) -> dict:
    k, v = str.split(alias, "=")

    values = [str.strip(val) for val in str.split(v, ",")]

    return {**acc, k: values}


def parse(aliases: list[str]) -> dict[str, list[str]]:
    """Parse a list of aliases defined as key=value(s) into a dictionary"""
    return reduce(_to_key_with_values, aliases, {})


def _normalized_name(name: str) -> str:
    chars = {"-", "."}

    normalized = reduce(lambda acc, char: str.replace(acc, char, "_"), chars, name)

    return str.lower(normalized)


def pick(aliases: dict[str, list[str]], keys: set) -> set:
    normalized_keys = {_normalized_name(k) for k in keys}

    matrix = [v for k, v in aliases.items() if _normalized_name(k) in normalized_keys]

    flattened: list = reduce(operator.iadd, matrix, [])

    return set(flattened)
