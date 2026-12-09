"""Errors del domini. Els controllers els tradueixen a codis HTTP."""


class ErrorDomini(Exception):
    """Base de tots els errors de negoci."""


class NoTrobat(ErrorDomini):
    """El recurs demanat no existeix (HTTP 404)."""


class Conflicte(ErrorDomini):
    """L'operació xoca amb l'estat actual (HTTP 409)."""


class PerfilNoActiu(Conflicte):
    """L'usuari no té el perfil mèdic validat: no es pot monitoritzar (UC-03, precondició)."""
