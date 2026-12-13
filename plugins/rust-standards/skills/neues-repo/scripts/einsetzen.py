#!/usr/bin/env python3
"""Nur Klebstoff: liest die Argumente, ruft den Anwendungsfall, macht daraus den Exit-Code."""

import argparse
import sys
from pathlib import Path

from einrichtung import EinrichtungFehler, Klon, Projekt, RepoName, Ziel, einrichten


def argumente() -> argparse.Namespace:
    """Die Argumente der Befehlszeile."""
    parser = argparse.ArgumentParser(
        description="Setzt Name und Ziel in einen frischen Klon von rust-vorlage ein."
    )
    parser.add_argument("--name", required=True, help="Name des Repos")
    parser.add_argument("--ziel", required=True, help="was das Programm tut und für wen")
    parser.add_argument("--repo", type=Path, default=Path(), help="Ordner des Klons")
    return parser.parse_args()


def main() -> int:
    """Verdrahtet Klon und Anwendungsfall."""
    args = argumente()
    try:
        projekt = Projekt(RepoName(args.name), Ziel(args.ziel))
        geschrieben = einrichten(projekt, Klon(args.repo))
    except EinrichtungFehler as fehler:
        print(f"Fehler: {fehler}", file=sys.stderr)
        return 1
    print("Geschrieben: " + ", ".join(geschrieben))
    return 0


if __name__ == "__main__":
    sys.exit(main())
