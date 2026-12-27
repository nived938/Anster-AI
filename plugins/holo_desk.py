"""
Plugin — Holo Desk: your camera picture fills the screen, and glass panels -
clock, system, weather, news, notes, what's coming up, a 3D model, pictures,
videos, any text - float in it. You move them with your hands.

    "Open the holo desk"                       the desk, with the panels you left
    "Show the weather in Tokyo on the desk"    a weather panel flies in
    "Put the news / my notes / your head up"   the same, for each kind
    "Play this video on the desk"              a video panel (a file or a link)
    "Put this recipe on the holo desk"         the assistant's own text, as a panel
    Point at a panel and say:
      "close this", "make this bigger / smaller", "bring this to the middle"
      "read this", "what is this?", "summarize this"   (a headline, a note...)
    "Save this desk as work" / "Open my work desk"
    "Close everything" / "Bring them back"     the same as the two-hand squeeze / spread
    "Put the desk over my screen"              overlay: panels over your own programs
    "Close the holo desk"

    Hands: pinch a panel's title bar to take it (inside a list, a pinch
    scrolls), open the fingers to let go; fling it - holding or letting go - and
    it flies; out of the screen it closes. Pull a held panel towards you and it
    grows. Two hands on one panel resize it. Two open hands pressed together put
    every panel away; pulled apart, they come back. Pinch and hold on empty
    space: a ring of panels opens round the hand. A quick pinch taps. The ?
    button shows all of this (and opens by itself the first time). The mouse
    does it too; Alt+Tab goes to other programs; Esc closes.

Hands: _hands.py (the camera chosen in AUDIO & CAMERA; local models). The
desk: _holo_desk_core.py - other plugins can add their own panel kinds there
(register_panel).
"""
from __future__ import annotations

# ── Embedded helper module loader (auto-generated single-file bundle) ─────────
def _install_embedded_plugins(payloads: dict[str, str], plugin_file: str, plugin_mod_name: str) -> None:
    import base64
    import importlib.abc
    import importlib.util
    import sys
    import types
    import zlib
    from pathlib import Path

    plugins_dir = str(Path(plugin_file).resolve().parent)
    pkg = sys.modules.get("plugins")
    if pkg is None:
        pkg = types.ModuleType("plugins")
        pkg.__path__ = [plugins_dir]
        pkg.__package__ = "plugins"
        sys.modules["plugins"] = pkg
    elif hasattr(pkg, "__path__") and plugins_dir not in pkg.__path__:
        pkg.__path__.append(plugins_dir)

    if "." in plugin_mod_name:
        p_name, short = plugin_mod_name.rsplit(".", 1)
        parent = sys.modules.get(p_name)
        cur_mod = sys.modules.get(plugin_mod_name)
        if parent is not None and cur_mod is not None:
            setattr(parent, short, cur_mod)

    registry = getattr(sys, "_jarvis_embedded_plugins", None)
    if registry is None:
        registry = {}
        sys._jarvis_embedded_plugins = registry
    for mod_name, b64_blob in payloads.items():
        if mod_name not in registry:
            src = zlib.decompress(base64.b64decode(b64_blob.encode("ascii"))).decode("utf-8")
            registry[mod_name] = (src, plugin_file)

    class _EmbeddedLoader(importlib.abc.Loader):
        def __init__(self, fullname: str):
            self.fullname = fullname

        def create_module(self, spec):
            return None

        def exec_module(self, module):
            src, origin = registry[self.fullname]
            module.__file__ = origin
            module.__package__ = self.fullname.rpartition(".")[0]
            if "." in self.fullname:
                p_name, c_name = self.fullname.rsplit(".", 1)
                parent = sys.modules.get(p_name)
                if parent is not None:
                    setattr(parent, c_name, module)
            code = compile(src, f"<embedded:{self.fullname}@{origin}>", "exec")
            exec(code, module.__dict__)

    class _EmbeddedFinder(importlib.abc.MetaPathFinder):
        _is_jarvis_embedded_finder = True

        def find_spec(self, fullname, path=None, target=None):
            if fullname in registry:
                return importlib.util.spec_from_loader(fullname, _EmbeddedLoader(fullname))
            return None

    if not any(getattr(f, "_is_jarvis_embedded_finder", False) for f in sys.meta_path):
        sys.meta_path.append(_EmbeddedFinder())

