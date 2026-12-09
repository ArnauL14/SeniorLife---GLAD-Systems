"""Configuració de l'aplicació. Patró Singleton: una sola instància compartida."""
import os


class Config:
    _instance = None

    def __init__(self) -> None:
        self.db_path = os.environ.get("SENIORLIFE_DB", "seniorlife.db")
        # Minuts sense confirmació abans d'escalar una alerta (UC-03, escenari 5a)
        self.minuts_escalat = int(os.environ.get("SENIORLIFE_MINUTS_ESCALAT", "15"))

    @classmethod
    def instance(cls) -> "Config":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        """Només per als tests."""
        cls._instance = None
