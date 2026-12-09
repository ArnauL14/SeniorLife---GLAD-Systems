"""Enumeració NivellRisc (P9): ALT, MITJA, BAIX."""
from enum import IntEnum


class NivellRisc(IntEnum):
    """Nivell de risc d'un llindar o d'una alerta.

    És un IntEnum perquè els nivells es puguin comparar i ordenar:
    BAIX < MITJA < ALT. Així, "el risc més alt" és simplement max(...).
    Els noms coincideixen amb els valors guardats a la BD ('BAIX', 'MITJA', 'ALT').
    """

    BAIX = 1
    MITJA = 2
    ALT = 3