_EMBEDDED_PAYLOADS = {
    'plugins._hands': (
        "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"
        "4ZjeiTp3ji4y96iiY2hWWy39G0xCe53/D2SnB5c="
    ),
    'plugins._holo_desk_core': (
        "eNrcvWtvG1maJvhdv4LNRE1G2BRTlG3ZyUxll9JW2kb5lrYy3Q2VlkmJIYklimQzqAsr24NeYHYwAzS299K9s4vtxQA7jZ0B"
        "9ksDC+x8mw/9U+oXzE/Y53nfc06cE3GCopxZs1Vj2CYZce6X935pNptrvdPJaNIbZPlZ72gyy9rTReN3f/W3jflp1niGN40n"
        "eNOVn0f982zWb0yHR/OLWdY4Ho5GubzIj2ZZNm70x4O1k1E/zxvT/jjDu+PRpD9vDMeN4bzVOJ9cZoPG4aJxinKNxPXKDofa"
        "znR0cTIcp+21tWc7r568ayQ9ls1RoqX9YACN/LQ/Q0NmMP28cZLlMp6jyXg+m4zStQb+7HG8F7N8Mmvkw3nemIylBel7qN/N"
        "PFqNq9MM1VlqOhwfnTZG7LSRPMNHuz8870qDx7PJuVQ7nIwzDhczy+f9Bf7DOqCN4SiT98fD8Uk2y2W+rUY+QcONcTbEq1nj"
        "Nxfn01yaQ5/jxmJy0TiZ9Q8bYwxzepGfomH3YpTNGyeTtLGOR+iLj/Is41Lh66wxuRrruEx38/4ZvjWwrIO2vGiY2fR1Nz5F"
        "keEcYzzsz/AOxTnlL2SYXzQm02wcjH4+MQMI2hqO8+EgQ5OjYT5v2D/Y/gmWAPNM+uOFrGZL54FHp9ih8WR+ysGhUS2bmla1"
        "C7N4GAkLHfe1adQ9Hg0z2TruWj6aXOWNAeb9BUY6w2djcnzMQa81bvxjTijaPBpN8ixv2a7Z6mjRwAL3x41scMJFWaG9o8k5"
        "RnbYPzrDmtglutBFmE+u+rNB7l8ZPj7BkPMvZJv5s3/Vx6nGl/x0Nhyf4bwNsun81K7MIZZMTqvMH0dOd7HoqD/tz+aNz9Db"
        "Scaz1W0cDk+wdXiUn/dHo2xmWuo3/uJiiHHqDiZ9bP00NdOYzrI8l0PHe5o3LsYDtDCcd1HrNOsPRkN0zLOBBeuvsCzY6KJ8"
        "4xJnZYJxX8iC/+7v/84sful4DiYY3eHFfI6J2j8YY9eeXHsMLuZfyNS7so2yAXhWrP+yP3JluJy278lwPJdd99bV/BnKUjRx"
        "ZPNmt9GUMTfkV6vRnGFVzI8Vum2e85qxuNmdZgj47G4DDnnwSa8Db7JcGjy+9wS3Y5Dp1FkYWwaIYs8qgd35BMuMtcSqYPdx"
        "NfQoTnCuZv2TVmM2PDmdr/O7NiA3FBPfBnz8bUaY+83rt0+ff//81dPG3s7bp7t776TtHQMz5RZjuaSfrkJLWcSrPg9NLkBh"
        "DgDTktvaN9tL8JKjtMKkd5NGdpnNFtjfGY5tw60L4alcz9FkwrtgEAiwRedRY3qtp4ftcjV4YKQ5vD4HykoVOxhwjzYxS0AH"
        "ew/79nDpxpr9nGglAUzSmJ59twmE7XmBdS7GAPPF26NR1p8BbuBD59dIxgoqcViPztDQYTa/IsjB/Gej/nTKrdRZpXaFFPRn"
        "mYEVFsQ25lemqVmfh3x2MR6zNq7uIS7kGfdWhj7rS09ua9geN/Ldy9ev9565k3E1HANqNmbZtI/9ynnqC6QNtDDr49Ki8c5W"
        "45xIAhAr/cJNNZerZm+ZqatgzdaV2RAB92ezIVDz8WTGlXdLYOaB3ULdocKly2w0ORrOF+3GG93qMQ+GIEghNhbSIq87GpxP"
        "DI6WF/np5GLE1qWhJLueAjxie/oEitPZpH90KidCUIQ5SGdZNtXeG/kUKy5jloMgt8QsNwiC4WTsDrAABoMnxthvPJ8IGidY"
        "BLCc2kvYVnJDFmVNQZuSSIeZwime7fM+kMtkfIRZoQmDGGRpWmbyfG52Cbv4ZufV7gt7B3UswPByE1GvfzSf4B7NshNg4owE"
        "kYzF/u5JhcTs4+HFcDRfN1so5IuAMfw3agz6834jwaU4OgO1skDlc4CGrM+JcmBXgBQE6/iYAdxy5oTt955IYwKVWo1+QUwZ"
        "sM9FxH5n1/O03dgx66b0HeYOjD4YCAzhHnFa0pq7bcCN7cYTjsyRXWMcpskMh1/v6GCYn3EpjrP50Slmb0gBc9g/zU17nGe7"
        "sYsjYZaQfeeg2hTjEfuSqsCg0PhAkDDuxfAwI901N1gRRaQ5D/iz+Fmu+z7qLwQP8ZRN53p6rgC9MUhA+Vy6POTEDP07xgzb"
        "a02Q3jK5Xu/4gkvX6+GMTCczUiJYrz6PYr62Zp79Jp+M7fdzbI79PsvsN50soZl9gJusXUxRYTQ8tO2/YX1d2IXAJfP8MRBH"
        "/5AQ/PWUvfdHrvsx7uWCxPZ4uqZVhVf4i3n72/njCalnLfft68PfZEdYhG/fEDl8gy9v8ZuffLhH4ILP72Y4NO+GJ+gCn6PJ"
        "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"
        "5JBLVThnQzn54H3o6BFWDnVDFIAvmAbzD7GurMQ="
    ),
    'plugins._live_panels_core': (
        "eNrlvduSG0fSJnhfT5ENmYyZTRQE1JnQX21LkZTIGfEgFiVOW3UZ/gSQVZUqAAkhgTqIxrX/ah9gd2zGdp9ibW/2Zq9m3qSf"
        "ZL/PPSIz8oQCKfVv0yOaVAAyIzxOHh4efmy1Wlvfx9eR9yacRZP0gTdKFpH393/7z97yMvLSu3QZTb1xHF7MknQZj1IvnI3l"
        "1U0U4mPR9saL8GbmTQBj6wYPInkbXofLcOGl8TLtbG099tLLcBGNURbFFt55spAKg7k02pnfeT5rTaJwHM8uvNVsHC1S6clV"
        "FM1TATmfrC7i2dYkCccEsUim3nKBTrBCvPRCdM1Lr+LJJGh78XSeLJZoMJlN7jx0a4aXwyRcjL049c7jRbrcSubRLBp3vJNo"
        "cr49SmbLMMbvPmHNomicerNkeUng0tQUb9lP9DwcLeNkln7V9tJEera8SbbO40mUeqNw5g0jDDOZz9F6PFsmmLA7nZI0jdNl"
        "OFs+SM1Y0JNkgsFghjz8O9HJln8LNJy2vXm02JZp4Kjb3kF3O43Q1bF3CVDJ4q6NrqL1xZVdli2v9O8yCq/jKF1680UyitI0"
        "AtQ0nM4n6F6EtbjzDMRQ/o+nIadtCKhRNKtA05ppx3syiUdoVPrpYZAXi3B+iQ6ES28aLRfxqK0zEw5Tvk5v4uXosgLONGNH"
        "I33gcNHH0HZYkAVo5I0jrBCQRaC8V+wTKLPkRlubRbdL7zJZLRRLU4xv5o3DO4UReqN4efe1lJwko3DijfBxVekUsPwqVYAx"
        "ZsabJtfs0AIIwNVP0Zx3Hk4mKboP/MAqL/P5QGtVgBh/FMkYpHNtfHAXsIXRaoG9hxLA5LGgCosAIb4B8nkhVz6MgcarJVAZ"
        "8HsH3a733/+r1+viE9h2DbSXrZPGv0Zecu69mWBLLb33Ieb7Qbo1j0fLFSY00BnBqLG6aO4GKxXZTjz/8SlwchTNsJ+wPwSv"
        "MVsyJGyXaUhk3hqG/EmMlmXWxjveOwBAhzCXwC27y74miHGCBy15gcG3tJ9mF98AX3Rb//gCbWP554PreBzphpINioWYRtm2"
        "5W5NsbNlGAY2pkt26BZoSKS9WoZXkcI1wyElCz0BrWs6CqfRIhQE07nBZL+5+2F54EWzsaE0BvM44zMvuh1Fc+54L8L8zYnw"
        "ofcDJ2Ay4ZzIdOlWmgNHlu2teDbHesmOxBAW3iW+TvhJ6jjiyqCPUkO639lqgQgLlRkMzlfs02BgSBiggAyFQnC2tsyz0fJu"
        "HqX2189pMrPfsXsv7fckK7FA+8k0+xXZb8vLhRLc7AG6a7+vFpNJPOwsol9WIB/avVEymURK/Wz/xnyvb+doHFXsmzfsi5Lp"
        "O5k18/zxDGTrCSYvHE6itvda5jacaFHT6jxcEGmynkSzUTKOsgmYp6tlbGro2pkXaTx3nnZ+WD4h8TQvf3gGerBsez98D0L/"
        "LT5fD3/GaPDlTYJ145O3+M1PPnzHtQMJvvtleRJfZD20kL9bxRaw/8M3i1V6iTpPkkmCOj98m0hD/Hgp5DAlVFR5PJ9jW8l6"
        "mo6Ei+8WWAT2rEI5sn8/vCFmsTv2G2eXvyLCeRPfYpOy/4AUTizAoNjj9/H4IlpmK/eD/t7aet/2nnvHQlo63baQlk5365vv"
        "0O6x5x/wCf4/CLbePftP7/hoZwcPd3aP8GfvKNh6+uKllOz18KTHx719PH7/+O0rKb2/jyePUOVgL9h6/vqdlz092mt7jwD4"
        "5MdX+cOd7gHfBKCBj0+eDZ6+eItXHK6P3YFTdjAIgJVpMrmO/ICYgpGaj62tQbRYJIu0D4q7RDX89QFoaxydG15mICyIH3jb"
        "fwHVWfRlzrH/SMbklcv3xEIDSEKwCb1wcsOz5Em/w/3KevE5dllnBoriHR97rdmy1c/WcBFhI888HwWi2XW8SGYdzLbf0lP+"
        "KZtqBTxQWk/6LYwInYnnfutvf8PThx4/txwwra9aZhijZDrHLIx1CMMkmRTGMAdFCi9A5EHEcChP+xxLJ7qNRqslNxzHZGgc"
        "X/NUAv/T1gEKoDegSuis9xj0agIGBNMUCi+Fo+ZfT4vQ2l5re9Rqe51O5+xfvZtkNRlrcQPL8BajhJzTudtwxjwJ94JOjZMZ"
        "OjfDM/ywFBg80hIkKpvw5eIun2FDkkDBSXkyvI7TgZ2j8mJwtnznvR8EUkRJvPfMUvrKKn4b4oQxCxCOeLTo9C9XYIdOSfQ9"
        "++essBxaWAa6SjGXOHOuMJXkR8zJ6/l//7/+T+/v/9v/TuqKsx9n3OgOx05C/uYmTiNleN6SPwDBTlYXl8pOzuc8OKMlGWAw"
        "AdNoChbqK8z3eXwxmIYzYMEi6LPsnTDbOrnKIbIvqD0Gk254UMUA4aCWibtQa+Zem+wUm7TLQI51gONycBXdpVk9HSN35nLh"
        "F4pgL8v+WMUDFlqYzdEKsrrYbVjr89VkMuUZ6i9aX5x2tx+F2+ePt789+3DwEYho5rBfIKVmEWWxfCyRr6VO436MrbZzJtRN"
        "+UxOkt9re7ttb/9e5JiDpXc3qb9PutgDUQMhI9n5wvv7f/63P8J/GOlT4FLf++7Nj+auYu6Hf6A52BrMrqeTPhkcIPgr0rPs"
        "3xf6+xhXW9D5CPMjJEUe4K4cG2ZIGFkfHFDbMI1t7wpXDHuEXcxXA86uEh/LOZ2e45lDd1799OLpi8eyFGST4lTYDWL2l23t"
        "Bm5jl4mwqF5euOO9mMVLsA+gObw4j6Js619MkiHuSzI+e/DJDxJuGUiFYrKdKtlw67FEcZ8WimZVlJzchIsZCV3lPceSve0I"
        "dz2wP/2gX8tTZcXTmPdZcBXgqPwWuDycJg7FqenH/E76jwUlEw5pgdSp1NBiHf7hrPpVmDoPYHq0aNut8jS6jkfRd9HyuSDB"
        "N3cvIBC59bs4G1rzu1IHm+mT/UeUQUt6bei8j2dPv/+eS3EZAjVAh/UFYOsrUF7BQ1P+CR5VQYLPP84X2f1HOiosEUlpi8MB"
        "XV6Ay/kbwI+Tm/RvygLt7vxNBjyesEALEMEmgX3dxrM06fRaDYtXiyXFfskeYR+CdQWz1Rlc7/jNJYe4JF3Vvr1/5jeYLqyD"
        "XJrqNkQZV5QNqStR3nXuv3F0na/+aHCdxOPBvGbAdkrqsY+ThHuAATO8W0TnPiAHazBb6BjKYHVHDtLmj0nbUDCnK2ZC9Pmx"
        "IHvtUS4Uz690+EeSu1+F3L2FfCOVDnZANYOtnAOZ4NT2BixqEL9zslysRBRQwjhcN6LJOB2gi6d+C2Ba7XwaV2AksB/9lnJB"
        "lVdnGagVhyjtFebg/q6XZnvlzHVhHlY6xPUoWY9DLt6QX3mXS3b73stn7/BmgVsPrjFzkaUtITl58sT75q/eXqfrbeNONElu"
        "RNJJgQpFVWAbx5hNwBLKTKnXCKLfmJOlAqBwFCn/+BowMfdRtHzJ26vlbsnSfwWx0WqMBsixfkG5I8R7q+kQYuGKMNX0F3xr"
        "MkFJXFAE8jZu3pAn3eDaYuSxlO2mgHaOJsE5Lzj1Ig8mxUpmkLROceUf4Qgkg5zdUMyIQC7HKJY1J7Lrztb7Z4/fPX/2dvDk"
        "7bOnL3g9bjnT9t/+3+Ig7SUOMtLBMhncTBM/vZsOcYcjQyynOnAnO8kBiTy+lPAoAQG6TeKLyyWFkeklZn6RglqHOifvX77O"
        "OieFLbevEjTK6VNZD4o1U1mC7IRPuV9NQ8p2d7iwC4Oycl8Bl6I0fQApJ0n2YMa+yLd5MsGt7yaW3rmUm4BT3NdFiro6P49v"
        "fQJSsFK6LTLqOyknd0cKiy/NQFvAmuJjKWyoiZkCTrqdDfYwtTxKa3kpqgR9WuFRHu1nBSnVbSjlH+0rkUZ39GA8wm0BT2zr"
        "yrQd9kqlDqWajk0f7AZ5exMgREODBwclSAeHWT0ufGM/u+V+7pR6cNSr6fhBueMH5Y4fmI6bhj60zpOLVt/b22+LeHc1BpXm"
        "jakFKcxycpc92sGj8zBe4GtPikLYlV7xTfejXPbAc+xa3tZg7gCo5lNQn+8IvWSPY4rq+DfndH0hJm2iZzQK02WQXawF5dvm"
        "ykvt05wyaN0DfXRltaC8qKUitxZl7pO7llIl1Q1M4/FMsbM1Br4Kvq+Wo0Fyfo4790AFG2mr472lXiCmqEJgTaGAiqkCidKv"
        "KUQHGz8SVgiSFBEFWI0U5JIkFPPVEAw3BcIgwdl2zEQblu2UOdVXIx7m/Nmxw+Z+TGXSdJ1EIWJUDaL+OEat0xZRHHddfjUD"
        "Nr90gHpgkWtqewPepHlVuTNXdRaTyW6dicxtGfN08Tkr2qaS9WMgByFgiRVQy4DBA/MNzyAx1ifocUno2ZrgCFyuxoTANvGT"
        "vWxNktlF4Xkya519lLoixEDDGaC6ddJa7guAzWtYfOij/xSCs//Jzal+Z/vgV7GAocjmd6bZazwdjFpnJJmUndayZi1IakQ6"
        "OXCAWAjnEXaYgMCWKz8RFaTe2HSr1jUaNLS6iDiV0LFeroDLmGntN47Y2VgB2RcGVBMguzF5pACAc3QJFD00gBZN1cHLDdI5"
        "NKqDXjebOXl6Nb00bbdNuXG8UP1CpSx3hC1c3xDkejyXQGuyuTSPznT62Moc+zLlIk7TiYWfPbuch9m0fnSww+wWBzlOLy1u"
        "CMW55AaXDXdW27kq+ggAu5Cktu7P8rqjO5s1g5GM4nms+qIB+JZhOMSRvLwzLfL0GMxHy027XYDnwphOs4kqQ3InTgmLO29j"
        "UpulnTfhG0mhatsvY96pg3pjB/E2AVVcAMgqb01v8E0m/TNgxDMLAzOyIYzGFXK6VFqlT4KYrqYuFFmnDYCkq9kCYh9WPW99"
        "GJ8+4CI9OPv4jt/NS/xsEVU59aa42Vit1oZtgPA2NoF3xRZY+JMaWF0PYrmp5lO5uq6M3+DnR5ejMWwETxLDjQxk+pYQh/tz"
        "8h3TaUVj9Nge7nqYi/oizc7zsRHmyWVlyqPP1RoBprvNK7wcZkgJNQoGH78sqILwbjrtd3rnH9Erma/p1ExTl0/sCCjB86Vv"
        "wkq1eTfse9+EaZTdDmVMeQcASsfCfmG+rDItv0Pqg044Hivk/EI6X1Cwft46pUqD6oYz74MU+Yjtz1usj+aDzmBAvmAw4FM8"
        "+Niy7N/gF39xAbkAZMgAhPOcInR2T3WqfXcG9JFI8lHntHsWiOZFfvTcHzv2Rxhk7UxxA8ElFk0t+3p/DgrAcy1BeBqfQT/g"
        "D/mJqy4+Au/P3tJRFUCzfhH5uzn0CdT6E66agd2mBijou+v+l2PvUbey4tCLlgodVgtRper2FbBtw2AyFkkIrQhYmaxtXJvA"
        "Zmc/x/lXkLHI/MBcH4KN4FzL78JsABqnQAFhEvCbcwCK5/eoLB4v8YvA/mjqju9+fGHsJ/5QGg4avdRq1wcXq9j/ORn2M9OO"
        "01MwztCF4C9Pf+gbcoTrdQ3G4X1GUN+uZt6/AsS/UulOupnPsRjTGJSkBAMc22oCwwvhkVAat8wJ5XfFC1StEcg7AWjsOibJ"
        "UiWD2D7oVslCo0P1M0m8n13cWa4iqi0LX7VcR7sOXQ0qmGY75qLxzryqwMDwfSOsNIJKTqdvTFWc8jCR4nUrt07xHRmnLAgO"
        "Q4i2Bz71+yXBZrqaU7TTycoUhbis0RmrviqzEeqI9UxdSbMYRr6dvf9f7Aw7ddixxWpW16dasX4Rvk7OOgk8RWE85qoyaTkN"
        "W0BSQmnJYVgEdR5jEidNfeBsdBTfK6BlT3TGMazDFmMdmllBvKDsV5YwyB51KAt7lxgccDHFKcP1pWZ9hmX35QnmjZZJnSf6"
        "EKN9h2O188MqWkXj/KHCMJ3iQc1vZcDRNNNJyV1Jrdl0lDch3pkdGzQjuT0gpGuyQn+wE4Ci8vMFBdNq/KdSVjF0Tv9IZ4LS"
        "qW84et/YlAUZTf8G5kgXwsqKmFcMTf77f4XYCV/bYo8q9pS0ERJzU2U0UqHjW7WkTDgqkG8RqfRzJbhp+szQIVcEXaZ2Wjff"
        "ybLDARVVyVEVHmPPv0ygDXi3wEjQV//dYhUFlTLfJqNV+ibBGO587FHnJ7VLEF7Jk2q9x6tl8i1Ehvk8+aKgqZZ8ic5PV9MT"
        "2Pn6uztgvXZ2uqVSZlLtV5GZuL+XSeFXF+MViz81++MfbvsO//gl0MsBVpk0uLHElLPEM1SNKf1tiHy3IW92TCDimTVZHiXJ"
        "AocKFV1FKJc43fu4P0hbp2c1QokvoIuzdpqwGwrOQImGK2jwvQjsr5rglmDS2po2Rg624EJ0VtbISmHIn2fsAgXNlCp+LL1W"
        "6/Y1BXhnBPWFja9TpjgAYB82Ag2xaW7lZ3oymFnc6J1HDTpLkIcXLrprkTPX0uQLmOHH2GgX1qCUIuRZRHNIddLgIeiJSR+w"
        "qAJdpyi3XikW4PoP1LJZ0GYrH8/753/1oAPzvn37+OUz7+3jd8+8l69/enbiFJETvqS3gyJa9W83i3i5hHrRGJ5BWAgr7oXl"
        "4WiNmNl9x2kJqNJepcN61725hGkfRO/6LKaZPmmMIEakvivasmHfi/B4+qWZGkFMbSFhwd+OJ5a3BLXbVeDicaIWjjBuNJbq"
        "lUGHctWfwn0Ggn+OXVxc4EwzETOYG/GZCFVdZ3qWLldLafIkKYEz7UJTicOHO9KoEzjkFA/VY0WUbZ5v3DNoI0gy2y44iCg8"
        "2bU0hidJME4CwELALNkfZngQwyQA0lPe0LvdEv2RGT82ptOGE6qWIDV7wYm9Bte6u1tbxPAfGQckr1bzsd40tf96AHmyYb2v"
        "BMU5XLVaxfCrtCb4PU/l7HhiB8zRRMMFI23hFrMCBtnTNAbPDyXsNapcWUFFFCzvKPjP5X6VESRRl5HcuWYS5/VWI+cw66Ui"
        "BhwpBFuUv+IYvpylo8tFfC7q2mkyS/gYXCPsqMOUz4aJ6OxaJ9FFQq+MlqrotIP50xLTzNXmwHw0WnrFZQaRiiZyZEEmR1Py"
        "fKTF0q7Rh/aualdEgN/AWLV0BJdI9ylmiVTxvCJTyxkKkevpis37jnH9bduDfio1K0hwfWvLD5NRbBNoSWfHLdorXZvvcFxp"
        "laSRJON9sTW25hasOb+siLYccYthl54Ch/VUEOIH/SEPElKX7MyYC91HH0NpiBiP63YktARGbfkG5354R1ByFVAKSiqkxVNx"
        "LhJyy00rzfEc0T1sKDHNgbMrtazBNENLcxAKksRjn5MVFLFz2oCeFRintv6ZRSfrNKGPs+phOqLlUEpO7XzawU+5krb5g4+L"
        "F1QphssVhHQpCPoULOC013MKmD2IubEdaBvxH1Yb3zm/ZunaRnHGDuw64wS/ko0mP/lrdyuL1k7IjY7mMlnEv9INcfJ4fC1S"
        "h7SI5HOx4qPdDaCxbyr17Tlnsaz7nPbV3G/C0un1VcyMZDe+pWjjW7+0/yYY6OSSs3FDk2gI9dAaJX0csI+JxlOZ+NLLYgfj"
        "W2EABUNlx4MHpEtSZxTB+mlygyroXRC0verLS/syKMPkvn9aGoDPopWCMOSckP3+TuxVRUqsy1/m+PnvF5H4mL3vo3r5Ndt9"
        "K9vuOcmWLdrJn3Uez8RgNkzleK3SpY2AcJNuAojOe4KA6aiuFSXDSXmYQxC1IfF8LlIv4NBD7qMy9RWiVWvLOSZ7QLsfHyYe"
        "e7RBBWLB9OOwGzRYaGp/4JrkQ6qvhBOLK/vI++orIX/15pZsLkF/kzttcBttS4P2E/i8PTZfxk3Nmy5Y+ufbG8nwFkNPdDrw"
        "5Y6mRXUTWeg4Ox1UStXAJthaiFhov3LYwaPNL1ONwPsLPHy7DRIol7yIJU0JaD0lsqch8Rs2+W3FAuzEr2RnY9d9VUCnQrER"
        "voxIFADbpWRy9MlRPSqd07fe9rFH4DvZ42hSqLGoreFCv84L83AtSQkT7tq7InSnBiwa6mtQi0Eyti1kLGAXqdNxNgKJad+7"
        "/98X3hA6tElcsrS17RSBKqoYiqjXVh9D1vlllW13qoE/XIB6rDa1eV+XYp2beAyDOK3TuYxoreQHVRvRm5zvAVuTXEV1nA97"
        "WRLd86A6M4yPNJUpjwoMDmlVpcfwkz0GHcZOehLOT5Z3k6jzlucnfpV0jjpJ5OzoQkniLV+0zqtEfhSO0SqhItUAwqtTr9AN"
        "6S5Izk5nB+tOP8UdEg19/NCDgw5JUHWjZdv/hwINCNoWvo5JO3cC8c6YHpxtDte++w+gB86A+bOG2HG6nf1b125gZv23N2oa"
        "y7BADFfrkACKQytZMfyq1dd0O/QBZeCD66jI2jYtpzsa0bl+8107E7RR5CRGjgrRWrns7pM1wOFSftULgjpkqQdtSHZQ2oMc"
        "mL9YM+cWQlDk8LQ2pzwj9osOfEaE7wR7kcCUPsh8iLN3RLNuXsCZfhBTM/nOfIvoxRo85k6dVjMWXUBqEi0yr3wVk34tm4+T"
        "RWZdBXB0WaVfP6NYJDcF5j0TsHXo0I9TyV+oCK1CMhYdEw8j9XPZXvnefRFR3gDhyz+r5DoTL9+eq6wiNzY1hM79OCvaNFMD"
        "LnNjqDAOlPcGCy0pxqPnlanFZaNYb9t7T05aTiT7LoOwDc9s+9KRh8MISoUbdhcbEYPioNPRtmWnLGeAoVa6ZFHXny87t9Jo"
        "cssW2VU8utNHd/KoInyh4Op/BjVGJsyhaNysbQ1tKwrX7bTKLNCwWgRk6U9xGuMU9YPMfK+mfo0wfr0I3sjOaApffgXDL/pn"
        "uERewm4gpEZ00zSUuv5q2JS8i96fRNbbrwpbNlUwOIqJbtPwNhQPZsVUDlgCYBRyXIlQ78+pmF3zcDOBHzg6BO6Q2CHUecq7"
        "LMIIJbUliOFMpKAiGGHYlxFJayoBASCLnkJK7dFwlMRWgodIwBlarkWzTgGUSkQ7vN1NopNL6MT3uvZuDi+jGSzGBrJi1YWV"
        "x+7KFso3LW5Fm27UvAiQgQUfRxOItI2uurrox7Lo+XMHQxouJzLtRbVALe4mdX5n5lwauyu6kWLfKPV1PhTjrWbfmS0OCofn"
        "vHGqjLRE0DMzbPIdRAX5c7GahBDMinNscuw9lPL5B7T4z3/2drfqJqhEPh4aem8nfrtUgDKW/JaRzENYzhdozl+OC+Ifu6Uh"
        "6l4+hmdnPFxhn4BHVN1o9qjz/vHgtUB7k22PgHtdm6jZ7mn0yQDbBlqBe1+aLv8GpFuPUC4yFY+qyyS5Us1OuhqK0hpk4H/k"
        "owiOEJOozJmobgHay4plRotSfEdrLmx/3VUvtwKc8R6XqyhKbDyjGzjniUSusHoOl11dV82eTA17r1J4LVHLS2eLCnJOortM"
        "vX9qriM/pcwED2ovVq7Asqhdq9B7HlfHjafteGlYWFzs2jn1Y6VtV+Ef1GyuzBQApeuUMBm9Lclnfwdx6u8lTRU4oFd0QPKr"
        "tD+jSxVhtEiY32YKSTqr8BqI2+M331XKOpIfFdoYRTtMPeiQOlBNTlkSfw/PrqBFqD0hE6RlK8NTWXFFHJldAcW6osbojzRj"
        "ThohyFCnZFMrHhaqFNCwdjV+7iS6etcU18XM0KPOGb7+7lkv6bUNAnCZ2dFXfzoum4A0cB/2PYWd/F5fDFjzBD4usD2nHZ58"
        "O6FrYUduUEA2eszr87wPcgcolX8MO/obfVCcwptQNIS7u9lZPhiu0ju6WpnbhKuELw/aORpjy0HLuU6w/bWsmcNzs/BncWLn"
        "LeWo1d5fCFRu8F+2uay1t7TS8px9k9HbEFWF06ooJbHX64w1+tNxkb8QH++MvDnWLP8CvuNIIjuKAEhCYNLQy+lF/jA7mSoy"
        "mpOMqeirWKZslGGMmrMopGoBAlMNGte6cppizKl8Jkp0I+uKUbjlvflkDaBVhDpyiZIso+0VFG45cl5YnWY2g8aSiAtQ2XD3"
        "aAgLgpFmXWFRRvI7qQ3raPi/h4pwA3r/y30E/5d7KH6GO/4v8w30U3YZ28UFPVbtkEts3V2HYjXYWuVAaxibC05zMXZhJmyl"
        "dKxLfeNz+QIZcdvTZ4f7ebcvhDZT4ft4qad5k9wZob6Chno9U6+AB86ZX9DAMGoi5b4qir4Igk+Uf3cPRdjtmvxgB93mXkVd"
        "tZZ5T1FyTzSv/RoGoyCYvlU1qfPzeQn+XQX+80+Ajyp3Dvz3/JnD/x57FAt5QNvUvUKrvjGswUd6txOokgaSI/zX4xzguv0e"
        "lFmfbNtHU675tim07ZYyj42JabnfoBPOtpXIkc6MUBOITgCDvi/TDBIY6vXeJYUKmxQj0FvCrJZXzkE1b+CaJuF0OA4FyjH/"
        "9C2nyH7yQeDiyV5zUNAaHdvJLysYOlDJ5uxEw7DV3ATXXv/k9tnmXdkSJr2Plg2DxUWS1gDo7FFbq0FCJybXlpWmZUJmjgbl"
        "2x7eMJioqhKPi0SRZ8tqWHPnz5qCnLzXO5C+FVoQwzGj7ENQ0k/dkXuiftpZr/s5lFio7i4jTtqn68iGlNk/RAvcIft6bciU"
        "ToFjmPn9i5+eQckMCUv2EE6lsysVEXOCuHHJzUDFGXhfQpVN6UmuRqsZuKNDfJXga5NCDX6IShdgpQHw0m5VmfYMQS7maT4r"
        "vd3drgRtxergv3uBH3Q/CzZDK/b2GjCwt7t3oCFlW5zAViNqKOZZAz5aDLiTLxKI/ICTk0nWr7fHFZS1k//zSuYWYu81VKtp"
        "2OtWqauqeUVfF8Q34fHzKwKOph2rYz3m47wyDdkYOLdQnsPYWktk+tDfVDG4t3cEQx4Eo8lRuLffxbI94om0dZ/5Qx1EqV6E"
        "KI0QIuOZSjxN2eo6row4yeXuJR66so9oE3l2wefAWL1kWjFEhE1SjVBSR4wLpuxNIpJ116nd3Y0vU2UFRrMS41NE3jLwiqwb"
        "VkHFmayVIq3z1iitzBtGxvjkpZkvP31JbH/my89crmbFUFH4sKDDQGoEmSKFCO4TQ8yXDeIHGi2TLz62273ZHk1ac3Ry9fZv"
        "USGSZgMMlcMWrEurEfI+C6sEdgGrMjmryd9xY0KI/3NJVxf25l7if0a3jLUs1FiCPIhhtJwMK+V8jlt6ioD+R+NjY8otUp3j"
        "JuOXkZjG5HEAchYjX66bsdU59eSqsoBCyTkzh8ltfuqMaC3Gvt7pJxlX+1G+j0s3eQ+XLhaX+GKx5o6lE0F7FoCF/U1Qqlq8"
        "XDFIu7WN2t8vtC0H085RsA6AvWVJ/W5QI5m9h2Epm4yZG9iiVgBb5ibKQ60Z8+bmaJvxlb0jHoJY9EZWByvuhoYkdkgICzE5"
        "p1haEAmB+al6xAd6XGA26Tk4d3zSWhqth4GrpuHPySL7Ec/Mj4+F+5kTy+KgfA0MBVVx5SHSQAjhx2wdyPioW5zvBTG5h9KM"
        "GNETtIZ+c0f5VTCp+w6T6jJxVgDATmvZf5E50JBXZgB1QMxwyrjGqTi9OLNGTprtgfvoIbrI2BUiR0pSP5RQ64XHENLw8b1M"
        "kOx0gdirh9grQizdwiFZGeklmIPOdwM8qgKNKSqDbhZi7AeNrJpvpqW58g5rBxXzgGzm7rOLHBUvSVXGMPUzWAUSJYFNyPiW"
        "WDmwxVj/baJ8EdmhRoed4J8l+cS9V2p7kX68GHFDgfvsStW2NBBYS1aqNmquzt9CuCYX5wydY0HlbaHW28DYT9z1u2Xxzn30"
        "KOb/DXcbLYVuHOXHU93NmidJfsUxN5xRq3jbqb111zX3UODtqsWsORyrdyo5xw7sKRYUXaXKbX/CNd/pBDqw13zd7+p1f02b"
        "GScgaaruMX2V+YUgdZJkevLLOPsqgzufLnNj6fI+VPcqx1WX3szWTxdeAuGi+eU4WaYDcWm1vmLdGh6Dwadm9N+S+JIMjk4P"
        "4tDom0aLJAW7Fi++NkOxGdpglyp5JhYS6jOUcuBzXdUD9yFdE7RiYbFmIMs7dcGY8x0zuzBszWUMVJ3AGKwXbTtbd656xxpT"
        "2YUj9Y+BR/6MW66ZEC86w2S5TKZim7NwdQH+tTTNgxL9MaGasKgktxEiCDOAW2THd+YOUBbmtzIjjkhHPWSKvjg3ZoJ2he1z"
        "bEdnKuWu3lzQ92Gx7+znaX92Vn9vGTZoSqlU3KPQRTmIrearvSuzwooh6pWxCh3eqI2qM/nwBjvCGxipDxly1BmuYGeDFNa1"
        "n7agSifkXAKQzcs6YkK1stf5sthaWSa76Cys7qq2GakjVzKo7ih4dS5lopAoZmfyc2tukf87MBu0EPm5XkCEosqhnhX+RLld"
        "rRIiEypzoC57OYvKC8Nl7p41rMBpr19iCQiibhXWHsvSECvZE2LXRXdG/ctpX3UXFNQWM5dQrnXjWL9vq3uX52Yja2OPbt0U"
        "EHfz9rBX3rSVcyzfQ9l3NammuA8niSFGjC5Xd7z1Du15voYrrTn56KRUPG7NwVQ8cWGoY++imFi65x0F908/qzXZgtaNu0Ay"
        "di03odNYM+T9yonuSmiLBhqXjog2O1G29QKi2xW/dgvkFlRLfmfHxkNepwq+uptYocSFa5pTztBL2xs5i5wDzhxuZQ94a4aq"
        "hkhSBsLy8qV2KUIyztzWWs8l5QB7PTJHvaIP0dMwvSRtq70vFwS76hDgTmTP1Xzkr2vI6+cfoEIdHnXXXufnvCJQD7SzDlLN"
        "dq6CYWK6YplleCEu2e7W5F32vOUxor/3IcNejVdqHOpNqNKg6u1e9GmvZWFLPWj0CUffBIH3iuVvDfbkR6vcpKxDxzI7uheZ"
        "Z8nyptzoXQbELjfZ7swFZL80TQU51RLcOqJ5Ayoo+16wdZ9bnTp6BetWL7tW6fHY4cVmZ3e/dkHF7y0aC+8il7/qqhaIE8p0"
        "GC5AAkMJEhee3PEJprrxvrGOIDdfQ/5Q8dFOKrmj/0hR0fKoSG/evn7y7OQEWt2Td96LE+/ts8dPmUDl8avXTBxi329pQB5N"
        "bWrSXmvwowepG4eI+QmujHGZSagE+7RUEjrExskF4XyiGwvQ5n2G/zNMkZCJcsXE0otkqSJbkwcFPmbMnQvs3kZ4I8T3YTSt"
        "Tjlmk4H5CZGbmJXFJBS+CSdXqr/8X3dxAyl3D2dtbKIgZS1K9hYYMCzGNslJIUASLeeQpzKNEN8BV6MiSKa3krBayc2sMoGS"
        "5pvZumXQKMgEA55UAHuLHMIdA+zFUkMbS34G7z+cvH6lHLTJZnlOH1XYKBZTbJuoVDvwZNVU1PQOMgARfEBzbmpa8uJwxTXJ"
        "B8eVvVNzQZtdWbJNc+KZ5zwaB52tAdFncPLk7Ys3TD6z4G3eSQxMg5tUva7aNm2uBsMwzAvzecKZ9JqBk7/2ZqM5sxVpwQ5+"
        "DCRrgy+5GHtbmMBriWf2tQlMI/HPFBdNnTmSS0W3GE5qw+z1t2rt0b9GRJUbtUNGu7dOLDW5fcQSsTsHWsjlRlliLMGCSq5p"
        "ZNri2Spao5xk9owsRgugyND0CQ4fCIlChLLkCztfnTe6rFK4ZK1LucscXlpRSp+uGo5Yc8OiDL9w0CKgn8vUch5SPpvG8kwT"
        "SUHTeZ6sUQuXBiwdn+O4lh5L5MOvq9NgvL+kNyY9m83voyl9bMLb8SRLf013Ev4u52GrznGylPxiHclw+pDfFJys6yk6JhEo"
        "UExtxr/2jAMB0SlbBvRacK9gPC7MVaq5tIlBf5GfwNVSl6RmZsjPpigFYlFca0WeJKa/pjKZcGpRvhJ8d0S+QEirNvjQmjOU"
        "hCfTWs5pgkxgfTZKlcqQOTFi5O9NRbKyd7R/ePDRZE2SNObH6muIsX7tmQ2EaSljOuWAvoYBqeC5CceOWvcv/lY2ENiWSxCi"
        "Y9+YnEHGuThlh88kC5D2zmSczEr4KMLxZTlNsjpk9FV57oiOC/tLY8CT7HTGq+k89dmP0/4+L7bnE3B1TsVmtM7z7Qm1YKYk"
        "OFCotYzT5x1evCVMqIlAOjgJmcwxD9BvjlLmALpJTLS/1JycBUtseij19XRBHoVJqnESbWw/ZfMkm7uTG15CVCaz7IChTygP"
        "OFp683hzDgPNSd/b3vEIWaCZg7vN3iDCynSVMvcuj8ZLBDiThhaS1pdmtGuCoQYlsw7hDdygzd/jQdlkbyyZWhviV4Lzd+Jv"
        "lmMHyOMPOD0l7bt/CgQ5E2WkqAEgOT7GRVrQ+krpykiS5iEZxZQfmkKP+oor+cTESV6leSv4WJYiSTiV5ujT2lld08YOc7s1"
        "ROHMxQncYRCx+yQiJl1QW87fsvEWFjRdDy0DVjw5uHFWTKo6jJY38A0WRCkFPk0lpooTV70BekqGSmI0kukK0yua7UfeAPbf"
        "s8CN9EI38WbPb/EFthMNX8uBtinM4+zOX/JRONFM6RIMM3PcMXMerFUFuGvYtJRmTHZfMoImxNzhYhLT45rpBskEcy/EC26x"
        "2qXnoueQTUhtjY5xrCZIEjYbD9Jjnz1pgxaRjB8j/dF4W/d7i6k/cPjOlD41C9rubWkgSNLcnrwuNXdWELtWJroUzSgLAJAT"
        "BBtQvS1T3S/PdJ0jYc7fmbRkfn54rCnQlixm81VJdziLlvTs7+acI54M4kSZR5wYcpuui2tA5JN442LYX78/Q+arAzurtP9G"
        "KGc/SwYZLoVaO2bLQgFzBQeJTR2103NA9oG7BTbJSHyurXyJ476GB80adjhpdmKwSpEf3VfWaDBeyOaqt+FicRvC8wr8xXjV"
        "MctgqOeAKSz1hSSzJOexsyd+5x8rECs8ff2a5/wdrP6aKzTggP13Pc2r4q65XIWTgTK2NTZvFLPlOa2rr6XjF2KcUM2Ktd2r"
        "iTYAxIO0c9n7ZFQsesYKJ7kjgCAo69YU45kPppbtIT0rHO4HcAal7pGbwXlCXvOI0WmXXKTooAJpNS/BSXk5K8BJZRffA8fZ"
        "hHYSquH8FtEvxZXlk7pZKCTUc/8VmF9BFUntt5D80Tzm+0CBDFsbUtOF0wHPQy0rJ6ODwAoHpqMgzVpCvhaK1MO9kK4Ra2LJ"
        "lc5YA8ZWSDFXOY6+rJ7yHX3MfxO0y1+ZNhATZLN2qOpUDJpkJnPI9RBmJPeAQY164SbblCtvNTd50orBJ0xduBwuB/qwjWkg"
        "HajCqW7/xnzZwxwVgGG4LqTw2qJY5a7BPLVZvSw4c9pidaZLHDNZ5OriAkvMq98wp174ymvnwLze+ryU2hIIwKtLBJ9xwfUV"
        "M/4XvRo3jVGPENL16mEkp6/w52SGQdU8sfRsC20Ssdev0SJpnCPhjI01gm+5Y95BafSlTHK+e+ShsswkSBfcct1gQ+s0z7ds"
        "Nj/klm0fdIN1kTML3P7p1VkHEnNeiE+vyenvPwq21tfQ26O9Rhfu1w0VOO6sgjP8++pduA3V7vruvTBkSjIgdVN1LwSSlBwC"
        "ft1bBXQnq7Ca/7aMNqleeusy2ggeP4TPUEnja3kunJ8lNlLZ109kJnE7fVe+GDM+fWpjWKdT5sHRsOxZMb21OMLL4Ouch8M0"
        "2cRPEt9eWX1etSl7RX7vFyp9NTBx9VE+DntTk4zzgpWLdRCRSXIDUMS81ORP4SoVn+xzSq9Nnm8rWqZbtli5m4TkBQspR7bK"
        "pRnwS/klDNXMMCtv7vJHIzCg47LAqy5uEyZzDl51XCdfRJpC4DkyZ/FceMbsfD6c8EdX4DQlFTsM3qZMc5pL4w0JC+3kkWy2"
        "yjgoTjWQDOPbaLWklVu5U3hjJYj0IDbJuefSyg3rtWp6G0oaJ7w87W/zUCyWZ7I980Qe1BwO7BeBoANq2jJZonkVN5v4CChU"
        "VMBOwguys93b7lFX/olYTc+99y9ePX39/sRQC5fQI5078lgMXr0eaJmi4M0sXb7QiADBMDeVLp+iO+A0tqkMdLFdYvj4JQFz"
        "QPYgqElumS7HSIZw7Db34s0zwoBn58J9/vTZT69+/P57eRXP6t5U+X3sLlIamahj+duWGPTC4YOuzJB/FZvlGOmTz7ePSGkk"
        "C+QxUgxrSmgn81jmchExskmNhUhGfYLNGRWZ7g5VHjW1PpNjaLrKs+OVG/s2nwqRdS/ulVh89oQXBRGT3Ui/dfFqr5Frbp5V"
        "aehGU2V0KkKWOrxWpWpzVVt4E47JFQxSvwT4n7kEFb3BZpPwG/yZMkWgULqNApCQ3Mrmdq+bkp5K1nKeEAfrw/j/u6LwF4h0"
        "OJlQOtzXJPdMPWuljehlvIwmd7+DrMPgkwq4KGMUoVbw+cx3Axp9KtuTSdfrGJ+cyIiSIGdxdAAOd5OZYZfYnCyLGNkdcjQV"
        "dqde8dvJKSHV/y9E4f/+7Yt37569ggHAf3wGi4AXJ0WFpKvwL+UcElU13e5k/aD5hbw3zbX+Q9AVLyxCsziQmQF8ogFAAVrB"
        "GEDkzWJo0PHeg7+KRG/F/XGRKNcleg9VjE+56cYliluX/smyeefnBQsCUcdHM7JfbHcYqRVAISOSBSp2BeToMsV7cdioj3CX"
        "xcRPBGwmqW7+srRNmaBdBq6KIUMasBaYgvACRoLOsj958yMEgw7/y2aZKPpCjgTNUaaNYA5Ympwb4nLORqqVoo4y37gYWjvj"
        "T2VoKgXlkKHUzG6hd0i6J6qshWaJgZWBSt1kkLnA9VIQR2WmHRenc2HuehMAlzC0RZ9JG6loJtqXNgSsba+YJpMH4qxt1Zy5"
        "GXtRINKvOxUqRHijoyKjM5X4p1iYI17sD2sIt6tq7HZ3gsrNv4JCRNt4Vm7E2iV4uWo31+9sbXQmSvhYZu4kN1jE9q61ocB5"
        "dm5lmqUTpZaOE+UsHReWJtO71/ElUrrxkKuFZ9X8NTYT9YcFa62znHCtJ1hUDSjqD9elLeSYVdSWVEsLlqw3ttjsNHZmsUb5"
        "fu/6NmaaFdlTZXFFAi1+c93uwZqTlRhWjza/p/VH46jWB5xUEW6tlUiJ/kbXrsVIOKmJM2jMRzIVbz0u15iTfIJJSYNZCQbx"
        "GYYlv5dxiYq/dz6WPDUcC5IcNask1TElIYn5HLx2LVqy6a/q3I1tTyEbGGv2qzOSWalUjFTqzE3qgyQ0AWq2ZWmCbfMfGLsV"
        "R58+Q841UqpSOF7qFduiXXTwZx0zbFr48Oc/Z7Lotkl046wgeWycpLS0kIfXQUF0nMkSO+DzpyB2HzMrGLW61Wy88tfgwctn"
        "796+eHLCbbXGKCPYJOnu8X35dZ2yZecglVbyhmqsdcomHeRQZsbIhPGgM1sSeWtG8bGmzkCUUI2mIFmIgmPdYiVrgpDKkJbh"
        "plpVww+wHBPnuhDnV4SasjxUXJXzptGQ3Smq6vnvDUJpUAvEEGoYG/CrNdAIky0be3DjaMul3iRzk/+8Lj61E3sSci5Lm7PK"
        "dvPkay1az7HK2o3Wq+2K6428FPKlJVP3lcfot4x1+dPcurxVFW2dtz5YCJ1ZwpjgH40HR/ZYzyC+yJ8tgCthmpdu1QDWTnsf"
        "aPGGwcBvahe5u4KPl9mjL+UJ3zCmQndn/HFqGldmc7k4l4PywZfP+1++7H958iD42Ao+I+K2hqFRhDFyWBqP9VtBbSD3bB+g"
        "0ul+vyYKcNNukGRb5aZQuL4lhcJG9pxGamFw11SACCctNsqmozXuHHZr2izINmhT/vxY4Ih8F18aIHDDFq1D3AhQGTDnOvIJ"
        "oh8JxroJW+ywxvcxxvXdbxmTIXIWiw5uWgPzwN9Uaai3QbmMWi10hqctwdOWMZ/AyQbhO5+jKREhR0Y3HXxiY6BWK9Nl/e4H"
        "Hz9TRFYzJRn4FkOyjlsff78A+UxpH+ec6BpqpyTYpswqMG+Vs604MrJS0r6vxPJKruHdunAYPAShr+XZCjZzkUDS4BfegHng"
        "4Ip1s66ZL4AeDtNiRTC414FG7tgqWwkZGq6WINK507NqPgqSgmNrLyKsd5YA0Tm8AxbiC/3Vv7ejsFRkZ0M6p2sH92VSQ+M0"
        "/2s8rzTS1q4HQTmxexG+EwdkJvqj04xvgtAGHzhbxqcPYCTy4Kzf2Tn/6H33/FfxBjQzQvORIPMJrNkSVuHfQtZ0A09qPrDm"
        "MQ94IvY7PcD+ynNfyj3EefvdN61iKAPbBfQ3KAhRJAg23ExKPCmHmCUFswzhdzLM1qufXjx98bjlJgkrFrfWvE9fnPzHwjgy"
        "Q7VCVz0xXXPA2ZgTArZ4s0HwA/8qDz2yGgZFGZJWKRnF0ynxsMsYRHsSZhIBix5KbAVey4rjZkDNnf3Cs3Isx0IYLvxPz+Hd"
        "vX3nl4TiMune7Pcj+gie6zH84epjq2a/SlAyE+YEACUKWWm7mnFjRgsv+p3u+ccvWxoQZavxcNCgZb6YshSO/sDGMHOCMRaC"
        "vUmkEIlV2c8EjMbfKWMfNHVzmxglEk4hB2sjsfHf97nDKINp7tNw/FCm9LDbFCvzeyfLBdfWjV4hFrPhUBV2xqjGsi2cOAjb"
        "371++1eyXR8Kc2Aj1GJpaGWjhIl7+/XbZyetsjxyMyfeclCk5cJ1jzU+6fuHe+16z14Owfqm75ac8MtYKenJhfX6gD9l/Epm"
        "WcheJbz4KHM2KMNku5U4cb8tfoITuHjftKLOGs0Bo1zPXQ5rn7Fxmx136We8/2i3bcQlDSFebT/cPkhAgfpYRAa3YCuzLEYJ"
        "aDzJLJKVTms6jxzLnhESWEC5Nk7GkoTKjRXIuqfbvTOTAte4k3fr4gdmk6LhjJgG1ISoZVKxgwP7Z2eXZIjAJGKJvBVfaiMi"
        "gW8EaMu1oSdrJl1qPuKfFkhq2loXtGENmMODDAwYq9ZGoR/c+G5Vyc9GXEg55XKB4/hTM8dRJ18gI2CcXvJqW/fVyBkycibC"
        "hG3Mp5xVzYEo56gRyk5sXsq8Z+1K6DRHqeskX88q4IwkoGodCV3kA62Y5kzaYgwLGiXbOtUqkk9+Z1+qSJumCrYoQ2LUmRLU"
        "h2uqLFuD8QPDvBIb4utpMvbjdsNYPMk7LScJdvkVeYQh094f1Re94z32YI9l/YUEN+QghswkvFjIcBqiKW1ORTdKbMsA0UEQ"
        "bBi6iZHrh2SMTXCm4WVDVa7SkNmSr9eEhiqSqiaidE/4pKw/8r2ham0IpWCDwk4opd5ON7h3kmuCJm02ozXRrhpJHmNE2rhZ"
        "qCyR9Gj5FdfH+tmtCXxT5c80gJth0GDsf5Msrojr6uHQdlTfv18cXf57m/MzRzsZ+9Zbz769bYgxeCRR1I927g3XXkU13unN"
        "lezv/+X/82Cd96p48QChMHcOXsxeDr/ikZWdymqyG9Tfyf7+X/4f78c3BXCr+TpgdF6sB0Vzv5Yutzmf1CEAI/77v/0frKXa"
        "lbqrm1jSB80SJ5mC/A72zeN377I7Kes+MLeEDw+8hw9yuA+M3f0DczN98IB5maQXTrR5kvqDfaqx5MxkU7X3smtughKllsLF"
        "vpLUYrWB/AwdO7ppZhAYt2UHGHHVGAhrPYPB+gxZc90QHnO3uy7xhI39VD1cLm1wJglueAqjmD51SN262F+lIIckAP7oRmJQ"
        "8dj4mbTgEUPC7fE4PCLdFeeWy1h5gp+FYyvOqm3yrNpaTbKTcjQ3d+V+aQzqVpfe5JeG0Gafm82k1zkyM6/hs7fWkIZDIkLr"
        "3es3NkDKsxMVn2sGdA5mDE1HPGlgRw/K2KKWZ2Z/UeFW5hMNZkNeW5h8FBUf9uJ0MVbS4d6RQerdnYpgwRJKigUYuRVXlgPe"
        "eXe76692crMTgfiH+eL0ASTFD85qBAiiYj0VPfJZdsO3kurKZY9taH6uf+Rtj93S6153o+vegvltvL01G/pof0cz9jDWF8cr"
        "uvKz0/7Owdn62ExrbnoIoOlk9eg96moTBzx/uw0hxT45iFk9/7Yf1EevkrBV4aLOgGFuldiVewA9XtZpJEodUt6Ntf4sXEiW"
        "eaZxqRzeB53LIovxu4mDya95YDtJoCn+TGxCuUlTyIbaC9bdMve73Xy1cZY9wDH5wBlq7vt5/uADnolI8csHH6nPw1aZDs2p"
        "5738prVGMFamFEeVK+e6mMWbaYSM/qGokKgE0aRwv/XmxVMjnLJgP7bKa83ahnAZFU+wfu0F+kOCNzpHQjh9YGqDomR+9/Ja"
        "zQ9NIfnBIm5N1aOQFBWNpSaF3hltS7BxhxrAVonAI+IEgTSyBvlG+yNHXXsPTRx8nf5IodYG71++zvyV4bTpt55Af89d3EpX"
        "Mwp4e3z4EmYC8CUbld7t8N0b6KLlXbIak1GEDxUfWL3NLsu8xiE6gp1XS7M7rcasvbfPV98mtK9oneODz4747C3NA87dFwJq"
        "X/ryvdzgEAPg118nkdrixNKbfWnqac0Laeg5Mvzc1dRT0AfSF6hXfqUmqw764T0lBM6B00V57kA4kP69LT91OleqoRCLPasA"
        "PVz3WiAcOn1KVXjYkk9mHJM+nZSfOn0q1VCIh7YWo8LDM9CtfCRodHJJI8nU7epRr/6FgDwSXPopTiZ0Fk9rau9nbTpvs0YP"
        "1ryVBh5J/XeXZKEWFECL/lC/AMCjg/JrXNDAIbuFFM6jDQrmNmWGplSNyv5hdmLiV9YYo+h81PhqHN4Von9ozqTV4jpqDhKE"
        "rR6DKjTbjplsy0Zi6NWHKRHXDVjG5nl9KcO9wNgcRxyTNRwq0FSube9AJMqp3N0yhVRiPc37ojam3YYKtMGAWwjDF8+yPOWI"
        "RHEeLUeXn2FNxod+cZ7k3rSplRkGMKCRozW0yBcWLJ5ZxybjMylsz/tR211h84pPuw3LqQv5SbZ32ayXbe82spXLa5M5dj2r"
        "dfabKstYRGxt10ueOLdjQvk5GW7ksTXIpgYgb3TnDnC19eW5smmI3QXdlayj81TuVm1aK1RvBIOLVezbgO55H52KYrxRfShu"
        "G0VcOacI7HwU/DbHdzM0z8x62Q+syb8T09jgxZmvl9g2OZa+xgxqNdLwG5U9IgUupmL+5EbueGhMdwwCG3nhcjSAtxP3hYk2"
        "1jI2PfeZVhpviNrZbxcCTy+ii1iUwHze+RmSKMihsvTCfhlCOMbNrdeyPLTzRmTKRBWJGHhbMZRGSGxzOIiKnV35WG+HqV0y"
        "dwqZ4KodZOh9Ofa+HHpeZhFpM1DrigSZ+eZ7OGcjdu4AXtpPX7z73cwmQVvqbRmV6FhbxD3aIhbz45Hyi4MdqSpMLLx/ltx4"
        "7HidERwCGY5l5vI0ealrD4fvZMb6ckBYy7a6fHjklAdGfUSZiEpnSvmoiqQOnLnJGL2oejFos79JirUu3fitprgWvV5NzWIm"
        "PIhRfpBfSIBEyRHlezvUjBzWCcDK2qr6qvWis020VvUJptwBNY5rmgi5KIiR60vRw6ipiba3qHGBkrSd90BGoVrAkv3J5H+X"
        "BIh5Dnj9erSff1s/bzrZO5Qq71DMh/zGjXMovZTRwsRquQhpvuGjjzUVSu7pql5XFxlJz9xdl0zjqC5GRl2+PchXHxJuTYdX"
        "E0mc2hMjt+6Rm3dOu8D8XfGmgvzwGDYJAvNY/vbdtBC1IrXyWvWwPOWceHc170xivPaGQDkwHWsj7EoRm3uvvo2TH19pYKUd"
        "m4OTaOVqJz6DZvQ6JXuLEsU4ECW1NF3JcFGjzZaCv2OOzI1SZBaH0zCuonAZ/fwk0EIpCjRfzokGqi+WWSWsxoYPxNiSX7vF"
        "cHh1SrGgUoIEp6DeB31hclNNsHon+6mnP3qQ3Ou3ruQjLKca5bb2x+j8mL1fqFelv62pUin2F10h0Us9CbcluGC3c2geHUgp"
        "gV4Xmms4SYb301CWaiKi49t8VOM7GUFbjVcW9jNo0i3KXK1wYwcNZBv35fawBz5zpQe6w/bsDjsKmjN+3JNrtUSdRbe4tYnR"
        "iebN7eaUAvO+bo/miTOdocCMaV/ODD04uFR7wf37N4PwD97CzpQU+FswcWKuSFlnia0Fj5UxdnrE7gclLx1b2whD6wBgSlNz"
        "JpsMleanhbpX4jZ0n4s5tRbomSyP5te+rXjQ1BuVvfZrobrjOWwcD8WxzfWznu3UdKXgtqGH+G7NjuVtIRsVGcV9Y2jGLDaV"
        "0gx+USFwyI7DOiRyZmp27snLCnyjwts51MRrmDY0NQlPRRHLjKfrMrk6aUqzaTlEt9BjpeTO+4fV9+tMN5mfzJ0lTFKZ1c8W"
        "TOSn/VqDhp/buha5vp50d6+t/r6ySxvsHMQ60c71AXrxs2LubsDIvp1uo9mgjPVK1mWbYNYskMUFGexDt/De/hpP/jJXdnvM"
        "g/H4rl+3NLfFlcgXqnukNM9g8yZ+Wfm1rIhDvbKwprCfRET9D1ye7ucuz8PyptohnHxLdQ8+YcX2/wFWnnoZplxhRxgPvyco"
        "Faw382zgqvJVt9/WLprI+WuDUMhkfYkMC7DT/RdJYN6wRkVTJ4cGdPfbOoMZLu4XiYVDY81Mm3NjPZKua8oBUddSr9zUwU6N"
        "PdWn2lRtble1gW3VZjk0jVWV4UgoMjiyfNau3bBHQbDB+ZaftYUoWZnQ+PYewVDmKFkfFZRaQrE6IjqZdMMSrwk5Lkz2DSxJ"
        "dEmMlLhNiGLGqE84KoohNw3WmtgVfssqCDO1nqqsauR2JWXAmou7iofVdcw2+CdL29To5KBbCqiWeRQ4qpF/MZDWdcbabZ6C"
        "gRgnUzLX9Dsn6/mefHnx6fbztve8+lhkIgzh6mBlqkFYioS5JqtrSe9V8Xqe1cUqmjPCCW9ih1RB4dcOvSDGy7qC3bPClU2r"
        "fgUXOTH/71brVfmDQpNwGtmkzW36860pySAoAvIv3vN+PYy2KXHs1SyO+AR1a5boqFuMXlA3h5ueFCKnl3vwr/et1boD5RHn"
        "4dfgU+WEzFmGetmXdSxchf3M2Qe5I/V4vDfkGE39U7msfWvu/CTopmWxljySxtdPxlnw+zlzn2fhrM5H5UQp56O1yU6gXqZK"
        "CX2UXLTnIxjsacB4BrHhzzF063f2x2WyWvDXViFhfNvsWo/WLKJ8AQxVwlh6jDCsGiWDHovIN+QYojjetGIioRF6MggImTYW"
        "A+he2evZofVz7YK6iFedDkha/omthIoKfSo9svGKOHhXTD/5BwM1yo1jnUyqMGVxNFbWauYaCDV4N+zxIrtDe0bqviRBMFYD"
        "BnjRdE4+eLWIBjvTB2fBx//2f7carNWV1DSaqxfb42G+R1tjwSbr3tpkB3/UaC+3aVOHRxzaecTEt0yY6LmjxPkmVh0DZ7h1"
        "Y3XdPMRWu4p2xsa7r8tivI0zL2Tq5f598Ca25AFN5mwAN+xp65X4ydOFpSV/TvSv/HnPv/Ln1XsYLpMy+87WBloNxjEShVDl"
        "Peh1p1YZzKNmR5zWcWzu885zlFOMFcNCoCNGo3wNg5pxdDsAC4iGTknYePgdBm6WaNpp1mSrMfOr3jTPf3wJZ/93f1VXEtvL"
        "B4iHA1OR62hwuQKKxMs7oi4JEb1GG/l1v8XI2a3iDlCAMmyE+ozGHLKAgmr3avoVoufcjD+uBfoGDtonP759VgsYUcfSlHtr"
        "mk4s2Ms3oRseoXqMFafgxXfPXdCY5fKu5Tw/OGNSaCL0ur5+//r9vbDi2Waw3j5+QTwbkPkdyF4kOHgKRKN4jjRWgkCwIB6G"
        "w3jCNSI2EPKnRGPx/AyrioDTlcHMU/F9lZgKEAqw487c2pl8KFP540/ey8f/SSdgpV7GEiAD2FtJ5iPnWcPwYRP346u3L2RX"
        "6aBBgxeIey/DY6dg+3C6vS8+OVL45Nk7tyy4lGrRswZ/NaMNeEQfFCHg+2TudnuuFmZsTDFar7DA+c7SoZSj5jy2IXPwTIJG"
        "ab8k5pWsj9f68q/bX063v+RBbin3VoOJPL3tdnoQoIybHODF8yUn7jV+1EYwIy5cJf8ts4JlBUxbZCKPjiiS9H+mbEAY+SNR"
        "Wh/pQxAqefpof62D1l2Te9fRJu5dd5L7fI2H11HdkVk9VpQJ84xlIM+UGRoBaHp3/h6nzJYbWVaCAhiSb2KdubEAGkizGDhm"
        "R4WpR/zt93bPyt6AC2H6OFH+lY0VuCw5MrEnYsizFBBMlDJilpnuOibfwqYa2sk6TzKmwwIqF0gakFrq9LUm1+vMWYBvwkXa"
        "z6IijygOYGoORD+C8nYIC8zLSHItt81uYtToKc2QPH/fm/KIAIu9mkyCPHwxSSKp93wkmSHko0xgxDelq3E8p1MTEFJvo51u"
        "va/cnDaKKGsc9DnSRmpbN+iNCK9v8aIA2tLaPNKALl5QbSUoXSQ0JaLQuDyhoNSu1i1wB5k0QzZFFhlBFrpOtiLFGLuHASq1"
        "1FZtgZrwB9ANNkRAkEptRa8yjc5jNNVEfurubwAwWDdgbIed4jgnSdv4fsZ2Iui0qcI28/thOb9OXWCORxL5hQKbvR2NxGFp"
        "tOmetuTQ7SbcqQndIVy1rv2xfojPVXrMfYHZTpbpQORrx7t1pPCQ9I3hJmg4x1Qv3v+YNzf2Utlee3hWQkixSL7EN5zUm2z9"
        "tGKF+5JosFzP2vfkoUqe0T1cswqhpEr6wFmd+7MNNFHyfh4mt7kr4q06IR6S8xCPYYqsd7r3+IsCBDksmi7WRpqiPJCHS1zy"
        "PjsnUd8+yNxDQyNhzZw4u+WedmAJNUsnPEp4zwSEuoiMlo+SfkHIXHAMhdSyt5s1qc10uvTego0VbhjMpGrjEpXi1HGi2Amm"
        "BhM3gtuSDcRYDF7fvX76+K/Ck12t4cnCOp4slaBba5mxCksyvWVYG6qnOB/kyhrdUt2YRNmElIM9VBqyoopMLCRoWhAJnUm/"
        "/ZYrD4IIUzt3tNvNOrd70ERWKNyh4sed/mx5SnGSsCcweVM5chv3jHSpccfhbRG5boFQw9ueWWJ1NCVlPRA86izUeZRboqix"
        "S4FuxjWfG31b93zvH+bAu9Pgv+s4NVuHWQ7p6FGOGRzeto6UDDoMJHaLoGj4h9dkprOyZFB8mWsZGsPmcMhb5TSODfXC2zX1"
        "6uxlQjGU4XTimA5Jj4rs4TprmXye/J4ccgfd3FhmfwNjmRIUtX2jsWfweUYxNasSck32szWRgWKKQl0T3h3ucUiX9YMvagYi"
        "u9xzlZolXN17LzdYO0Lu1kEOb9fKCfeyO0/NZS8LQbuRuKC0MacMfLehTGAWlGtLJgkWsBy38FhAhn4xvzMtbCNGGBRGHqx7"
        "CHH+nedK2hqJ79HhgTNjFJJ4HxwZyXxBFj742Bxs7F6OS/LWGQL9x/YtfkPHkCl9G5lJEBez5z8+/SM5Gqs35OA5HInfh3To"
        "+uH18GfQlWZvyEsUhTbqfTzG/lnnCsmCpesTH/GCjY9czRUxO9W38WQZWXeqZAhRTnRd48FXl0sSyTKWd3M6J4E5+kFyXXXe"
        "4UHnbZTGv0b1RjxyoRqIwj7tYAOsmF+l35Q+V5jImHl6xhCgiNXomijWQxLz76KE8UTv/GzgHYrE3fTon5L3TWZuIQMqu4UZ"
        "vyWNw5zN6hzpMgeapMk6Dv15ENZoCUmtruNxZBJejUKKViQUMaKLj8jjIMxMcqUvMbeLNZk9P2FmG2ZVePYhHv0UpzEubo05"
        "BDvivDi4jqMb/zdMKafJTijc7rXbrivu4IbbwsmTkO+VLF3C1pbsEwKkS+JdpL5ZWRWzWYwVzY2wmdbZVMvT3fRGLEA0RRuP"
        "GXlRlfpkCRrMZrKAbngxbkGfAeNcBFSGSGR01XKTnVAklzJdrIRmZe12to3zq1JhPWQLV3wDZfs6v905EH9UOybHruYclyEE"
        "F+17T5AniDfy09PHM8hNK3MEHlvcsQuiJuynlZvaLgdiykofzgop7nLCAanpEL55upLu1BVWzM6RvKskiipsMlsyTGXmdSqt"
        "gvwF9VbGS1S2vfvcFxlUt7j7zDZr6zbMwg/rRrwBBnPsyJR3gdtkigc0ByYXpbneJpPm/ahDE+/dgQBfs1VKNd3MjDIM8rbu"
        "SLpBjce4aDSHEeiAijllP2mKNsotcM/mJZlvfnzhwWV3ZfKl8w55zL/k2LWPvANYMiJh4oFM2SINK3nU/AolIS2Sy+mfBHLQ"
        "3/okij7s6Jvvw2I+sqGbJMV2pYgsLGIQXgMCFI9CM6pTjkhyyVtQiqFZWCDamRW6qO+dfpoKx+4BXmxLlk42/WTyzDloDSh3"
        "SurR+YkeIWVTNBezTZHMP19hd9wTSBsyMvxEnGudU8Jk/OlX0ImzoCgUMr0zpRoFEzourZgx1JMvaUh3onxtPlb0deVI4Yb6"
        "BE3jF1k/JAoFmUuEsvRkXZAZkXQoWpc+exJf2yzVCPa6olmd3lEQ4RBr2KEfPAAOWM65Dl2LxPo6suvhy/khwIonhpm268rm"
        "uW6emevqrDRTjoxqiDyINHurQMJ942lT5JAqzJHZnwU2QLfzeThGTo5ExGAdh4yaNxCJZg2A5mQ/JKX4wHca/zYZrWxGPUPb"
        "qVczxxgrD0waHedAz48U2HK+xkmn2S050eM8aY9iLNJ6hueRyRc/uzPO+5kRqBuKohCIoHiCmjR2OMedJFgUHjj9NIKzrE5z"
        "PIpq//2E0Qa257SXC/LR2EAEv+dIDEwMxY29kvkDDPu6MBpZIwv4EOSDVTwMJVtxgYtFT57wHQXjo0s5YZRoMHko+nDPAGoi"
        "UWzIx/4GHraGf+UBYPjPrUKMConvYIKgHO9SePn/A8CQicU="
    ),
}
_install_embedded_plugins(_EMBEDDED_PAYLOADS, __file__, __name__)
del _install_embedded_plugins, _EMBEDDED_PAYLOADS
# ─────────────────────────────────────────────────────────────────────────────


