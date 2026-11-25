#!/usr/bin/env python3
"""La version du commit courant, en SemVer, d'après les messages Conventional Commits.

Depuis la dernière version (le dernier tag vX.Y.Z) :
  un « feat!: … », ou « BREAKING CHANGE: » dans le corps  → version majeure      (v2.0.0)
  un « feat: … »                                          → version mineure      (v1.3.0)
  un « fix: … » ou « perf: … »                            → version de correctif (v1.2.1)
  rien que docs, ci, test, build, chore, refactor…        → pas de nouvelle version
Pas encore de tag : la première version est v1.0.0.

Écrit deux lignes pour $GITHUB_OUTPUT :
  version=v1.3.0   (vide : rien à publier)
  nouvelle=true    (false : le commit a déjà sa version ; on rejoue une livraison, on ne repose pas le tag)
"""

import re
import subprocess

CONVENTIONNEL = re.compile(r"^(?P<type>[a-z]+)(\([a-z0-9-]+\))?(?P<rupture>!)?: .+")
RUPTURE = re.compile(r"^BREAKING[ -]CHANGE: ", re.MULTILINE)
VERSION = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")

MAJEURE, MINEURE, CORRECTIF, RIEN = 3, 2, 1, 0


def niveau(message: str) -> int:
    """Ce qu'un message de commit demande : MAJEURE, MINEURE, CORRECTIF ou RIEN."""
    sujet, _, corps = message.strip().partition("\n")
    trouve = CONVENTIONNEL.match(sujet)
    if not trouve:
        return RIEN
    if trouve["rupture"] or RUPTURE.search(corps):
        return MAJEURE
    if trouve["type"] == "feat":
        return MINEURE
    if trouve["type"] in ("fix", "perf"):
        return CORRECTIF
    return RIEN


def prochaine(derniere: str | None, messages: list[str]) -> str | None:
    """La version qui suit « derniere » (v1.2.3), ou None s'il n'y a rien à publier."""
    if derniere is None:
        return "v1.0.0"
    besoin = max((niveau(message) for message in messages), default=RIEN)
    majeure, mineure, correctif = (int(x) for x in VERSION.match(derniere).groups())
    if besoin == MAJEURE:
        return f"v{majeure + 1}.0.0"
    if besoin == MINEURE:
        return f"v{majeure}.{mineure + 1}.0"
    if besoin == CORRECTIF:
        return f"v{majeure}.{mineure}.{correctif + 1}"
    return None


def git(*arguments: str) -> str:
    return subprocess.run(["git", *arguments], check=True, capture_output=True, text=True).stdout


def versions(*arguments: str) -> list[str]:
    """Les tags vX.Y.Z donnés par « git tag <arguments> », du plus récent au plus ancien."""
    tags = [tag for tag in git("tag", "--list", "v*", *arguments).split() if VERSION.match(tag)]
    return sorted(tags, key=lambda tag: tuple(int(x) for x in VERSION.match(tag).groups()), reverse=True)


def main() -> None:
    deja = versions("--points-at", "HEAD")
    if deja:  # la livraison est rejouée : le commit a déjà sa version
        print(f"version={deja[0]}\nnouvelle=false")
        return
    precedentes = versions("--merged", "HEAD")
    derniere = precedentes[0] if precedentes else None
    plage = f"{derniere}..HEAD" if derniere else "HEAD"
    messages = [m for m in git("log", "--format=%B%x00", plage).split("\x00") if m.strip()]
    version = prochaine(derniere, messages)
    print(f"version={version or ''}\nnouvelle={'true' if version else 'false'}")


if __name__ == "__main__":
    main()
