"""Formatage des nombres selon la langue active.

Le nom du module reste `format_fr` pour ne pas casser les imports existants,
mais les fonctions s'adaptent désormais à la langue :
  - français : virgule décimale, espace insécable pour les milliers, « 9,4 % » ;
  - anglais  : point décimal, virgule pour les milliers, « 9.4% ».
"""

from __future__ import annotations

from utils import i18n

# Espace insécable étroit, séparateur de milliers en français.
INSECABLE = " "


def _en() -> bool:
    return i18n.langue() == "en"


def pourcent(valeur: float, decimales: int = 1) -> str:
    """0.192 -> « 19,2 % » (fr) ou « 19.2% » (en)."""
    brut = f"{valeur * 100:.{decimales}f}"
    if _en():
        return f"{brut}%"
    return f"{brut.replace('.', ',')}{INSECABLE}%"


def nombre(valeur: float, decimales: int = 1) -> str:
    """2.04 -> « 2,0 » (fr) ou « 2.0 » (en)."""
    brut = f"{valeur:.{decimales}f}"
    return brut if _en() else brut.replace(".", ",")


def entier(valeur: int) -> str:
    """253680 -> « 253 680 » (fr) ou « 253,680 » (en)."""
    brut = f"{valeur:,}"
    return brut if _en() else brut.replace(",", INSECABLE)


def points(valeur: float, decimales: int = 1) -> str:
    """Écart en points : 0.098 -> « +9,8 pts » (fr) ou « +9.8 pts » (en)."""
    brut = f"{valeur * 100:+.{decimales}f}"
    return f"{brut} pts" if _en() else f"{brut.replace('.', ',')} pts"