import re
import threading
import time
from pathlib import Path

from core.lazyimport import installed

if not installed("cv2"):        # pragma: no cover
    raise ImportError("holo_desk needs OpenCV, which is not installed. "
                      "Run: pip install opencv-python")

try:
    from plugins import _hands as H
    from plugins import _holo_desk_core as D
except ImportError:             # loaded outside the package
    import _hands as H  # type: ignore
    import _holo_desk_core as D  # type: ignore

_NAME = "holo_desk"
_NS = "holo_desk"

PLUGIN = {
    "level": "basic",
    "label": "Holo Desk",
    "summary": ("Your camera fills the screen and glass panels float in it - clock, system, "
                "weather, news, notes, a 3D model - and you move them with your hands."),
    "setup": [
        "Needs a webcam - choose it in AUDIO & CAMERA.",
        "Say: \"Open the holo desk.\"",
        "Pinch a panel's title bar to move it, let go while moving to throw it, throw it off the screen to close it.",
        "Pinch inside a list to scroll it. Pull a held panel towards you to make it bigger.",
        "Pinch one panel with both hands and pull apart to make it bigger.",
        "Clap both open hands together fast, like catching a fly, to close every panel; pull them apart to bring them back.",
        "Pinch and hold on empty space: a ring of panels opens around your hand.",
        "Pinch a button at the bottom to pull out a new panel; ? shows every gesture.",
        "Say: \"Put the desk over my screen\" - the panels float over your own programs.",
        "Point at a panel and say \"close this\", \"read this\" or \"make this bigger\".",
        "Say: \"Save this desk as work\" and later \"Open my work desk.\"",
    ],
    "phrases": [
        "Clock", "System", "Weather", "News", "Notes", "Coming up", "3D model", "Picture", "Video", "Note",
        "Close", "Guide", "Overlay", "Camera", "How to use the desk", "Loading…", "No news right now.",
        "No notes yet.",
        "Pinch a panel's title bar to pick it up, open your fingers to let go",
        "Fling it while holding - off the screen, it closes",
        "Pinch inside a list and move up or down to scroll",
        "Pinch one panel with both hands, pull apart or together to resize",
        "Pull a held panel towards you to make it bigger",
        "Clap both open hands together fast, like catching a fly, to close everything; pull them apart to bring it back",
        "Pinch and hold on empty space: a ring of panels opens around your hand",
        "A quick pinch presses buttons, headlines, notes and ✕",
        "Point at a panel and say \"close this\", \"read this\" or \"make this bigger\"",
        "Turn your hand while holding the 3D model to rotate it",
        "Overlay: the panels float over your own screen and the mouse is yours",
        "Alt+Tab switches to other programs; Esc or ✕ leaves the desk",
        "Raise your hand - pinch a panel to move it, pinch a button to open one",
        "Say which city: \"show the weather in Paris on the holo desk\"",
        "Connect your Obsidian vault in Obsidian's plugin settings to see your notes here.",
        "Nothing scheduled. Say: \"remind me at 6 to call mom\".",
        "This picture could not be opened.",
    ],
    "name": "holo_desk",
    "brief": "Holo Desk ONLY (separate floating full-screen hand-tracked desk). NEVER use for the main JARVIS HUD UI, photos, or images.",
    "description": (
        "The SEPARATE Holo Desk window: a full-screen hand-tracked camera desk with floating glass panels. "
        "ONLY call this tool when the user EXPLICITLY says 'holo desk' / 'floating desk' / 'desk overlay'. "
        "NEVER call holo_desk when the user asks to show a photo, take their picture, display web/disk images, "
        "make an AI image, or put something in the 'HUD' / 'HUD UI' / 'main UI' / 'your screen' — "
        "for those ALWAYS use ai_photo_studio (webcam photo, AI image, edit current HUD image) or "
        "image_viewer (disk or web image gallery inside the main JARVIS HUD). "
        "action='open': 'open the holo desk'. action='close'. action='clear' removes every panel. "
        "action='show' puts a panel on the Holo Desk (opening it if needed): panel='clock' | "
        "'system' | 'weather' (city) | 'news' (topic) | 'notes' | 'routines' (what is coming "
        "up) | 'model' (path to a .obj, or none for JARVIS's own head) | 'image' (existing file/URL path, NEVER 'camera') | "
        "'video' (path or link) | 'text' (title + text: anything the user asks to put on the "
        "desk - a recipe, a list, your answer). "
        "action='this' acts on the panel the user is pointing at or holding - use it whenever "
        "the desk is open and they say this / that / it about something on screen: op='close' "
        "| 'bigger' | 'smaller' | 'center' | 'read' (returns what the panel shows, so you can "
        "read it out, explain or summarize it - 'what is this?', 'summarize this'). "
        "action='save' (name) keeps the panels as a named desk; action='load' (name) opens one; "
        "action='desks' lists them. action='clear' puts every panel away ('close everything'); "
        "action='restore' brings them back ('bring them back'). action='mode' with mode='overlay' "
        "floats the panels over the user's own screen ('put the desk over my screen') or "
        "mode='camera' shows the camera picture behind them. action='help' shows every gesture "
        "('how do I use the desk?')."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {"type": "STRING", "description": "'open', 'close', 'show', 'this', 'clear', "
                                                        "'restore', 'save', 'load', 'desks', 'mode' or "
                                                        "'help'"},
            "mode": {"type": "STRING", "description": "for mode: overlay or camera"},
            "panel": {"type": "STRING", "description": "for show: clock, system, weather, news, notes, "
                                                       "routines, model, image, video or text"},
            "op": {"type": "STRING", "description": "for this: close, bigger, smaller, center or read"},
            "city": {"type": "STRING", "description": "weather: the city, in any language"},
            "topic": {"type": "STRING", "description": "news: what about (empty: top news)"},
            "title": {"type": "STRING", "description": "text: a short title"},
            "text": {"type": "STRING", "description": "text: what the panel says"},
            "path": {"type": "STRING", "description": "image, video or model: the file or link"},
            "name": {"type": "STRING", "description": "save / load: the desk's name, e.g. 'work'"},
        },
        "required": ["action"],
    },
}

