"""
plugins/pc_electricity_cost.py — Live Hardware Power & Electricity Cost Tracker for JARVIS.

Calculates real-time PC power consumption (CPU, GPU, and system wall draw),
computes exact running costs per hour, day, and month based on local electricity tariffs,
tracks cumulative session energy (kWh units), and projects a visual Arc Reactor power meter on the HUD.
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
    'plugins._electricity_cost_panel': (
        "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"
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


import json
import os
import platform
import threading
import time
from typing import Optional, Tuple, Dict, Any

import psutil

try:
    import winreg
except ImportError:
    winreg = None

try:
    import pynvml
    _HAS_NVML = True
except Exception:
    _HAS_NVML = False

try:
    from memory.config_manager import get_plugin_setting
except Exception:
    def get_plugin_setting(ns, k, default=None):
        return default

_OS = platform.system()
_NS = "pc_electricity_cost"

PLUGIN = {
    "name": "pc_electricity_cost",
    "label": "PC Electricity & Power Cost",
    "level": "basic",
    "tier": "core",
    "summary": "Real-time PC power consumption (watts), component load, and electricity bill calculator.",
    "setup": [
        "Zero configuration required. Custom tariffs can be configured in Plugin Settings.",
        "Say: 'Jarvis, how much electricity is this PC using?', 'what is my PC power cost?', 'show power cost panel', 'check PC wattage'.",
    ],
    "description": (
        "Real-time PC electrical power consumption (wattage), component draw, and electricity cost calculator. "
        "Use this tool WHENEVER the user asks how much electricity or power the PC is using, "
        "what the running cost or electricity bill of the PC is, current wattage or power draw, "
        "or asks to open/show the PC Power & Electricity Cost HUD panel. "
        "Do NOT use other diagnostic tools for electricity or power cost queries. "
        "Actions: "
        "'cost' or 'status' (get real-time watts, cost per hour/day/month, and session units in kWh), "
        "'panel' or 'open' (display the futuristic visual Arc Reactor power gauge on the central HUD), "
        "'close' (close the power panel on the HUD), "
        "'hardware' (detailed breakdown of CPU, GPU, and system baseline wattage), "
        "'set_rate' (update the electricity tariff rate per kWh)."
    ),
    "brief": "Calculates real-time PC wattage draw and electricity cost per hour, day, and month.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "enum": ["cost", "status", "panel", "open", "close", "hardware", "set_rate"],
                "description": "Power action to execute (default 'cost')."
            },
            "rate": {
                "type": "NUMBER",
                "description": "For 'set_rate': new electricity tariff cost per kWh (e.g. 6.50)."
            }
        },
        "required": ["action"]
    }
}

PLUGIN_SETTINGS = {
    "namespace": _NS,
    "title": "⚡  PC ELECTRICITY & POWER COST",
    "fields": [
        {
            "key": "tariff_per_kwh",
            "label": "Electricity Tariff Rate per kWh (Unit)",
            "type": "text",
            "default": "6.50"
        },
        {
            "key": "currency_symbol",
            "label": "Currency Symbol (e.g. ₹, $, €, £, AED)",
            "type": "text",
            "default": "₹"
        },
        {
            "key": "daily_gaming_hours",
            "label": "Estimated Daily Active Hours (e.g. 8)",
            "type": "text",
            "default": "8"
        }
    ]
}


# ── Hardware Detection & Estimation Engine ───────────────────────────────────

def _get_cpu_info() -> Tuple[str, float, float]:
    """
    Returns (cpu_name, idle_watts, tdp_watts).
    Dynamically identifies processor model and assigns estimated power curve.
    """
    cpu_name = "Desktop Processor"
    if winreg:
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            val, _ = winreg.QueryValueEx(key, "ProcessorNameString")
            cpu_name = val.strip()
            winreg.CloseKey(key)
        except Exception:
            pass

    name_lower = cpu_name.lower()
    # High TDP desktop processors (125W - 250W)
    if any(k in name_lower for k in ["threadripper", "i9", "ryzen 9", "14900", "13900", "12900", "7950", "7900"]):
        return cpu_name, 22.0, 140.0
    # Performance desktop processors (95W - 125W)
    elif any(k in name_lower for k in ["i7", "ryzen 7", "14700", "13700", "12700", "5800", "5700", "7700"]):
        return cpu_name, 16.0, 105.0
    # Mid-range desktop processors (65W TDP)
    elif any(k in name_lower for k in ["i5", "ryzen 5", "ryzen 3", "3200g", "3400g", "3600", "5600", "12400", "12100", "i3"]):
        return cpu_name, 12.0, 65.0
    # Mobile / Laptop processors (15W - 45W)
    elif any(k in name_lower for k in ["laptop", "u", "g1", "g4", "g7"]) and "amd" in name_lower or "intel" in name_lower:
        return cpu_name, 6.0, 35.0

    # Default general desktop curve
    return cpu_name, 12.0, 65.0


def _get_gpu_info() -> Tuple[str, float, float, bool]:
    """
    Returns (gpu_name, idle_watts, tdp_watts, has_direct_sensor).
    """
    if not _HAS_NVML:
        return "Standard GPU / Integrated", 5.0, 25.0, False

    try:
        pynvml.nvmlInit()
        count = pynvml.nvmlDeviceGetCount()
        if count == 0:
            return "Integrated Graphics", 4.0, 20.0, False

        handle = pynvml.nvmlDeviceGetHandleByIndex(0)
        gpu_name = pynvml.nvmlDeviceGetName(handle)
        
        # Test if direct milliwatt sensor is supported
        has_sensor = False
        try:
            pynvml.nvmlDeviceGetPowerUsage(handle)
            has_sensor = True
        except Exception:
            has_sensor = False

        name_lower = gpu_name.lower()
        if "4090" in name_lower or "3090" in name_lower:
            return gpu_name, 22.0, 450.0, has_sensor
        elif "4080" in name_lower or "3080" in name_lower:
            return gpu_name, 18.0, 320.0, has_sensor
        elif "4070" in name_lower or "3070" in name_lower:
            return gpu_name, 14.0, 220.0, has_sensor
        elif "4060" in name_lower or "3060" in name_lower:
            return gpu_name, 11.0, 170.0, has_sensor
        elif "1660" in name_lower or "1650" in name_lower:
            return gpu_name, 8.0, 85.0, has_sensor
        elif "1030" in name_lower:
            return gpu_name, 6.0, 30.0, has_sensor
        elif "gtx" in name_lower or "rtx" in name_lower:
            return gpu_name, 10.0, 150.0, has_sensor

        return gpu_name, 8.0, 65.0, has_sensor
    except Exception:
        return "Display Adapter", 6.0, 30.0, False


_CPU_NAME, _CPU_IDLE_W, _CPU_TDP_W = _get_cpu_info()
_GPU_NAME, _GPU_IDLE_W, _GPU_TDP_W, _GPU_HAS_SENSOR = _get_gpu_info()
_SYSTEM_BASE_W = 25.0  # Motherboard chipset, RAM sticks, NVMe/SATA SSDs, fans, lighting
_PSU_EFFICIENCY = 0.82  # Standard 80-Plus Bronze power supply efficiency factor


class PowerMonitor:
    """Non-blocking background sampler that calculates live wattage and cumulative kWh."""

    def __init__(self):
        self.lock = threading.Lock()
        self.running = False
        self._thread: Optional[threading.Thread] = None
        self.session_start = time.time()
        self.session_watt_hours = 0.0
        self.history = [55.0] * 30
        self.last_sample_time = time.time()

        # Telemetry snapshot cache
        self.cpu_pct = 0.0
        self.gpu_util = 0.0
        self.cpu_watts = _CPU_IDLE_W
        self.gpu_watts = _GPU_IDLE_W
        self.wall_watts = 55.0

    def start(self):
        with self.lock:
            if self.running:
                return
            self.running = True
            self.last_sample_time = time.time()
            self._thread = threading.Thread(target=self._worker, daemon=True, name="power-monitor")
            self._thread.start()

    def stop(self):
        with self.lock:
            self.running = False

    def _sample_once(self) -> dict:
        # 1. CPU load & power
        cpu_p = psutil.cpu_percent(interval=None)
        cpu_w = _CPU_IDLE_W + (_CPU_TDP_W - _CPU_IDLE_W) * (cpu_p / 100.0)

        # 2. GPU load & power
        gpu_u = 0.0
        gpu_w = _GPU_IDLE_W
        if _HAS_NVML:
            try:
                pynvml.nvmlInit()
                h = pynvml.nvmlDeviceGetHandleByIndex(0)
                if _GPU_HAS_SENSOR:
                    try:
                        mw = pynvml.nvmlDeviceGetPowerUsage(h)
                        gpu_w = mw / 1000.0
                    except Exception:
                        pass
                else:
                    rates = pynvml.nvmlDeviceGetUtilizationRates(h)
                    gpu_u = float(rates.gpu)
                    gpu_w = _GPU_IDLE_W + (_GPU_TDP_W - _GPU_IDLE_W) * (gpu_u / 100.0)
            except Exception:
                pass

        # 3. Total AC Wall Draw through PSU
        comp_sum = cpu_w + gpu_w + _SYSTEM_BASE_W
        wall_w = comp_sum / _PSU_EFFICIENCY

        return {
            "cpu_pct": cpu_p,
            "gpu_util": gpu_u,
            "cpu_w": cpu_w,
            "gpu_w": gpu_w,
            "base_w": _SYSTEM_BASE_W,
            "wall_w": wall_w
        }

    def _worker(self):
        while self.running:
            now = time.time()
            dt = max(0.1, min(5.0, now - self.last_sample_time))
            self.last_sample_time = now

            res = self._sample_once()
            wall_w = res["wall_w"]
            wh = (wall_w * (dt / 3600.0))

            with self.lock:
                self.cpu_pct = res["cpu_pct"]
                self.gpu_util = res["gpu_util"]
                self.cpu_watts = res["cpu_w"]
                self.gpu_watts = res["gpu_w"]
                self.wall_watts = wall_w
                self.session_watt_hours += wh
                self.history.append(wall_w)
                if len(self.history) > 40:
                    self.history.pop(0)

            time.sleep(1.0)

    def snapshot(self) -> dict:
        # In case monitor hasn't run yet
        if not self.running:
            s = self._sample_once()
            with self.lock:
                self.cpu_pct = s["cpu_pct"]
                self.gpu_util = s["gpu_util"]
                self.cpu_watts = s["cpu_w"]
                self.gpu_watts = s["gpu_w"]
                self.wall_watts = s["wall_w"]

        # Read tariff and currency settings
        try:
            rate_str = str(get_plugin_setting(_NS, "tariff_per_kwh", "6.50") or "6.50").strip()
            rate = float(rate_str)
        except Exception:
            rate = 6.50

        curr = str(get_plugin_setting(_NS, "currency_symbol", "₹") or "₹").strip()
        try:
            hrs = float(str(get_plugin_setting(_NS, "daily_gaming_hours", "8") or "8").strip())
        except Exception:
            hrs = 8.0

        with self.lock:
            w = self.wall_watts
            wh = self.session_watt_hours
            hist = list(self.history)
            c_pct = self.cpu_pct
            g_pct = self.gpu_util
            c_w = self.cpu_watts
            g_w = self.gpu_watts

        kw = w / 1000.0
        cost_per_hr = kw * rate
        cost_day_active = cost_per_hr * hrs
        cost_day_24h = cost_per_hr * 24.0
        cost_month_active = cost_day_active * 30.0
        cost_month_24h = cost_day_24h * 30.0
        session_kwh = wh / 1000.0
        session_cost = session_kwh * rate

        return {
            "wall_watts": w,
            "cpu_watts": c_w,
            "gpu_watts": g_w,
            "base_watts": _SYSTEM_BASE_W,
            "cpu_pct": c_pct,
            "gpu_pct": g_pct,
            "cpu_name": _CPU_NAME,
            "gpu_name": _GPU_NAME,
            "rate_per_kwh": rate,
            "currency": curr,
            "active_hours": hrs,
            "cost_per_hour": cost_per_hr,
            "cost_day_active": cost_day_active,
            "cost_day_24h": cost_day_24h,
            "cost_month_active": cost_month_active,
            "cost_month_24h": cost_month_24h,
            "session_kwh": session_kwh,
            "session_cost": session_cost,
            "history": hist,
        }


# Global power monitor instance
_MONITOR = PowerMonitor()
_MONITOR.start()


# ── Plugin Run Handler ───────────────────────────────────────────────────────

def run(parameters: dict, player=None, session_memory=None) -> str:
    p = parameters or {}
    action = str(p.get("action") or "cost").strip().lower()

    try:
        # ── 1. Open Dedicated HUD Arc Reactor Panel ──────────────────────────
        if action in ("panel", "open", "show"):
            if player:
                try:
                    from plugins import _electricity_cost_panel as ec_panel
                    ec_panel.show_power_panel(player)
                except Exception as e:
                    pass

            snap = _MONITOR.snapshot()
            curr = snap["currency"]
            w = snap["wall_watts"]
            c_hr = snap["cost_per_hour"]
            c_mo = snap["cost_month_active"]
            return (
                f"Opened the Power & Electricity Cost panel on your HUD. "
                f"Current power consumption is {w:.1f} Watts. "
                f"Estimated running cost is {curr}{c_hr:.2f} per hour, or {curr}{c_mo:.0f} per month at {snap['active_hours']:.0f} hours/day."
            )

        # ── 2. Close HUD Panel ───────────────────────────────────────────────
        if action in ("close", "hide"):
            if player:
                try:
                    from plugins import _live_panels_core as lb
                    lb.close_all()
                except Exception:
                    pass
            return "Closed the Power Cost panel, sir."

        # ── 3. Update Tariff Rate ────────────────────────────────────────────
        if action == "set_rate":
            new_rate = p.get("rate")
            if new_rate is not None:
                try:
                    r_val = float(new_rate)
                    from memory.config_manager import set_plugin_setting
                    set_plugin_setting(_NS, "tariff_per_kwh", f"{r_val:.2f}")
                    return f"Updated electricity tariff rate to {r_val:.2f} per unit (kWh), sir."
                except Exception as e:
                    return f"Could not save tariff rate: {e}"
            return "Please provide a valid rate number, sir (e.g. rate=7.00)."

        # ── 4. Detailed Hardware Breakdown ───────────────────────────────────
        if action == "hardware":
            snap = _MONITOR.snapshot()
            return (
                f"Hardware Power Breakdown: "
                f"CPU ({snap['cpu_name']}) is drawing {snap['cpu_watts']:.1f} W ({snap['cpu_pct']:.0f}% load). "
                f"GPU ({snap['gpu_name']}) is drawing {snap['gpu_watts']:.1f} W ({snap['gpu_pct']:.0f}% load). "
                f"Motherboard, RAM and storage baseline is {snap['base_watts']:.1f} W. "
                f"Total AC wall draw through power supply is {snap['wall_watts']:.1f} Watts."
            )

        # ── 5. Standard Status / Cost Query ──────────────────────────────────
        snap = _MONITOR.snapshot()
        curr = snap["currency"]
        w = snap["wall_watts"]
        rate = snap["rate_per_kwh"]
        c_hr = snap["cost_per_hour"]
        c_day = snap["cost_day_active"]
        c_mo = snap["cost_month_active"]
        kwh = snap["session_kwh"]
        s_cost = snap["session_cost"]

        return (
            f"Your PC is currently drawing {w:.1f} Watts from the wall. "
            f"At your electricity tariff of {curr}{rate:.2f} per kWh, running this PC costs {curr}{c_hr:.2f} per hour. "
            f"At {snap['active_hours']:.0f} hours of daily use, that comes to approximately {curr}{c_day:.1f} per day, "
            f"or {curr}{c_mo:.0f} per month. "
            f"This session has consumed {kwh:.3f} units ({curr}{s_cost:.2f})."
        )

    except Exception as e:
        return f"Power Cost monitor encountered an error: {e}"
