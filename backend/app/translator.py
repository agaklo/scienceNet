"""Tłumaczenie maszynowe angielski → polski modelem Argos Translate.

Model działa lokalnie (bez internetu i bez płatnych usług). Przy pierwszym użyciu
pakiet językowy en→pl jest pobierany z indeksu Argos i zapisywany na dysku –
kolejne uruchomienia korzystają już z kopii lokalnej.
"""
import logging
import threading
from typing import Protocol

logger = logging.getLogger("sciencenet")

SOURCE_LANG = "en"
TARGET_LANG = "pl"


class TranslationError(Exception):
    """Model tłumaczący jest niedostępny albo tłumaczenie się nie powiodło."""


class Translator(Protocol):
    name: str

    def translate(self, text: str) -> str:
        """Tłumaczy tekst (operacja blokująca – wywoływać w osobnym wątku)."""
        ...


class ArgosTranslator:
    """Tłumacz oparty na Argos Translate; model ładowany leniwie przy pierwszym tłumaczeniu."""

    name = "Argos Translate (en→pl)"

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._translation = None

    def _load(self):  # type: ignore[no-untyped-def]
        with self._lock:
            if self._translation is not None:
                return self._translation
            try:
                import argostranslate.package
                import argostranslate.translate
            except ImportError as exc:
                raise TranslationError(
                    "Brak biblioteki argostranslate – uruchom: pip install -r requirements.txt"
                ) from exc

            try:
                if not self._find_installed():
                    logger.info("Pobieram model tłumaczący %s→%s (jednorazowo)…", SOURCE_LANG, TARGET_LANG)
                    argostranslate.package.update_package_index()
                    package = next(
                        p
                        for p in argostranslate.package.get_available_packages()
                        if p.from_code == SOURCE_LANG and p.to_code == TARGET_LANG
                    )
                    argostranslate.package.install_from_path(package.download())
                self._translation = self._find_installed()
            except StopIteration as exc:
                raise TranslationError("W indeksie Argos nie ma modelu en→pl") from exc
            except Exception as exc:  # brak internetu przy pierwszym pobraniu itp.
                raise TranslationError(f"Nie udało się przygotować modelu tłumaczącego: {exc}") from exc

            if self._translation is None:
                raise TranslationError("Model tłumaczący en→pl nie jest zainstalowany")
            logger.info("Model tłumaczący %s gotowy", self.name)
            return self._translation

    @staticmethod
    def _find_installed():  # type: ignore[no-untyped-def]
        import argostranslate.translate

        languages = {lang.code: lang for lang in argostranslate.translate.get_installed_languages()}
        source, target = languages.get(SOURCE_LANG), languages.get(TARGET_LANG)
        if source is None or target is None:
            return None
        return source.get_translation(target)

    def translate(self, text: str) -> str:
        translation = self._load()
        try:
            return translation.translate(text)
        except Exception as exc:
            raise TranslationError(f"Błąd tłumaczenia: {exc}") from exc