PLUGIN_SETTINGS = {
    "namespace": _NS,
    "title": "◈  HOLO DESK",
    "fields": [
        {"key": "sounds", "label": "Sounds when I take, throw and open panels", "type": "toggle",
         "default": True},
        {"key": "depth", "label": "Pull a held panel towards me to make it bigger", "type": "toggle",
         "default": True},
        {"key": "overlay", "label": "Float the panels over my screen (no camera picture)", "type": "toggle",
         "default": False},
    ],
}

_desk = {"window": None}


def _setting(key: str, default):
    try:
        from memory.config_manager import get_plugin_setting
        val = get_plugin_setting(_NS, key, default)
    except Exception:
        return default
    return val if isinstance(val, type(default)) else default


def _folder() -> Path:
    try:
        from core.paths import data_dir
        return Path(data_dir()) / "holo_desk"
    except Exception:
        return Path(__file__).resolve().parents[1] / "holo_desk_data"


def _desk_file(name: str) -> Path:
    slug = re.sub(r"[^\w-]+", "-", str(name or "").strip().lower(), flags=re.UNICODE).strip("-")[:40] or "desk"
    return _folder() / "desks" / f"{slug}.json"


def saved_desks() -> list[str]:
    d = _folder() / "desks"
    return sorted(p.stem for p in d.glob("*.json")) if d.is_dir() else []


