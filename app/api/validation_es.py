"""Traducción al español de los errores de validación (422) y de HTTP genéricos."""
from typing import Any

_HTTP_MESSAGES = {
    400: "Solicitud incorrecta",
    401: "No autenticado",
    403: "Acceso denegado",
    404: "Recurso no encontrado",
    405: "Método no permitido",
    415: "Tipo de contenido no soportado",
}


def http_message(status_code: int, default: str) -> str:
    return _HTTP_MESSAGES.get(status_code, default)


def _fmt_enum(ctx: dict[str, Any]) -> str:
    return str(ctx.get("expected", "")).replace(" or ", " o ")


_TRANSLATIONS = {
    "missing": lambda c: "El campo es obligatorio",
    "string_too_short": lambda c: f"Debe tener al menos {c.get('min_length')} caracteres",
    "string_too_long": lambda c: f"Debe tener como máximo {c.get('max_length')} caracteres",
    "string_pattern_mismatch": lambda c: "Tiene un formato no válido (solo letras y guion bajo)",
    "greater_than_equal": lambda c: f"Debe ser mayor o igual a {c.get('ge')}",
    "greater_than": lambda c: f"Debe ser mayor que {c.get('gt')}",
    "less_than_equal": lambda c: f"Debe ser menor o igual a {c.get('le')}",
    "less_than": lambda c: f"Debe ser menor que {c.get('lt')}",
    "int_parsing": lambda c: "Debe ser un número entero válido",
    "int_type": lambda c: "Debe ser un número entero",
    "int_from_float": lambda c: "Debe ser un número entero, sin decimales",
    "string_type": lambda c: "Debe ser un texto",
    "enum": lambda c: f"Valor no válido; los permitidos son: {_fmt_enum(c)}",
    "extra_forbidden": lambda c: "Campo no permitido",
    "json_invalid": lambda c: "El cuerpo de la solicitud no es un JSON válido",
    "model_attributes_type": lambda c: "El cuerpo de la solicitud debe ser un objeto JSON",
    "dict_type": lambda c: "El cuerpo de la solicitud debe ser un objeto JSON",
}


def translate_errors(errors: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Convierte los errores de pydantic en una lista serializable con mensajes en español."""
    result = []
    for err in errors:
        ctx = err.get("ctx") or {}
        kind = err.get("type", "")
        if kind == "value_error" and "error" in ctx:
            msg = str(ctx["error"])
        elif kind in _TRANSLATIONS:
            msg = _TRANSLATIONS[kind](ctx)
        else:
            msg = err.get("msg", "Valor no válido")
        result.append({"type": kind, "loc": list(err.get("loc", [])), "msg": msg,
                       "input": err.get("input") if isinstance(err.get("input"), (str, int, float, bool, type(None)))
                       else None})
    return result