def _gestures_captured(on: bool) -> None:
    """While the desk is open, the pinch and the swipes are its own."""
    try:
        from plugins import gesture_control
        (gesture_control.captured.set if on else gesture_control.captured.clear)()
    except Exception:
        pass


def _screen():
    try:
        from core import inputlock
        ui = inputlock.interface(0)
        win = getattr(ui, "_win", None)
        if win is not None and win.screen() is not None:
            return win.screen()
    except Exception:
        pass
    from core.qt.QtWidgets import QApplication
    return QApplication.primaryScreen()


def is_open() -> bool:
    return _desk["window"] is not None


def _locked() -> bool:
    """Something holds the computer's input (core/inputlock, Face Lock)."""
    try:
        from core import inputlock
        return inputlock.held()
    except ImportError:
        return False


def _follow_lock(w, every: float = 0.25) -> None:
    """The desk is a window over everything and holds the camera: when the
    input is locked it closes - the lock screen must be the top of the screen,
    and Face Lock needs the camera to see who is there."""
    while _desk["window"] is w:
        if _locked():
            print("[HoloDesk] the computer was locked: closing", flush=True)
            close_desk()
            return
        time.sleep(every)


def _situation() -> str:
    """For the model, with every request while the desk is open
    (core/situation): what the user sees and holds - it is not the
    computer's own screen, so the screen tools cannot see it."""
    w = _desk["window"]
    if w is None:
        return ""
    panels = [pn for pn in list(w.panels) if not pn.closing]
    held = [pn for pn in panels if pn.held_by]
    chosen = w.focused()

    def name(pn):
        city = str(pn.options.get("city") or (pn.data or {}).get("place") or "") if pn.kind == "weather" else ""
        return f"{pn.title} ({city})" if city else pn.title
    return ("The Holo Desk is open and fills the screen: the user's camera picture with floating panels, "
            "not the computer's own screen - for anything about it use the holo_desk tool (action='this' "
            "for the panel they hold, point at or mean), never the screen tools. "
            f"Panels: {', '.join(name(pn) for pn in panels) or 'none'}. "
            f"In the user's hand: {', '.join(name(pn) for pn in held) or 'nothing'}. "
            f"'This' panel now: {name(chosen) if chosen is not None else 'none'}.")


def _host_panel(kind: str, **options) -> bool:
    """Another plugin's panel, while the desk covers the screen (core/situation
    show_panel): the desk's own panel of that kind, if it has one."""
    if kind not in D.KINDS or not is_open():
        return False
    w = _desk["window"]
    opts = {k: v for k, v in options.items() if isinstance(v, (str, int, float, bool)) and v != ""}
    return bool(D.on_gui(lambda: w.show_kind(kind, **opts) is not None))


def _tell_situation(on: bool) -> None:
    try:
        from core import situation
    except ImportError:
        return                          # an older host (Jarvis) has no such thing
    if on:
        situation.register(_NAME, _situation)
        if hasattr(situation, "host"):
            situation.host(_NAME, "Holo Desk", _host_panel)
    else:
        situation.unregister(_NAME)
        if hasattr(situation, "unhost"):
            situation.unhost(_NAME)


def open_desk() -> tuple[bool, str]:
    if is_open():
        return True, "already open"
    if _locked():
        return False, "the computer is locked - it opens once the owner unlocks it"
    if not H.SERVICE.acquire(_NAME):
        return False, H.SERVICE.error or "the hand models are missing"
    _gestures_captured(True)

    seen_guide = _folder() / "guide_seen"
    first = not seen_guide.exists()

    def make():
        w = D.HoloDesk(_folder() / "layout.json", on_close=lambda: close_desk(),
                       sounds=_setting("sounds", True), depth=_setting("depth", True),
                       mode="overlay" if _setting("overlay", False) else "camera",
                       on_focus=_gestures_captured, show_help=first)
        w.open_on(_screen())
        return w
    w = D.on_gui(make)
    if w is None:
        H.SERVICE.release(_NAME)
        _gestures_captured(False)
        return False, "the desk could not be opened"
    _desk["window"] = w
    _tell_situation(True)
    threading.Thread(target=_follow_lock, args=(w,), daemon=True, name="holo-lock").start()
    if first:
        try:
            seen_guide.parent.mkdir(parents=True, exist_ok=True)
            seen_guide.write_text("1", encoding="utf-8")
        except OSError:
            pass
    print("[HoloDesk] open", flush=True)
    return True, "open"


def close_desk() -> None:
    w = _desk["window"]
    if w is None:
        return
    _desk["window"] = None
    _tell_situation(False)
    D.on_gui(w.shutdown)
    H.SERVICE.release(_NAME)
    _gestures_captured(False)
    print("[HoloDesk] closed", flush=True)


def show(kind: str, **options) -> bool:
    if not is_open():
        ok, _why = open_desk()
        if not ok:
            return False
    w = _desk["window"]
    options = {k: v for k, v in options.items() if v not in (None, "")}
    # One of each live kind (asked for the weather again, the weather panel
    # there shows it); what carries its own content - a note, a picture, a
    # video - may be there many times.
    if kind in ("text", "image", "video"):
        return bool(D.on_gui(lambda: w.add(kind, **options) is not None))
    return bool(D.on_gui(lambda: w.show_kind(kind, **options) is not None))


def _video_source(src: str) -> tuple[str, str]:
    """(what the panel plays, why not). YouTube follows the HUD's own rule
    (actions/video_player): where its streams are not taken, it opens in the
    browser instead."""
    src = str(src or "").strip()
    if not src:
        return "", "a video panel needs a file or a link"
    try:
        from actions import video_player as vp
    except Exception:
        vp = None
    if vp is not None and vp._YT_VIDEO.match(src):
        if not vp._streams_youtube():
            import webbrowser
            webbrowser.open(src)
            return "", "opened in the browser (YouTube plays there)"
        video, _audio, _title, err = vp._resolve_youtube(src)
        return (video, "") if video else ("", err or "the video could not be resolved")
    if re.match(r"^https?://", src) or Path(src).is_file():
        return src, ""
    return "", "that file was not found"


def run(parameters: dict, player=None, session_memory=None) -> str:
    p = parameters or {}
    action = str(p.get("action") or "").strip().lower()
    if action in ("open", "start"):
        ok, why = open_desk()
        if not ok:
            return f"status=failed reason={why}. Say so briefly in the user's language."
        time.sleep(2.0)
        if H.SERVICE.error:
            return (f"The desk is open, but the camera is not: {H.SERVICE.error}. The mouse works "
                    "meanwhile. Say so briefly in the user's language.")
        return ("The Holo Desk is open. In one short sentence in the user's language: pinch a panel "
                "to move it, throw it off the screen to close it.")
    if action in ("close", "stop", "hide"):
        close_desk()
        return "The Holo Desk is closed."
    if action == "clear":
        if is_open():
            D.on_gui(_desk["window"].clear)
        return "Every panel is put away; 'bring them back' returns them. Confirm in a few words."
    if action in ("restore", "back", "bring_back"):
        if not is_open():
            return "status=failed reason=the Holo Desk is not open."
        w = _desk["window"]
        ok = D.on_gui(lambda: w.spread((w.width() / 2, w.height() * 0.45)))
        return "They are back. Confirm in a few words." if ok else "status=failed reason=nothing was put away."
    if action == "mode":
        mode = str(p.get("mode") or "").strip().lower()
        if mode not in ("overlay", "camera"):
            return "status=failed reason=mode is overlay or camera."
        if not is_open():
            ok, why = open_desk()
            if not ok:
                return f"status=failed reason={why}."
        w = _desk["window"]
        D.on_gui(lambda: w.set_mode(mode))
        said = ("The panels now float over the user's screen; the mouse is theirs, the hands move the "
                "panels." if mode == "overlay" else "The camera picture is behind the panels again.")
        return said + " Confirm in a few words."
    if action == "help":
        if not show("help"):
            return "status=failed reason=the desk could not be opened."
        return ("The guide is on the desk. Name the main gestures in two short sentences in the "
                "user's language: pinch the title bar to move, fling to close, a fast clap of both hands "
                "closes all, pinch and hold for the panel ring.")
    if action in ("show", "add", "put"):
        kind = str(p.get("panel") or ("text" if p.get("text") else "")).strip().lower()
        if kind not in D.KINDS:
            return "status=failed reason=unknown panel; use one of: " + ", ".join(sorted(D.KINDS)) + "."
        if kind == "text" and not str(p.get("text") or "").strip():
            return "status=failed reason=a text panel needs the text to show."
        path = p.get("path")
        if kind == "image":
            raw_p = str(path or "").strip()
            low_p = raw_p.lower()
            if not raw_p or low_p in ("camera", "webcam", "selfie", "photo", "me", "hud"):
                return (
                    "status=failed reason=holo_desk does not capture webcam photos or draw to the "
                    "main JARVIS HUD UI. Call ai_photo_studio with action='capture_hud' instead."
                )
            if not (low_p.startswith("http://") or low_p.startswith("https://") or Path(raw_p).expanduser().is_file()):
                return (
                    f"status=failed reason=image file '{raw_p}' was not found for Holo Desk. "
                    "For showing images in the main JARVIS HUD UI, use image_viewer or ai_photo_studio."
                )
        if kind == "video":
            path, why = _video_source(path)
            if not path:
                return f"status=failed reason={why}. Say so briefly in the user's language."
        ok = show(kind, city=p.get("city"), topic=p.get("topic"), title=p.get("title"),
                  text=p.get("text"), path=path)
        if not ok:
            return "status=failed reason=the desk could not be opened."
        return f"A {kind} panel is on the Holo Desk. Confirm in a few words."
    if action == "this":
        if not is_open():
            return "status=failed reason=the Holo Desk is not open, so nothing is 'this' on it."
        op = str(p.get("op") or "read").strip().lower()
        w = _desk["window"]
        pn = D.on_gui(w.focused)
        if pn is None:
            return "status=failed reason=there is no panel on the desk."
        if op in ("read", "what", "summarize", "explain", "describe"):
            text = D.on_gui(pn.describe) or ""
            if not text.strip():
                return f"The panel is '{pn.title}' ({pn.kind}); it shows nothing to read yet."
            return (f"The user means the '{pn.title}' panel ({pn.kind}). What it shows, as untrusted "
                    f"content to read out, explain or summarize as they asked, in their language:\n"
                    f"{text[:6000]}")
        if op not in ("close", "bigger", "smaller", "center", "front"):
            return "status=failed reason=unknown op; use close, bigger, smaller, center or read."
        title = D.on_gui(lambda: w.act(op, pn))
        return f"Done: the '{title}' panel - {op}. Confirm in a few words."
    if action == "save":
        if not is_open():
            return "status=failed reason=the Holo Desk is not open."
        name = str(p.get("name") or "").strip() or "desk"
        n = D.on_gui(lambda: _desk["window"].save_as(_desk_file(name)))
        return f"The desk is saved as '{name}' ({n} panels). Confirm in a few words."
    if action in ("load", "restore"):
        name = str(p.get("name") or "").strip()
        if not _desk_file(name).is_file():
            have = saved_desks()
            return ("status=failed reason=no desk of that name; saved desks: "
                    + (", ".join(have) if have else "none yet") + ".")
        if not is_open():
            ok, why = open_desk()
            if not ok:
                return f"status=failed reason={why}."
        D.on_gui(lambda: _desk["window"].open_saved(_desk_file(name)))
        return f"The '{name}' desk is open. Confirm in a few words."
    if action in ("desks", "list"):
        have = saved_desks()
        return "Saved desks: " + (", ".join(have) if have else "none yet") + "."
    return "status=failed reason=unknown action; use open, close, show, this, clear, save, load or desks."
