"""
Plugin — Screen Agent: does a task on screen by looking at it, step by step.

WHAT THIS FILE IS
    The shell. It owns the tool declaration, the settings, the run state, the
    HUD panel, the worker thread and the confirmation gate. The work itself is
    one loop in plugins/_screen_loop.py:

        look -> understand -> decide -> look closer at the target -> act
             -> wait until the screen settles, measure it -> the next look checks it

    A step is one request carrying the screenshot, the controls the system
    names, the model's own plan and notes and the history so far, plus a
    second, magnified look at the target before anything is clicked. The eyes
    are plugins/_screen_eyes.py; the hands are core/screenact.py.

IT NARRATES, IT DOES NOT BLOCK
    run() starts a worker and returns immediately, because a plugin's run()
    holds the thread that answers the live turn. The worker speaks through
    player.request_say and paints the HUD panel, so the conversation stays
    alive: the user can talk, ask what it is doing, or tell it to stop while it
    is working.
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
    'plugins._screen_eyes': (
        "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"
    ),
    'plugins._screen_loop': (
        "eNrUve16G8mRLvgfV1EHOl4BLRAW1R9jQ6bbbAlqcVoitSTb6l6KB1MkQBIWCHBQgCiOpPOci9hr2As7V7LxvhGRmVUoUJTd"
        "np1tPxaBQlVWfkRGxucbzWazcTVZno+nxe8Hxel8NJoOJrPZVffqJvvf/+v/zuTz2062nA5H82KRT4edbDg6HQ9HnSwfX8o/"
        "p4tOdjnKi+VcLp1ejE7fdhuN7ay4yOejYTacj9+N5p1sOltkeVa8HU8mvWxxMcomo3w4np5bw6ez+ShbjCaTItO+SBdy+SFb"
        "zBry0JU8Mi6ys/Fk1M2sj/n5aLpAJ8eXV7P5osjGC3nx3m4/Ozjsv2pk8t9mN3uxt/dTxv9m01F2Km+dWgPFhXRpdsbOXM6m"
        "48Vszs/Xs/nbTF42m3bQlwIXG1n1v9PZdDGfTfhrNrsazfMFRlPcFIvRZTbNL0dF1qpO6+hmVLS7bOxRN3vaf7LztO9dm4/+"
        "fTkqFt3s8AJfriY36ESe/evB3m42O/nb6HSRXV/MipHMwmgylJ/mNd26no8Xi9E0G0+1Y3PMYZ6dys1ny0km/Sxm+Gk8fVv0"
        "pL18oUOtH6R2uyP3jeR3nZ5JXiyw6GN5aDgeWhsLWe/ZcjLMLvJ3Qga1rV1NZO7P5rPLTNqS1Z6xvbPxdFxcCKUs8uItn8xk"
        "Cq+ykxHmE4shv82mq81NZ9fo2Q0fOcXMTL1f48JWVboql4vxyWTESQY9CwmvNjabTtiQTps1I3fKyKStfH4+Wui6fd3Ntnde"
        "2lO5/aQrNRzJfI2v+Oj27lO5cjUbC4lmP4zOQN759AYTfy5319DTZHwqI9UJkNXK5Z+Z7A1+Zzt4yelSSHYZyFaWdLKx2tZ8"
        "VMwmS/bjNL9acGNe5ufTsVCOvCG3Vr0z3OEyydLJ7ORmtTlMQTK2bvYMHdNdzG5n5zOh9muuqlDCdS47Fbd0aihqml9dYbF1"
        "8S/HwyGWRodTXOaTie8stCR9G8v7dmeL1ZbOtBPCV3wYYQp9gJez4WhCYphNhrp838jyPTkMe3g++r3SuKx4z55ZFkrA2dvR"
        "zcksn2NNRu8X2eIGHc/r1k5YnTQgewv7TpZZNskNlgkdkaUcZie5zBJJX0l+5P35tpu97G8f/LwPPsA5YHfQ6et8cYp9sZwu"
        "xpyNYjG7KvCy6TlG3FKWejZ+P6oh6GIyGl21dS4uZtfZ5fL0Qp+VJrENZsKWMd24ISE1JejV9vAIOhX4i62gsGVhnLoJp5gm"
        "EBMHXegIv+tmT573nygTDncZt8v+thyej4oVxpKf58I3F85cVrszen8lDBGLfT1eXFi71ylnVyIAv7TD6VKOC+lT4/B5P3u5"
        "97T/Ivup3391kO0cHmR7r3ezJ3u7h/1fDvmunUWh7MpZgMw1GDr5uhyA+QJ/3uUTGYRSovFQWbWbNvYvWO58bCvDlQf/IWez"
        "meM8oH3p7vVUSUR+GstxWsyykSzPDU/awjjapZyHbO2tcD7yRkyOrlmBE6vjW3AKaglHGQ/tQimBj2B/yjk4n+q8YmVBSvPR"
        "hhwWcloPk/7G+QRlZxfL+fxG5vD18+1DOWa3fz2Qf/d3nuisfYWd6rvxKU5ipd08bQejxVmdDfEC8MlFOPD02IyHx2y6Yfth"
        "9E4kjunp6LE0xpZPJyJ9SFdPAm9NmD9pSz7z5Dgdda13286AF5iGKzkdZFrkfMDsnCxv5N+rHP8K1xhhuYUfFsuTS6y/NHol"
        "G1qXznonjGIu20+kIn/BwUh6u+DRLMv7DicmmMZjP7Ix0r0DWcn5W7mpkHfjft6O87kYDb0lCAF5UYyxeIv70hWhEFn0oexk"
        "dEV2xwKDwyvGUyOWq/EpeL1xHTZnPT258WNtmctuJYHJCpwKgU9HYx7tJyPnn0IMc5nB2YLcLsy892x/dDVSWSdPz9tT4SXo"
        "0XKhlJZn8+VUJ/qtcCLZJfl4QtJYcDQNZ50iLxbG2rDlwS3lOCiuxtOp3C60truXvdje/fHn7R/72fP+fp9PYn6uhEqvbLb7"
        "0/OJiBFCaBejy7xQedOEh9H7/PJqMiJzBs3Jvj5fivRIUasR5RybZmX2c5FjRLqTiT2R0V7iWWweLqoeheGA6oCUxpgIPRu4"
        "+jmIU04QCld59nBj8+HDh/JkLsedcG47m7ACxXUO8XZ0adyaD7lw5/y2ebqYTx787//1/zRJ0dy05eNLqOqtbp7LbD4+v1jw"
        "PKf0MMkX8vmy22iKqM+9PRicLUErg4FJz/JmmbFcB9Gwa38TWdE/S3/s0+JirqJ7uCAbUZsVvpjLxiwKTLb+GC51dBPojbIt"
        "SAt6j+zLTvZECCgXOa2T7VHMyCcNvZeqgd0ZRtuxj+/Go+t4Wzde9Cf6EzL+RuNeti8EKfR5OhMm023s7A5e7e/9uN8/OMi2"
        "smbytdkgh5GL+NtsPNveedF/iu/6qdnY7fefDn4+6O/jYvjSbBwc7r16pbfax2bjxc7LnUNc4YdmYyBs81Bux1tbyVs75Gud"
        "TN/RyUKz7Ubj1d6OnE14W6vJXdrsZM3hbCnTNQjfuejx6wWYQ7PdEHFnZ28Xb/NWHkgr4Eu460pkxQIfZOZmkwnbnefnvDJa"
        "DHjC4ct/zGaX+Hs2O13yflF5ps0aAQ//Na/z8QI3TWW7SRfuZdvkE4XyA5VCguRmB6csi3DY0bxnnFPONDCgE3IUvSQ9WkzA"
        "IwfQ6gZ7uy9+5ZR45yqvlfe+JqMfzWT7c29x1ymzUmlLtqnKwdKoztRg+8XOti7PBw6vORmd+bz2sjj/i/yq9F3XI9xXXh5t"
        "iUsU7qgsmOx7XA0rIodl+ZK2AfZQuk8u6Of0IvjGCFd8ocdTmd14wUaWL6enF7iqy6l/ByKip9cKEbH0rrD64Pvvcn2DXdQW"
        "Vc1gr31VhKtDVksvQUZMv+PvYDyNl7QxyrC4GBd2xu9cYE75dJR+j58bnxqNl9u/DF5v7xwOsJabD7sPeeWH7acDCqS4+m2Z"
        "cO9B+ZBDWXSndyOeWEKCdkSZoHE+fkerxVVjv/+qv30ob9jf3dn9URp7VG2M1JVKtGrFuISwAqZZZBt/FmlsPmXHDrZf9gfY"
        "/VAGKq3dSw5bNQKwV95FNjs7W6ji4Gc/Gv159+eD7R9eoMGvq9v0nohnywI8l+LXWE9IObhFyFgZLRrb7z8ThvR0YOzx62pj"
        "MnkiDuHgiyJamDhKecKBCxGxRP6IDW6/OKjvnY0Duv34tKZzpRb1MC4Wy9O3jYMn+3svXgyeC7uTlr/JVpsOe1/ZXt26FMvz"
        "c2goYp8YCic5gDnLFdUr0bkmhatNeZCcVE8nk7tcFoHT+UFcXM0gQjZAZiIZQ7oyjayHkcmhOhM5dLGYQRQZwjpF2w1W+mT2"
        "Xq4toGzD1gCuyE53Gwev9g6FoEVC4sEjZP7wO3nDD6OJzBTHVaRdPxWNVsjnfD6Gouw9JNXgvIREfZO9hpyVjFTau5xBMXAJ"
        "rZWzL7h79h7tkAmI3DE975i5aWHNq2YsVq+Dl9uyKNpT7ei3OBnK3TNxn/2eQBWN+q6ocVOYWaKe1wt6lDSUqkqi9y0hAek8"
        "tYrRSPgebF7QkKgdXeYL6OtN6ddu//VAKKbf32WvvmanTNYu0BlfPor6JBCdL5kH3dW57Ly59XkGzRwvpEorfE7e8Hr7p/7g"
        "UN5ATvSwi3E/N71ZdQEZfW7KITU0kVhE9JvhWDrc3/tZN3Crubt3yK0FXmebER+522y34PspLXGQgEWq94v5BD2+odolh+Pz"
        "HZFQ9n8dHDyH7iv88Rt0SobMEYieIypQuiJ69tpQAzOSNV7QzNbNDsRyoGqBNCSi+fk8vwQBw47Ly6K1nENXhZSKl3DKpCUc"
        "M3qDCGpLoZP+4eGL/oAsEdtX+LZdOnix9zpc/6Ncx0qppO1GI1U9dB/m59JzXfGSEU2IWFQa2w18rCMdbdzTFTydgL1SEQeZ"
        "n82N7ZYtxbKqP8rC7D6V/uz/uKOk83ATK3t4PctAXaqbLCKvsYbC3o8/6N2hqzewrEtLMG34oTGkKnjKjTLKxZYzo9rWMsVi"
        "Kb2CaZmHCFgCTpBvG43GX4IA3uC/2SENPD09YZvN1zQZlFQ5KtYd76EqKkU+hiGkCw1CFROh056Q7ByibZOX3veC6H50Jsu+"
        "OJbfdoXc+OvNrb+Oh8nPsk7hR/76F6EnMV0v1Dg5HJ2JmbkYcEFlr03O2mDYJ7PZpNeINlDRb0C2k7Pue4wK2wEtqskFl2/S"
        "y3VTdSAbMkzU3tStFMGOx6mhGWgMi9Awzo5OJudHFUxRrZZF/D47EdvBuzzcFCcRVrDB7G0yGxhXaa54ixi+K0/CXtXLRAte"
        "HMl1PEGFqyXTlS8ni8GZdEo4zhbuaDfUgi5Wji995LryWuEqxcoo1IqYDEKprjSMxewzvwtfrzQL9828Zmqe5RPZs3a2owHa"
        "hZVoN4QfyJUNMT6Y5VXsoRNjSdRv7PSb5KdmMFGjT48U5a2r5U1k70qXhuP56LS0jnJuTPW3/BJbvQdjKSQcvXZ1VWlB5M2Z"
        "mKB6GXcF9q1wNvzAzq3bNUHGdC3NDsPl5clIaQyjlItL6D5yeLRrFLV7amy4wKSg29lwOdeJoUTTy2B1EFX7YnyG43yiBsP5"
        "uHgbxlDkZyMdh5pkK4Nz61F1zHlCveUe0ex4QWVfTkE8Gw5gGNw6xiXBA2GDWMMfxvM5VEZ6fu7CIjAmCJitZvokzk1h+KKF"
        "tde9SHQbWbw7v2Jry1tc16DJLrFFmabYIDm2HSrPf34aXB20RUKOUmMyeTfl4dHV/UL9fVBymzb/K33jJqbBE19ll4fPCauq"
        "45H7o0I4Ra+Wy4kkXciZn7JBsQT6fnho7IPG2spV8yp8GW+6B/srthIXBXr/PLuSg2KkdlIaxGVTUGno1TixVcTpWFuqYLXw"
        "lMiCIywzGqV7QxYAMle7m+nxSSM85EI4woI33Iy58oNMvbxQzLNrR4Ef19LY7O1d6EtnHxSGvtWt1XPpexEOtD6Mxm4Pp6x6"
        "JbL0SKZPzf/LBcQkCHbLkxPK/rLrZKXiKXdPJF31d0MvmC9NJFS7bCc7+tvVSNSBbrd7zK6HI/N+YScpWDxlr8i5dXsHA6mI"
        "/NcjTGX2Mr+h8CjMSZiWmHaH2b+Rrv9NNu0EppQmGUVujSkP4R3qzlOdFKva7mWH82XgKw1XN5USYTYWl5JuCXJD1SLyoGJ0"
        "zOUMAhFxjKTQSY6Je2z535fQ1kAvxWMKWLL9IdGhMdVWzWZuHiwIq3IKLs1PxcMCjNYNo0cykdE4yk1x7MvgjnxTDGciH4mb"
        "VTp6Srsu9YApJH8uBAcvN52LoHohSkHXT6a5bJTkhXhHhxR3bH+Efif55cmw5OzulLitzq11bDvTY9cYODjWVT4dTfSN1BKE"
        "R1ReKS8DJSQvQyO9KBlQa6w/HETFfiv00/IwAiE1OaJgjyJdgTtiSeWPxWHwJPrM61USSV5PXQd6hqk5J+q6wiKCeauzpeK9"
        "UVvbaK6vdTvb6ruN2dmr0awYtXRvb5m5R6XLLW/DSHVrOc3fyQ1orGkdfWJeGUwU2KFuKqN0uoFIybhrLv2kagKXEtVbWyUy"
        "07SfKxPUcwn6Xrbx2/0HVYrMN7CWgm6PoDZh5dXzRc2ZOrSwdg5LtGk5tVTFhKNLZr5QvRSKlphJ4TZXJd58Juoo/G1HcPCr"
        "hCK9pJDT/HW2tDghsDBMbzB5o9fkNH/ZO/hLVdpx9zYDE9xBZHEJ6l6VX8dzdwJTv5dzCZ7fyZjsshL8Y9JDtLfH0K7gTe6E"
        "cy6aABDcNaNujEvS3Uk1wkY92nYKDNWVrVxyYUFC6pFTP5dwH+mNxvroEkqkh5r+5aA8kT0/nMDX3N9+8jw7/Hl/N/t17+fs"
        "x/5hY4OEof2UOIt5dNWrm57nl2gKYtKUeZEDMvV+U3n2H5M4pg2htNPJchg863CTW2zGU7V7iKkWcnoIpyjbrMyUZ1745I1g"
        "xYyFG1PCepdbwFPQI/UQlf0HWQatenBZV4b6yry6m71EgrFXipwm8SzY/sElfCbOPrHuwYZggkm9G9ndLEtd0Es558UvptZP"
        "dyQ/glkyBA7JK+aL8pjRv12xODxl8IQYXQ965cA4Ew/UtlgYNcPyKHfIFIG7CYkIfzG3Nfic+EdJNJhKEWwszEPsH+A+Q4u6"
        "ENHLT0KoL1eP1XprDNmtmTKhEOnQzUTaMYeTzSEjPKYWKoIFoLMfopO7nUocSI5NIbkufHIHO/Ss9bIPzfdywOB0bt7wwye8"
        "w2dxE2enDFstNZ3svS48/OAv+s8Os5FEwAgdx6viOeTFrPUt7pd/QkAbw6Vk7NvikbbNWQ6hMl+WBLns7P6UPdvZPzjsZGKe"
        "QtCLOCxe/NrJxAV40BfPWYubRT3lfpoW7YbETCYiv4g9auDLHj3E7h0WbRylY6H+xMYn3u9Rxy/DyifXhuN8Mjvv6BbgunYb"
        "EvRI4wU2e4+7jtu3FFI40yfkhxDk8332rwgTihvGp9ajR0oRPuIuurhpumEy23yk/e42JHRPbSQuHCAMBoot2aFEtkC+n03N"
        "0Ps4tPCt3YwDxi79wduUeDIoS2GWNuMshUhGDIUmbtkvEu9lulac2G+Tib1RvS1YV52HqElXWKZZhRtithVCyV7v7f8k1P10"
        "FqOBVBUs3kYb3o05U8cW4zbGnuR12NQXlJZkyB0Lw1pQNjARN7+CE2Qjo2w4BafOlU0V6i3ASsP2ZYbr/EYJivcVwvZOIUlD"
        "RRQJ2YJSE8K5Hp2AdrQztOR2MlG0GBtgu5QcIRmEHI9djBdvGUJNmHN/78Mcr/FPPt8eGnS6oP4VxbVLUSUgPDE0Y6qGVCdb"
        "cqjcqJf0wVs1LNdYBp4/GcVYPw0nkUkyZmpxTGMLduqYyZGTweCsIsag4DCDVsOxCg0XnESO4S2NbcmMGQO3luh5gcm8KEkF"
        "qviIC7NAsIDYb5rgHk9ml5e5Rqld5qd7B+AhfMHU16DHWCV2Lh8OIZZ3KWYvaNRHf0yXEOdGtVfaI9xPvYyOOvoRAjMQ99Al"
        "xUi404TBI5rlrP0Y7NRcULTa8VeNX6I9zu68kO4eqjmQB4L58t+NfOsWvnK0Z+lDuRmuHkggHleBV4W62r4g/IdhkNQwGJKF"
        "/a8+cm2Q+suJ7Nm3hR2RPEPghOL6KyHZVPQ4fbvym3Zh2vYzRPYDjZcaN6Uk55MCGngN7aR8lNphFLh6h+TFYLQhptpdHvAg"
        "IdDeDkhpdlR4cIXNqAo+U/xeUCqT6RJ550w3rSr9RRhbCCkEg2aQqXyGVNoytz8P0TlC5syxM58Nl7SgjM+nunc75p8w+ilE"
        "77TIlijRGiNMzmJxN48o9Ci/p6hm54JM4HUMHhkGLqPsn3am0pnRU4Egt2MbGzGbUjTeNiswdjEvBzPw1IPTMFrxEGatzT/2"
        "vn4Isnj4L/jw6iWcmuB3zp7AbLEtEWfvPB+6CVvkKil1918c9NWr2lIP5hzR69AD1H8Flozv6mZFnkPbHJ5BapYZHM40gs78"
        "jnOG4jHxgW9SPzEPZIZsiDA4vmIAmqpJZtSl5xIjVd46XiE8Y5y8PX3h48AY77vnulCbzOjsjPkJFO+kZcm5kF5sX11Bgt/I"
        "ds4SD5NTFUZFNSFS3nAs7eAY9m1TjtHRXnTRXCl+Ha2VCekGzgcNG4FYMmFcOjyRBWlfvf4d56RyRVTn8TlPmplNZyEMqLjQ"
        "Q2qCmLFApNhfOZi0nRUaA2/2MrwIemlxGkgU3aBUtpEdMML9ag5bZ8JSuSJnDDeVeW8piXW4syTyAR9AJW0Pj1EBxefofAle"
        "LY1vk2786Grt0QB0IHGM2TblEbD3qEJc5dL5DbruJ0gSoXDVfMYvlhECE5Vpic2QCqOWjg2NAMda86W8KMT32DzERf6OLIvv"
        "o8LB8AW4kDUA2FsSnS+/ZOZMoAJ4XceTUSf0rUM+yxSYdBx8J9egqR4bkb1FUOeZ+mrJiOUmZdym0T+MrTiZcvYQopmyPg/r"
        "VudJ4ZIs9qRGl9JyxqN6lsFhDiEaWqmsWP+XVy+2RcAGI5EJScm5pzpwScXV/tb4ONBZGKqU6ak2LG9T+2cU7lxpKSRoQOZJ"
        "bIz/gXlSkS0n32rbDmdDHgnNE29E4w5FbjoJ2HaHvYGaShO2iJYH28/6h7/KEjMpxuIS7JSBE+OmHA1NHviYN+gTZozEfNHn"
        "YQ6PRCLW+GuE7WyUAq955jPu2kKJCq78nDRQwOhWMI5AOAgkeXI9KqUhTgbmTwod6pfxc1CUgh9HwgvkRvrnwAqaIaLkDKZX"
        "nA2hxyUnUI+iAskZMeN2+l1JeJ/o8bzMgHFcxx4+n81omoHaKLudNyh9angEFwlzB0LB3EuADYkd4Wz34bV8J8KHLw7CEcIp"
        "CxmjEyNiyFM1nEDeSwp0+R8nMZNnyqovXoXVU7edmH7YtmvNnXBcdyADsuejIZlXByeTRfdww9vai/PzRgSb7ERf9WIEdqNH"
        "v277wlxUaFU8iJTygsTnxBIkDm5ESoVzPfyDzA7ZRyMSuYgadMidLvYN6k+d7NXOLsQ8CMFhK0eRBM8tr0hqkLq4DHocuACw"
        "IvhAHumZWysG5ArRxuB+PD+evhsx7kvMKFRFzqgIcJOqhkWL/JwqjzgRRmOfJNnExRXW9IyeDV1MbgChP4liRtT0PF8KPUk4"
        "M813uSqGprQwsvV+UXpSbS7y5LnJ7ldUr7Mn268OJfpK2IOHGAu/UWsXD2kbJt0ktjSjxIqR8O3Xz/ckIIkz5dl7ZtqxI16D"
        "MLnyTfcAN+PrsPmhThbKo2BX6gbp0AK0ouMCzPdxMvu8w/P1lNoRRj9Msmq0xQMc0aJRg7WqrNlEZqrGQ8uAeW5DAomBup0s"
        "CcrtZIyh7lk0w2N61LPWzOxObbHrJu5z9ZyHnLhedqTa1zG2Eu1GuWkvXMCjJpUT+VkvFowAlG0hHQNd9eh1eOwJhlsxcSxr"
        "mfcoZAwyMY3ncTnhDAIj6VgllPHCLRsTblNrmvmEnM6ZUvR18GkGnVLD+8aFaGxUYx4bR5N+9Xmo6KmvkpNvWQ1U1YDGwg6f"
        "JFWuBcv05HQ5QUrKqnzCgGWcS2qYhwWCriLV8JpsDv55kbQY8wZ9S+L5VL4zrW5shwfCnvMTmSn8IxtOqDHMbGk9qdbCQeXD"
        "1/Ofyg/YdTQwUnvkDYtZMmOMSaIHpY0tRTmzF4NEhAFlHzXU4qMaFz4qxT22YJFsU6yElVVnNijOC41VjR2WNyBYvxdvv/bM"
        "Wk5WB5+Si3OhNHGHo2NJ1Ig/K+QpcUzSd3BEU1FdxzRJV7nqY2OXW0nEiUyPcAmL6EOn9ICyJtFTSK698sDKpksfpoWQyyMz"
        "SrCkvR6s6L5Awe5ACRDGb43wZ1i/yt8eXmfBi55z1rLcgkRoJf/Xs2qDhi1o/LBMXFDW92jB8SKooNWGpacQ8XseySPfpzzn"
        "OGsJW/XkDrwz8DPkyh9KDGH/EJv6QxOvcGtyxayMYPqhGphp5ZQbY8qcqUPSSQjl78bqkll4kmHIzpWXtNxSO0X42lyDPU7y"
        "OZT0RLFaIKzAEtz45uRYyCtxl9KqpFmdLsiV84XZoUPms3GgsMyMtna/QjkfOSYjP4aFQnsMJrZQt8pqwi8bcKOfpvo2aOvO"
        "Xu8cPs+YJoJDjZn0ez/8a/+J2MSf7fRfPD1Q0/iOJIDuP+3vd8gYKd8tF2nOXrBNq2UFh06v8aGZ2MmReSD+eSY3uIW7Cc8A"
        "Ex2glXw8Q3zAx+kSiidN1PbIJ6ThiDTbxJGBC8cd11twBUpLobv3csStBm6kOgx9W3b/ddIFO+3iBR1AckH3IXtoBOe/gOb+"
        "pL6KPxvlJV9Jf38aD/+MXi9mX9gAHxKKTO7mcSLfOTudRJPzC57vYvcHVqo5NtfMUFHeKVe+xhfNXrH7bU/KlUfyTfOZetm3"
        "zK+ZDJvxmGYGVcG0FAjHH1MV4KNqMDht3nsuSw0rgImeFiVa1oIZn5aOIvERmEeizf6RPaDBJBfsI7jFR2UWH2N+WSeRppIR"
        "Mryh2fzEuJx72U8j8XDTp6vmLISCu7t8MVPPXG42h0XFwS5ZUNKHl68QPqzO60bjxd6T7UMJKq74stWxq2zF9/e1oHvAtD1U"
        "c7nLjkRHeNNY9STm0QVuDkV7TiL15ya1Ywx2UGisPPr8pqG5FO6nNfgHz8FOfaTuTteAlZPR0HnTj+YklcffNOifMQtO6t9s"
        "vDA/uEfY6MRS9XEDx9SimUy1n5gPJwHuALPggwM8FKinpjlj3yEPdTY3d8HJiMl542IQtm7kKh0ZQZNp6KuXxSjDXQppo7wz"
        "F0ymSi5QEilfEs/lQixOpS0sjVK8kA4PuFUp7useKW2bpiRhbWRx4D0z2dSOPR16enrRFkez2ZuGnzatmBXTqWTO4LtaP2k1"
        "GssjbZ4gPK7MYMzplPY0T/ZkZCd8zzeF9E9vscPvwOTJQkL5JCsl+rhDSpKsE7o3WV5OwzEkIgvpHBShLx7PtV3aRsJS6pLF"
        "RAU93yqz0+LuXZ7a0dx2l/CbRoWw5QxnGFwZTcPCZoF1oCOzx2F/CA10pTXsPxiRTfyBbIFJgiFIs50OkfpvbuaNbA+n8vUY"
        "tDY+q9tnlAyEFgM0QeK/VfMg3sYXYRfyFeOFCSKXgMBQlz00u5zuMZ+SrgEvkNSD3mjCgrzoTSN1FcPANZkEPUJpt+fKqF5Z"
        "P/s4+btuyArvAheilYnXYRNd/CPmLGmvZSZflUrdUgF74mwY6VQZKiwb7W7FVpX2TYENDObAzFXaHQc4iOYqRK5dm1l7OYUJ"
        "aqjoES1w7hrLlCpa7gRILFEtNT0xbVc34ijYJ7AmouV1IMtQ/4/PYSRqNQhhXdFk1Ulic9QwBYFI6IXmv+A/W0N+8pK+HGm/"
        "qujZOpGpfqtaoBGg6MrnpLwOzymaA+MRJS2+FVYZzdFmbsyn73LY1XU9lBbDHp7bu980EOOEYCFk+Nzoa2l2d8K0lUY62lRf"
        "GPuTmVWHRxQbeJzQ+JpXEm8gbHvjgfoa8lMLnwrbLgV/SQT/nrGR1K1UZrV+EpPPFP++zHU0p+P5Kaz3+riaLILxwi9PcMTz"
        "k7UF1i/UYWeeUA/UsG7jlSMrWASFSus2d700loba9EosjSycXXzTSKJwNIa58WNVsNmOAkkImyrF1Q5nBH0q3rqsYQ5AMH99"
        "UNxTi+ygLwnklSCjZTEq1kTyhSkfa7QB2otGWcpWhdp5gE4yz2EXhGG2oFl2pDZW7E71xhSdsDHBBtyke4ItjuRWqqeqdgf3"
        "r49FYisYGE+W6/FSk5ueKj/KU9VUK48lTpuyQU6i7r8HUshnpSK+fIBnKpJLSUNqNOJ9PLlwXlKvi4cmwx9VZQ0LlhvCSk+t"
        "T5SwgvVcjawSh+nZiWpHxj4XQ7I6Z09n6jidDUepWURb7dZZ1vU0SoMJ1Q6swQLOB8NEwQntmZknI/J0C7WfaZSCOdkT75ja"
        "qPRkoDeFbjrPvD5JVmEWHNrtbgiZXBO9YjsC6QaDONmtC6YMZE2mDogAej7LJ8zn6ChvqosLLmetMGPlJq5R2bAbIuJTZzpj"
        "XIiMM1NPxoYEFGjY9Bz5Qi2qUZxXsZtNillIGjB32Sm8pSHZZSGJJI2I2ye9brXDd4sIlt3/RszDfxPzXeuoiWi5w+2Dn2zA"
        "klohoe6tNhAGkHkb6Rq9TgH6QOeiwMfm6VPeyohmWLQG0mWd0k6W8J4kZeK4oykLW8wmaOuA25ZfdQrNrs8/SDirZoHYcGE0"
        "Keh8Ej2xdU5PMtNLSE8DxPHzaldEz1a6AdsUKhG9v9L0AIw5eQqbU6bj0cOH2sXy9rElKwkxnizoPZUAyv7+S4AzVPRKzcsJ"
        "kIO5xbPZHjmH4Vo8IZfjQjMxXNAbq0/TPEE4ZALeVv45po4Qhm6GlyNxG0d2wsvgtwbdupUKTZbCE1xTvAu7k3AKqGjNVV3p"
        "o2NYyHaaXY+Gt7PDjQwt9coSaXCvlqTS1ueFUhGkbhFLxRa6RsaMWxkzaBBmIsSOF9ka4bNTI3oGT2mh3k7tnHi2F2o2CH5P"
        "iXCCb68oCajrxNB6h+ibxpjjiZJmAGUEA4dsZPNvSlm0eDoD8yhqEFqIjKJUkpMB6GdTkLJKakzggjwTKOma1ZQ6T5NehfsI"
        "0kPYyM19UOf2ZNzEEqFfhbuizcrKX2lFg6vlQGwiAF/J7F73Hdt1WM84+yBxsZIuxBDntwYPtv0QQvHtxJOjcHw1ZmQOTedw"
        "gPu6gHyGtiMuFZhDFgJmGUZsYhZIir2a2VTwDjgs5FRCOC+/09w74+xGOjX8BaGvptAzw9hg9FXVhNKIPXIp+AaiTfwgN/3S"
        "VJ+zi8yjKfJzepEsaFMw1SycqnDkiiBhsWifOzgjrJwk+GiCstGQCgN2sv7rz09/vMWKZszORcuEZ1kyDhLPg7OV8m1eA2Qb"
        "4kOCnnANKzyO4zGSc4OZ3AEXtQMJokqQsWDB0EaYUiJxIXSAkT1QT2Ff1ZXoRnl4qUaI2pxd3dh384heWcoKs/dU4zYHocWO"
        "iciIE9xEe9GrqDXlqohZJ5R2HNHqUGA1doNbGhGO7xng48b6qcNVOEStRft45yxSSX2y03PhC1EYyUM7OgU8bxh4va09WnjG"
        "nfTnh4P+7hNG9qWhzYogwp2JTIYgwKnuO2yXB/WZgDbssNVx0+BAnFx9jcq0bP5xJQpDbxsTgBfHnwG5ANJTDdm55rYWzBrC"
        "OFWUYg8jKxyflQLwdfL7f+3v/1pKDynFBvQaG6agwtom4VJP+r1bAsHTSJDSkzuyc3qBYaoPS7UU36CM52kpzYzhWZ5b0tN9"
        "C263wLkY5y7naTuAU5t1D/EG5S4DelA6CeQ26TpUas3XwUHAaCO3Oi0YMcc8hI4nMceomlSF0Mho+Lcep6G3M2oB5LM4O0k5"
        "OOtiKkxEpcQXwgypudSiWUOqVU7u1UQYIPigTs6KU/QXV5o2bBbgA+0YGIv60hkjKcZShvE7hpsQEUJQf+l43pU8IoDcNJP6"
        "2EL05lsGfbsNV+fHMG+w6IHiRz6xflM7iWuk7ZjjZW4ak9sIzTqSRRJRbi4Wup2ppydEl7zOt5h1oBnrHAmkpMizSFtDIkYz"
        "hyzrcU1MV+HUoD84a4YAf8Zh2XZG/KYBbpWbwxcrPRyOFFyyFe/H/9u9JMiXL2C/nXu8aQDSR/nrK3JW/qLZu0zcDKlqxuvd"
        "eauroVjLStQxaFGavc6LhMrbfnYVy6uI8hQ9m0WSPIeYp+ljh+bOsWQaJ8ypPxk5YzIW0L2Tmg+KCG4PUoOsPmEaefe46KWr"
        "79uq44tZR4YACfUwD4130si6TghSpiriWw/tuctRs8ukP28aR80QgpTyriTzpsyHLW6J+U2FfREfyHHHrKSjqtxuB0fq86F0"
        "A456A5Cs8VmQQc2F13jaFzyqnR/6NbqRGjdXjv4VR5raRz3CUA7aJHuDYTq/miCgotZkyCiwW9ZSRMa4msq3iSZYz8b9nCE+"
        "oek8q2sv0viCaw/vfJWlJlkjWMgXgldFHtzf3pfIW/GS/vxCnBkJFaC1tXQAbrZCD7hwMdMYEOo9CZXIcjJc2Qd5CW53YTUL"
        "4IthLLOn+BAoJFcEQ45TtrqlQPJBOhjzjiPQetSvLzisLr62VitgxfIicYBMlvwCq0vZQT0ugtxIBkpOE0IakAsUyB/uZIol"
        "hvmT2lWo5XUVAOL181/lVJbYFrF2gpH9tIusNDOeBBvCIciLsZsJjJpu42bHeyN0WXg6DeKMlb1B1k5sEbrzFUcM8z+EMYY3"
        "QpXanr6V4LKmnGQOwJEtrhk/D4IOzTgYCvLxJDJeywsIrdcQ6FhhVJqdeJQZ2wut0RUDJqUWthIohDrRrnE+FW5rXS5Aqymc"
        "vq9Xo2qeKtmtkJBab0iqcAvgwTmbUAwY86xXzFbNeuzW2/9rrhq7xGhF0uwC7eO4c1ur/6hlS3WPLXlh84NoEZ/Era2GKUwO"
        "DVNyVY7yze8etj+peg9lg7A+zrOcIcH/zf3tO7dd7rmw5bVtH5dsWWJOULshu9e27Uxg+wFOhNtsqJoI2wTQmPwAmvON3lip"
        "dlHG6rqFE6w8a4d8AiUVmnE4KXKP8DNBo4iupXgUx4GpbAeZpw4UJ8Vm72UtjL4T3P12EraDJbcE9yI8nAA5gcXQ0G3QwGjP"
        "cOzbCevZltPg1fa+COUs8xIZToCtM2mqkOUoQh4VI0JGU8vqvc6nGl91EmuRxBmEGGAAsB6cQLeoI334RU1HeGl8JzhyEJwW"
        "2qI24OajcFAGyPNUeVAeh5eLOXRC8IC0pIoGqXN2Txmeb4Gr56H+xmzqIZABvx1ytLDQC65Wwg11dSj2RS9O2eSpB4gVT7E8"
        "XFNVaFeI00WTKk2MHRVFY1Y/Hg/HjYJ+KlLqDENeXpYZoYJ/sMYP9AFSgHQTpwwhrtLJ1r7zmC6lHEcY9XsU16Qqh8Pt/OLT"
        "k55GjosPJ6piH0ecH4JJDq0xC4f1t1BGBVWtOeS6ikONdRk6AiF2hbeWa32JocYaI97vsQauK6YtZHZR7hMDkEdv6LRYrMLI"
        "6xD4IbNVL1OURYl2Y50XJGKO3eYOiXcphqrc49WOOJIWmFpy6zHgx4+Ej+ix9QomjWzvmVpNDYb1h1+zg72XfbASSTXInu48"
        "XZUuSudXs8VDliE8tgFAZCB0z8oJRK10y4yuZsfnCv07bqTM3yeRfr2j4NHRzpcMMS0EBRQWW99uYoByQG1kH3I7g3KeQK5p"
        "yQVp7mhj81HvmPdW3+w31r1ZpqHv791TVIfX278m75zaO1kBimeGv4ODoobnDeOHuHx39Wr9HRJKavpMfF2p2GCygQF5fZl0"
        "EICZuLm2zMUVzm1Vy9ptd44NzR5MnMi1bdlphebKYkDQ6ISov3b/V8IlExZnErWGIwaeXfKEKRO3Jk10oHsL1p3PSQ4DxcXC"
        "90a1OtltWoIe7xHcK5zuLYhGHTdft3tJvDsdae4wCx6fMaIJzAlloO1lV5E6bDc8BD1UEVv1pJiDj+/WUm5oTuXzYiSylZwh"
        "k5sEEGnFK2eBCgs/N+LR7hWNEIu78rjxUgJrqD1xBi+EokTfZFZ9bhRSKXWclbNxXIRQWB7DitexmGtWTT5h9o2l6NxYAOru"
        "zFqCbiXiEpzLJhxvBIu6ZBa8s3T3Cwt/MqDZW73XiBe+f/B5rr0q4eNpFNATs/bez4fAGPmhrxynmVDd51r5J3KTkt/4N3Od"
        "p/h91AG3sK+SbU+twVv1yexio8yt//YY/wif0b/QPUL0eGlvtJURN0v8QDdglYO5Tzh66Am2dpgUd7HNxIwkHADu+6MwQpO/"
        "OSRwFuYnDEETQR6Ji4pu3bhXW8qwowZLTx9xfGyL2hIZtkglMRVK5AZpzW4xXPJOsi/p/YG4M1k8OPsmgso/evjoOwnP2tj8"
        "WqT8Jy/2DvqDn/q/JpU4zJnBeGZ9OKR+JR+vYz4Y8T+uJcXC6l2Mp8v3X/y0f//30I5AqLCV08uhXMXv8uHaPyRv/eQhNSLY"
        "n8xaAT94xVjTfCJvkAP5AM/K39dN3FHuR8+SfRiFOETo1xDh9PPCsHgCV9DbttBBDQNknRJkOXAo5a8KDMNLl1SLxReRJ181"
        "2wwXZM4k9qCkiPNNpNGr6paQnVm91CZlXmFTYCa6IpGPhbofyFaQ/RJuL6vXD4yv6RhVyT7qbWxSftFvG5u9Y22C/fJt5VPP"
        "mILByc1AXhqXQAIHioHCKzoQcQVgVabzKQOgYUWJXsuWRg1AV5OsZ0XJGpvH9lJtQW1HkTedrWYDdtwCX9nAcU9+78tpIGqC"
        "4Ww9NggLq3TUlRqP+YkU11pIBQ+ZbHKMGU2SwjBKHCq0RArGjAX8VrCpnJmUw1wCuqdqFzmVdoxPtWz3JE8BzNgu6pz7/jTe"
        "bixICNHo/1Qp4BTvi/v7SJs7/pSuu8xwKz4l93troYGWVtcyfqyk1IGcZ+uuneGEFa0rAMzL+cslDtaPsq00j0gVbtIOIK2K"
        "7KNGX68JCHeOJSGq4rWrWWqOh1MqCCpi0mtzxToW06v5TCJxhK6brO1nHvVG1KP9gQM3WjfxriYDeUVEFEtNV449NaEsp0Rz"
        "WuEBR8erZyum8PoKMHyj94iBVlP2NKUpUqxNYdH6+mG716hYx9AAKAAzuyII6NsfyOvZOAK+u+K0bM2bb7oteelHcXC1/3tT"
        "A+rkuy5jB+iF58WW3LzTPi53t9I/zJRkLIYe1vRPN4J0Tyj41n526W0btuwJNQveUX5A2FtKtkfTRP1SFDBRu46dJtFtpUjr"
        "eSsR6Us0WmFD9UKzgc5C+KxQ7vdWGeM+4YzVbiGor6LQLkIEM7G6Wgo8LNE/TMqeaQiPsX8N8qe+FGpmqCCtsQUgPEZVo+ov"
        "4tHn3gAsrkCkbGa/Fz5S6GeLQk32TcNM6MG8HooZeniNoblqeG+5fp/MGvLNdJrziCgcUs+NsC34ln0O+0O14TJV2BpGQRCL"
        "M9CpFiZ2HSlRL3LxePBMxLhy3c7+LCj/ysVIBDagFU7UrmxFw0yzRhXqp0rOfIP83s7+lH29Ssg46IUTl6suM8YOLcdxrD6J"
        "rYIOyBahY6sV3/RnFE8Cp8Kl8+R7i63ysaT/5+12r1YlsHkNuNClebadkTIczlRrRUY6THyNVL+4vF4KOTlimfceU808OzE4"
        "k/RwloKBUxAxNTVeeuxurxS7lDmNWk3ipj6kuMpJt9Yz0s320cPjKr2JN4MPfspaH6SZT22esdoWz1UoIoFJ3t1lYjMbVKfE"
        "kKBjc75DDSowIfq3zNXQyb5KtDyqV2VPQekU5Vu6WsZ7NLFqn4naz0g2rfs7dpj14I3TI0+MxFZeRkNMtVxQHqDeHSAdUXeK"
        "qG4FMj10izEYARBJHZiataMo1+0EeN1DiXIvUla/vlZJ0urYRVv3KeYenEFrSzWZrao3dRFummMiW2FS2l0YMUS6Fj6brmHr"
        "UPI6+oJRKLP/V+Qn83OyleKLImeinZCXV1Y+vLDlGpyryL62rijreja+6NkgXoksykzCVipGl/esNfoh0dtcCDLxkrHQwKNs"
        "fuLha23Jjy8oV7b/CaDirwMKtGdPIP7hN37NYP/nXVT63D9kVbYjKQ51HGucBB7jqLMoY3cyOs+BXA8QLvwj+lLjmWSAH4Qa"
        "XX8IzBKhTAODQmytkWmfja3mbSW14swg3lqKBzryrLYhCoZnwrnyGHbmrjqFJSQCA6C/T03qCN2GIf06GMGJO4va9ASZK2Kd"
        "XQZABbRrnhs8AJVLF8SOmhsKIkCYesGTXy65wMas6pkYDpoaDm7Bpk81X6/pwQ4eq6g4gAsTQOgkGCt/eGpxJobU6nUH8+hv"
        "Uc8BggkSK8U3McXEWMRMN7bOkBivEiJwvm9yB29Z2bomrGtiH2X3WGdG4ndaDocnntfFRcIhSuyK7JMRPKJhy1OCmGAPtlnP"
        "WSwCoiiuntSMRp/CZAkhbN1dta8rFZ5fsIgRW2JNErxclNBBcXOJrL/C7HO1DRhLFM0QPHD9S2rFnUSi0bdLhrUNvub96xuH"
        "jwATHHyXMozBJeu7iARUWbnaKcBaaRewAWy9RAXcXDPqibzyMn/fKr2sE959iq/tO7ychOPqTLW12KF27MZtE07dJkizxiUg"
        "p1LTHBgfEYsDUTVKOliJWm3U2jmYcVpqBR1tQSIsnT9HRKXE6wYdRahEJBkePOolvPAYCtXg2d4LAW05CJV1PgRrW6WD4I+4"
        "pyRJ1nDEvARaH5B1LjPpsOKOMFZopLtcM/zoJjHeZcib5vg3zqt+BZs99xo4B7ISJJG5lriLGAAiVK4y0xCnau8KnnvXzBJw"
        "T8fOSlSeMGcrCV72Qw0389LbN0XFuOiMtpc9fL/5EHFHzkd56SFAVqx6gV559C9y5aVgDp7qDQJB1/yrqJUze6D/qUb4orWp"
        "61Yy2pxEnPj6UbOiImkvT5kku6IFWaEB0WEnQTPvMlywVcMITpZnMkBtqqsH4kCylJAFOpDfBKK29UjCgOpUKXsIAo+gDcjZ"
        "MZl8/ah78FzQJxVa9ZWszOvWrsZuoD/qmOtkMoHSNk0VDy3z80x3Vv1+9xWjDRZhPOH+0u2OdoklkwMBhKH2VP8iiDbyNiZ7"
        "Nv8nNH5ZRnukEhMlw/OHxgUYa2i7Zg5D95Lm0MvwTGRBk6IyxFR5hlyj+Kz0V6etrb6UZH/XcVLPrlvD8iDJMO+4BLj3Cw1G"
        "YeMZ6xKznqQhiPgxoAJo3EvCVsvC3SF/TEOWxRp2H0FW9rgnfjw24IEQDz+3eHvNr2HkYq3W48I7lM9ay9jd7HKJKU779h/w"
        "Y326mxIrw25BBdDSwa93dp9KBAgr6CZVp4euW9YUEoaUOR4uCON8gRCRRWP76UtBWkIgBUvqGmrHCHD19BW70dXSImaszsOz"
        "IR9iBDIfACzsOX6zhCJvP2W813QlprJZAjs5SUy6K3eGsAGtu4uw0pCramiUDjeqbghav4mPBF2Y4bkK4Vxt2bOfGKj8uApS"
        "HMFZOlYTYW5ojwvD6YS9BcjfKw177ehpAkuSFi/KWgG6qt0MemMhFDBAIIpGBq04wjoBusb8Ja3d3wnOw8vflVe2nVhqSu6V"
        "sR2qbELz/Qi/qn0MThbF79nw41QM8jkqEj/640Ov7i2Eo6wUEzdCeoSkA52ceFkOWjsthFALh5TijeguyE/S8ud6PmsvoX2I"
        "xKf7oez5rN2NIg4NOkrLHaNkIV9uObOZzVPbhEUllCxRVrmYN+rcx9uvUSsh3H7U5IuQ1eAX9JVJpBK2NXfWn3Behe0VvlLJ"
        "uQ6fLsoctBzXW24vK+32r6wVb37l1/qWW2eMOqlQ0gdCnbQEAUSe1Nf9Xtpvf/pdPdvorImSFotd2pL1TZq6sKaw+noVADFn"
        "saQN81QtB2Rd29zUnUAeAbf1i50R0Qa4GpFXZ1wNuYIOVqVHkEykaehWQYyx+rNpevRwT4TC0I7PzOoTJkOf3ETcZJeAY8Ik"
        "eSz4l4BtIbxTu4UCAuNTulifwXT2HJXGYQndQGiTQcc2OxrsW8TAVDAybSHeJm3hUUMlPqCM7441a9O/Nj2ZygCFIOVaqV5G"
        "lxajaQA/l0De8vYFXNmCoJdXV+qPgZNP8wQY8WbFeQtLulR52sJ7Qkm+4LpwkC5z9WiwLtMSA6Mg2z/FK11wXy5QsMDi2Fwg"
        "2KoTLqKBgSlqLS9PbLbsGqNeYsTQW+q2nwDizVu3+fyA5goxwtyWZddfu1HXHN921PvjQ3r+W4AB8eGkFnPZPXHMFgpgw9Qi"
        "L8EnCn0Ix0IxCMmAJXWAt7s2LRskKYdwvygfG2xGw61DU+ADWmFHEwuhGKzLumhazYPsvhYuQ+rgfUtDlJPCrt6Xw8Fc62r6"
        "w5pWbIE+MruwbjRqHLTUUnqfg5UvIFmPC08GkvmOaQ7Wctu1etWdt1a0bu+JXVjbkzUVJ6qvRc7HJ+id7zy1QxIm1DzABlyd"
        "i4GePPUKOaZhjEOpapHnmuuXd12lPHMgqpAB5nFhdgJHb/JFKSsylVEmIoqOTPcb+yg3afJH11xaKl8/WBGW6olHNkMi1EJh"
        "jof+DFHMYvQShBd9F9yPYVu0ozM3hPOQB9j2Vxk/fsc8JDKHxOFsfnvcWFGgYpiEfvpvW8nowt7T166bMAILqkRqL6sShD7f"
        "LtmPjPN1JahwvkT6dKupkwG2E0Ik+aYQKBKC5F0qbPkHS7fpT1hZ7tgC51eOzj34pFEmChVWS7DIvXW1Du3wVDAyWMsm0UxT"
        "4VJUhomxLSa8idpmxcqCcNjQUdjY4kS+BwLalna2u5gJ/cwvW19J0d1TomBFKlIkSNkZPqUtuUkvlsJq2u2j3neJ35KD3YIU"
        "pB37lH2QBzHMT1giyF4f2Mx/m38iZ9Y2nerkFrnj/daH95+ym60PN59KUiD6qQm6LieVA7VDBx6g414qUk+A5Fl9GYscZuGe"
        "ynvmijMvZ4nClFs83MkMmKkKl4QZUbTzcuBnfX9kWLx568P97L5OqT+fTOU3D48xMdXTVO7UEl3DtYP1Gl89VviEMRIoi0mN"
        "54J6yvXKSB08YG3LfsPKkxTkbnkQzJD3JE+WdjLh1EtSaWUf/hNcfC9mjrvWswJhEpOCAjwEmxkPb9K8KwPQgO/47Ow378q2"
        "+o4E918ERslxOdzb/9Uceqo8OtRKxLVQdT2fXKO3gHFAjZMF43Nz1G6jJVkf9gzuoZSMRxEImBikcXE47YrfcQNC93w5GSU1"
        "GSkq96QxqLNeB1o+y1Wr3aggJIxCZNExt1kH5JcYPa8x+9KYSg4oNNIJuelQE6am/nZCKwpnIMKv5qJgAALqNCcO/ISlLZ/u"
        "/Ng/OBy83P5FeIwUXUv+s6ruNK8rm3wLVciNDjonCZaNqLpW07PwZp/DWrOVfVduVnK+Z2eJ0K/pW3hOKDxJjFZvZ9sXBwTV"
        "eLn3V7FyvNoOfd581GCejn199NC+/tTvvxqwJGuGQBp/d82soN2eZoKZMzCkYcgiCLj9X3ek+OzgmUB1DxirL75hb86KpMIe"
        "pjkR9SvCGk4zrRksXCS0eSCl4Ghie/gonXWzrJ3PJejvdITcdjW82ZRdzwI+haMLIZyrgdYGBz//8OPe9ouS4Y5ecMYPiUI4"
        "ya/orJgjCOTdKGmUuPaO/Qn4ihOEMoFhPFdwFSMDBezRzTAqXDcjrVuBW5BGz+p5LgPWw3B8zrQ5iE6DbZ/LFuH3ezgOWCxL"
        "4b01pSPhtAq+Po5VsxXzyhJZNOvIFXA63wYmnqhvsEa3Epbb3O8/E4vZ06Z7YVdNsk1zUAevDtLC6A6/7SGtl+rpR3iKY+PZ"
        "2As5dqgne1srafG++pY0yfa2NuyO8LQ58nVMtzzH+zDFpfGHnhHSDe3B26dfrKlKRLguestd3DF0Yk0gxR4Z7kWJ4KxSqBZx"
        "43HIiBKJ8t2UIscab3YftffuS5tqF7F52QjZo8tpCSTH8KYYlaF0YpH+mjfkiWmt5ua3G4+kSrOVg2ExmfffZq33/8L+23va"
        "IS3DIhv+fcmtoW9sJEZC58zcLab5aAEJ3Xi+Z3qxLLpmrUWLjwZ4JfXdHVaqptie8SdgZORzBZNwyXdOKZ8LgH+OKQTXaTz3"
        "JHlQA00meuRYUSWbN0ttjfLz+rAGIozLe8TuwI+wVhRftd4MH7TfdPGp+xXSRNkAo5gP2lW5jc+V5aOV8AQX4E9mQ4jmsqAt"
        "PtYFzvOVhAW2O1l64VHpLXiqq8CMoJ1Wwq3an3mxvTCYYv7Hm6Oj//Hm+PirN8cyOjPG4KZ2eX61HDG5rUrvjTKYAPyN7JXG"
        "3UsZoyZCG8N3JK/oBZWXbxtOmQFURhRep6yWXG61L/qBxqHwo2+irVruW+rR3OvU4YOkkxwfPTqGySDZkuGXr/mLtVUxfvk9"
        "myBdXfP6G745hvi8efva4W6Xoo+cgvzvCslvWkZdjfp4h72CzcHtF30C4i5VJY+PqyKncpGMn9iBZKvhho0PuJjoNQg7KdiE"
        "MKcPfI3Ftuor/yxF5dIUuBXVQZpGL6TY0Qft9acPbDNomUJlH2wc2j9f87KBw8KnVd2Q10YJMw7XILy20js3kjvLPYSQwA9H"
        "vUSutDRsESbF1aANftJo+Ci2UhBpN48bNWYcbXGjlUjAoQtov907LmlSvD+Y+OUMGdiWbeVmxD2JQsZKQkEUr8y27Ag3FSys"
        "7xM8jflIo+HhkhA+rscIK3rODBiXYMzQqy2tF/K9WPTyuddsVjF2TrO7M/5rgUa6PoH/SRy+Fgafgycm30/iYlIAyd23dH2y"
        "IipUI80Z0p5n/4fc2xY3jX39yK8SVZVKqTadbyUYkoa3orWKvCKxjp+XGnZ53IYMWNR8pj7BBF4G5ojxIjcgeJQFYBA0XKkC"
        "RAlNSlOKgiJRUhNWFApoDO6nISZcojXYKoWCBppLAVGAgdOqbyIwcGhHdNT5WHAjT9yXhproC6f2bQQDuQlp2sWgILi0ovmo"
        "Akmg3n+I4VsW34Gr7WjumimEGOY5LC0S8BJTFe6pe1XK1vGIwex7URB2uMy1pR/OcNBo2ciqSVWyZoT/SbmJPAZeEhaolx48"
        "GU+Io151ncAh8MNGKy7sxspqyj6vGDWNKk+W48lwoCHZaeaQyaYlIr0NTCjL1po4vyJC9LRM79UdsNoeWH9MpOyw2h/sVOHK"
        "6iNn+ZimrPWgRDUP0dAwuOLbbnmQ5VOL8aKS2xkUrVtdZiG79Tbgk2DGtmEkTlg8Lac7gEJeIDjk1+xwf0fMMYA3TvWspD6n"
        "xN1ruij4gZZar/UUNeFQDRiiYoNIoD/OzC9yRm8Fe3W08YcIMhKoN5nD2l4LpJIg6xGTxbBWft37OXu+/dd+RltHBluHnL+Y"
        "w1BMmufaY0NSq+36KoqiI0MZqqZistScjGGIlzZEJqzGYayMkBS8OrajpgxkHwi0uxlsJ9kLDOTw530BcVleoeY6KislU3pl"
        "72PKMhotAbY4oMr6N3Fj3wmdJRJe8IC8RqGl59sH8v9Xr2jPqyDNtEN0Cliw8YCjjZKR0TiJ2gzjTb3yXcfO1Ox3MLayrdIw"
        "Y4LvBu1Vxh063nfEUpBEJ8o+vSSeMMyUKeMan76mwX0145m9dMrUAm8sNKTzAHSdZsutmAKwyUpS48Jd6SrAIlCnXTvpzcjj"
        "6/fHkUrRCQ04q6m5136KtycE8jm4pNB+YNV1ZLYrosvT7Mne7uH+3ouDWkiOGp+YN9ns3OL9cndX0puyh3NtN3paYEad1iLs"
        "ILpMIsjGl6GE6o3WWiAca+06vNp5IvuyL01tWtXXUlE/wJo360RoaAWPIJDoAaRagX6uKAVVEvsMXskaF0bA/Put/QaHlL6k"
        "U79xy9QVFFQFuEZRP4gB8izCJCeBF2NK3F6GWLZtBiLsMVUMgJTDdDJKP5PZcpja4RXippu2HiwSf+Jjf+5+9f2ffq8fzSqB"
        "G5OwkINyJ+rAYv4mXerGsX0uXIoicYdy75aWxsLp2mp+QHQwv8/1wqdmSaxUUfpPGueGp/+0pdcq1oBcQlCSjL5Wc+Fr6vDZ"
        "GlWYEFvyopUkm/pBHumb0Y0HwQZQN27m/nymh2exi/cN97dk9YZlW3BPRp8im0xKzaCDHcO/IHQhOqwIS6V7xCxkFWlWVtB+"
        "ThW9lRdUnrxtmh0ILq+ZYwfgkjZD3aPlZYvO2nKO65nM9sIUu2pugvqGDU1McYTn1oaTK2NPmrVhUgFtLNoIYS/B+6yRqmZr"
        "N2Fu7HY3NCk044noq/yKPPHN0XfK9MJ77oalZtMBK2XNdMhlm4zQ42Tm0rlFA96b2OPEq5/0zt5J4KOalyY4ZWWi472KY9Ze"
        "GU1MhzCus7o6JXwUxK7gRsYEAKKbLqARs1U3m+31dobSg4T+brIoM/59WPNgTOStmXezjvjQJhLLtiAwBNx8Ik9JTJB/ZQGm"
        "WvPDtiGnn5mPwhqNENCGq+6VROTHiRtmYsYQQqoQZ6xUXjfxut0VIeaI147jvihBGKpafBQ0eKwFXpBGmWBsxxY/rbA07EKj"
        "HF/kT1YOp6rSfNTj1EXwDeD4WbfDJNZmLAcyqbzBOhjRPFC+1ZuUkypVSsGm6tF1D/lYulTakK6F1dNmIW2Wz9aq25/Cyp3A"
        "HnOEIJ/jTljBgDQ0AYY1UgMQ4e+BsRJQJ8aU9yFo1UubaBBEmiC2usAVdmvBRXHHa26HxMvIoVm9etMsG2Ra71NWeeNf2tVT"
        "ImmCPmocyC3FIyB2YRVowjslMCO2cEf2YHIg2iRvZTr/LUzzVkIUXtksN/zJ5GIC5NNs3wU3u/y4Vm+2emnrUfPeb2EcW+Jn"
        "Gg+3IvfVNgBj0/Y4w9qFWjdBq5Ozfk68C8mLSFG1kVgpKeCuFUqIF0uEsO6lcdzxQb13UBp9cQtsJxgxH+mWSM2u3azifoa7"
        "t+JNW7G9e7IfgRj30CrZP/ykkdzuLG3uuA2HAPpMpGlGQ7dijPTC9ryHjP+C5Sy0zhTz6Rchmp6lQTcMmaTQqrOyNRwShyXs"
        "uHettXFwhmP5JXQiRqJ3sh8mgOeet7srMxNyDOOQ5cqdJ8Um3dYR+9rukmCwAfddMufjUhxfe/XIn48FbiIe+YEX09+3tZYX"
        "lw5u59t4BAcE/+IsLiEudhyq1CNgi/xsFHIkrPrXADXmKrpRyXdyWC7WDbYqqukwLSCGJkzcEQX2a7DdzT/C1IGlboVqBCwG"
        "rMVEcpZmPhktrqHe0gksDihNwZKwZL7qxfJiahAIShB4TSqIaSBVgRQEsbBJNKrk/Zkjx2UvJrV1VvGWzLhvwEqKDGFvIU75"
        "BuPXq+VFRcRuRYSGSHsmKwfAxxBNxu049arCxAqXO2LO05mm29EbOaI6JpZB+OSHre97R9mbjePv3wzbHzYfdTb/8Ml0RKOL"
        "RJfQeRZZA7wkxZxj02JRYWrnOWSO46o3X1brT+oE1Gba+Lr5x8+42RezBQG3H5aAnaQy37AcsGuJ70NvfBXnaZz9Lnu0mm46"
        "zL4Saa/m8sZW9kciFojJ7o9K1g9Lt2nXYGlLh6pXf5dtPqxs/TvgNQ36L7d3XqgOD9+eWJpliSSsoPjLn/7car85enPcedx7"
        "07x//OAvtVffdOsuf3jUgV45ePUc4QCV1t88kIU/ejN8A7wBIYMP/9L59GYY46uAcb8gGia8dgPmxMdNnCAnr0RvC47QSApA"
        "TOCYY2KlVi29YNKN7Zqp4A9JW/9mVRdroNgMf1qt+VYbayOFk/K0W6n0FPBSS4lDvZC+ZBgi59gGKWyq7sC82t+xVwIvVypS"
        "sOHQFuqxsrqN4N9o+qfCYHfMMip2UbApRohLxUAUE8uvRiEfqQhgbVWAtmTvIlhpwJARsR7xr7Hs6KeLsGphl8Y0oadm+Uke"
        "TeAnlgqnq9QXeEMtB2DWCdAm4ovdAZj0sj4lsTq/zZoukERv78Itw2M7SYlgMHvm8mifJ37ApSEyD1QmBV8qMcYj3xChXXq0"
        "I6fILxlrof1g+hrZ6VG3c/xm+GGz8+jTf/dH/WRtWwzQZvbo62+yb7/7l+4f/sgCHjg7GxVMOueS8tJNlSl8PKEunPaAFiGd"
        "FFuKhAzWLEVpG65WEAZ66ODJ3ssf9srsQm9kINf3PQDdfjSb9keBsP1ION2PklTyUSorjOYfBejwo6HgfgT27UdFvLV49nlT"
        "2pCW3jyQf462N/6vfOM/Hm788fjBR794ZvPYfqARVUxhc74kABDDRLihcB5znSMmr8P8NtWDwR+O8UTLbmojRtn8a9TvHNUO"
        "KeiQP27X4sD54iSrPKU0Qd1bCOlB501x/ABVaKKKsGqC+4yu4dm37TvgEK8AD5eRhitIxGnMQBLaNM+JQFDBydBYgQhODBlS"
        "7myvYhSv+2UljoDSpPddl6oTOmoDAGxuuxpxgMjJdfEGIabAJWrMJyMLolAalLaI3F+xTHaqpkozLcBOT2MBGjE/K6q3UHHT"
        "xAgWfTaGLkVGxg5mHPUVrPx8aSUpAtrMeNpdT2tl4ggAkjYKETcercLPBMOBWH9LhoSjzXLMk7r3E/1BPDCFBD6Jb7AitKOo"
        "Uim92XU2tQ2zgOMBY5aEjqL9GDiPBN4357Ti99AzNI6BL2V4evU2eJzNYlmsoMfrZWXikqn3an/vR/FuRZ9GV4q8gO666Jxo"
        "BRJCCYoaREO7NWxUBVixQ4kTP7jFEH5mb00qNzKI/8P9jmcnhWbabtIPIZXl/uvltfj3sdsbabdDYwMtmTLYfrGzLW9jmx6I"
        "qH/bjVL5Ex+nlVq5dZSWQ+xPWqygpFg9hp5SM2prlGNuePSKeR/cYiO4WaApGwi/S40rLy6C7wa0/Zao/KV9oC5iGs5UIq/i"
        "+YfmB3w8vgJVf7ziSHwHar+b9ehzb8K5qJnqqNJVuHkmIUT9wd8axAPaXZL15nW/S8Gv6ugi/GKkgWj0Gh09Bgpucc+1KiG8"
        "W0YMqW9OKHdL/8TLsxNRPN8REGCrWpcl+Q2z9U3J1mYLuGV/Kz/IBG/5h/gTAj62gjU+vgjX8QZgXqEcXHyCIR11j/AHPPOH"
        "qhFQKHdlJIjKXLEWqsd15V69rLMfrwILlYV0qvOgRpktN10nT/ACHoDxbQs/pI/N6h6ZwdQX75GObZWpA5cCz4h3skr6VnVT"
        "8GqpRS1zvMX7qnfrb7AKdtJjv6j0AJeqk/OWFqAyI+skgrtR9FakeujX8QskgeUVofIVuqCJFAn8nVv1It2K+mtFEt8Czt8m"
        "Sv5MRfvr+AYE47NPVffY1+kQRXCojFCu3DIa2+58q2Rf6Xsl6nDwehvJXp3AKHDC+MdqDx51H6Z90BTXCl/hxdLqQSjdUgE4"
        "3oaL1fUIdSxKj8MsuKXGwYTa5WvpLkH1kmVZ2RV6ufoiEXPkRYonMqAFanWbebm81SbtB6/7lMxxfrNyt1wr32g8MB5w8ApD"
        "o1dAkqjKdBHdpLkoYJjdWu3yntctaaolWYSZw/4vh2YiYOFnA3Q/3VhszDcmZg4IJXWTllLIwZ6WsQh1LWZnhjNVeNGWjmO4"
        "4E3dhF9LV/1E5xc8Zx/N+dpkE820GICpUNg7D5rJ3UEV7aTJATEX5Cpq5lE0EpiBRLRaBROTxitrIFv51d7O7mF/n4giiBOC"
        "pqW4n+iKWbhXioWtCiGeoWAh1Llbxyk4vmeTN832rTTgeYqcgVsDHAAEpu9RDlvTrM5QuV3WPrmlXQUW04aVca7OV8ugfTpa"
        "7ND0nfAK4McktBUrAzkiUAixcuQfBUwYO5oQJq1jULsbIcUsJiXBhAu3Bs1d2qhPuTBCLTCg2IGFmt1UCBwvIq3qG1Nxzw+/"
        "CjlfXQVhjM+UPIRlQYy/lyQxu7L56OE/OIurxHa/Qmw8A3rprL6x+gr360hDkioGyq4V4qCG1DWSRS6X4ltui7q5H1qt7oCW"
        "OsJoANBx2mEBnHYLD6nt53Cen9+hi8LX7tA/trbSNUNFnCl3097Jt3h9LrgIYkNsl4OGyEpU/cyFzUo0PmsLaTVfyLf1xbgv"
        "CWaPxBt7qrCoaFR16SWe+U5AAYCzcQxytWqhrWqmJq3PnZBjE3DwmVqCKdLMkrYlsYlUOLnxrM05i8JOUalYM0POJElFgE4X"
        "Rakmh3WWEZwsDCbGYz7dCMIcorfHAEYdBQkmqsqjM32ZeQl7K5EQtQBT63hvPXxccTVjzOJZ8y8GzRZ8mL+3/J5Xe4ftT53y"
        "rzflX5t1cKArvk1Le7v3IXg40wBB75uHudhNWNDa1JgH7HvJtvnR4VhKp6rOYbIT2uVrs3WhBUnEjR0CdR3pBNaT/LqmxXBK"
        "2UMlSTnptLIb5ik3k/DbMu7ObdtmL+RY9yU+aYzixWMi1ivggyAgq4Pk+c9PQ86SxbD/59If9ytTHT8kC+74N8mllYxHf07+"
        "CiQOtHCn3DbhcZIrN+1ScxWKTNq0/vF9D8A6oqRUXhsKH0lErOUSRKnNrPzhAt2h3zz0uiR2lZg2AGcSG3UCIAORk2PDpw+r"
        "9KujSXn7moEgMBUyzwd2UGYVszLTNNAm0LlhfAKXiw2SLUX8t5pIcTzdh7srPqRK5Wr2aHXaVLjqrRZyUQnqQ9hon5rrmrBd"
        "UdOG5fV/KO+sT9l7vaJqIse+OqN1b6sTN2pe+yF55pO9XZhBQCqqGYPUJl3UjQDXrQXTKXvdh2efirUN8aSvaQjX6+gmq5DT"
        "rL2+kxTqa9pmzXqW/ZnXkubaqaTbRbX/pUSVDMJ3av/2NVEioPLWzff9B/cTtoy72p8elFbhzv0qS3V1NDVarJlHWyd1oJx/"
        "KjnZKkRR353fPvVhm2LGPyPvQfHt/Bg4NGXjDnBv4cTwH0uOhRLmW6LHoHrJtOh4MSORqoaheKAyblaVTz13paApF3MZlwLG"
        "G3+1GBXvent9RNxIewxAe7v5KDYjJSlKwfbVk2WlWWutUYczZ0Xm/fjqhNgxZUuX78PNBkUccIYFQ/fH/b2fd59KQuz+jzu7"
        "ev/N6v0OQ1z7AALRrH9dgpZs4J0yU/yn9MuD8FVRgB/InWXYCUTd2S0ShoembtDKTdoUfogtGQqwNHXTvnXekhWqQm5YwEkC"
        "R14G6hYlATlcmgx+w+T/v0CNPZ0A+pf/Yvt4PioVD1alDt4RljMTA/aQbi/4GwDbYjXOSImNaCfuCbK4R/7V47BIw7YlNG5G"
        "aUDe1X0F+tFMK1JS3EPqxJRrHQgGIWnXC/gJT72MebsNt6tXLgkxF4AvQz2U8Esyk8rZmekXMW2GMo89DwJEZcJSeKDJpZPZ"
        "KUK1rGTacy06rXnU2SrrWFNnPSWmOs9tdQ7oiTauwvnqEKxLPKHIkWePBlDtBsm4vSB2qW/Wp5K6mjRYGuOaFn+TQa/8d+dZ"
        "SKdC6PEFzmkX+I2vMkUaiDnnU1iOhatSqwtVqpn4g+FaFflWC7yq3Yn4CPixrYyZsS/itVbPct0dQn4R7cjaCnUHQ0Ip6+36"
        "A5byJmq4KNAAOUJlO8QNjwtWsVW5SGMargSueDa1qgzqz1HTAwJ7y3B0XZ+VmMV+NVmej+Gb10R2zyYFd2DK142VQzmdwVH+"
        "Bfwamago5CQNdCFEtYwcvtKWxIwrA0lK+NxjvvhBX7JAn2Yv9vZ+yp487z/56YCXiWvwONsBTln/gCnwLIyVSUL5vj2O/7YZ"
        "A9e89oC5X5pWW3m52CDYpYVeo6rC24J1mGkrJ2KxZuAkrSFvplxBrLk9X0g9c1FHUQSdRo/r8dsxQ+PUuBIXVIB+h6XGFHe7"
        "reD9s6TkGJHsYtPsMZA8JPoCCitgAwuvJuCNdX2sZmpRJu/lLEacXRl+B+9Fb4qAAXg1WyQBGlpXLfT5FJVPHb+8yK9Xc2cZ"
        "nwI4Er0ndDtpjwMU2UU6uTsTypHhwSMgFHU+81AIuApCyIhGheRqjw6FjbQxXwDYqEj6gkjMk5LbwrCU0wxRxbdQaw5o52lf"
        "cqV3fpAE48PnO7s/9koqNo6d+4mFsTKD9z9Jqm6jirB/x2xfMrq6fFONINlKamt2hOKfbB+KIelXgeV6GesmHhH5+G9Xo/Nj"
        "L7tYqX9WDiXRpr+k0qdvx2YzOEsKLf5QdUpxagaYlqpnDA/Qpe3W6uRQWPH5U8mVRgbjxdqAkJpG0m+a1h6/svw4T+VO5VBu"
        "l2wC4reba0nxqj9Yar25FT9owX63OTQZuE9nW+VZngAM4yg0yLlWmvYTOel4QyHW3mt/3rPJ8HZcr82bgQSKErVXHWUoyF5c"
        "LGaXxFR7n8BnaZGPFm8SCRTPtUXybdntG2iDBhngan6VEUta/5ScsIXPWcuk4n3ZRYODF9tPfsLD38pT8mdu0mv8cc1xrjby"
        "q3XtWOfShkrBdDosWvXr1gelPkKfK+HxmhV/KcBaEzNYa2M204pZR8giBiMFu35An620huccrrMAniugXk/G5wk/Hhc91kqa"
        "iikE3+FASP2eabIpIc7DsdoyRcPOjN9nj0TGUI1Bp4jX2uuoqky+mJrUr/ZkNhWeTwcTIH+lh0siQ+uQVBgCiy4faPdN7ewk"
        "LV0tWQrXEVPD3HIyWTzFGat6IzzyL9VtICFghioSwtqxpYljcRcmiWPx4k2yneuTB9fyw/p3r+1zZfko5NWOgOizQiiAr2wZ"
        "grtNmEkpbWRpykIoOOwMoXfN8rHUJGACErwahmnsTfDQKnwh1Ig05ios1c+P3aGVlXtRTgAKdy5NWdUapoJXlg9xwnJaZ3/T"
        "YMDC6yEpIn23kWxmWHhjQraytZ75NlNjiIrvjDntZDV/jqMU31rH9Nrw49osWv4r0NflkBdb8qdPqxmuR+8leuZG/v9eNtSN"
        "4DQykznNdiVe2VzhFWT2USFavMAkHKGi5VS3SkQdza9LzmCCvwdwl/y6zv1feUIeGTxaiWs5KbWUOIvl+ZW8Wq2hieBm7gC5"
        "hY28NfC0t3pGeqARyi6GeCP5oHPZbB/XJojyfWuichH8DPvhN2u78k57wFobcvfx3bIwRTJvvQsbNjSgbd9irrrlcGxpENND"
        "DWICxeDzu3Z7pfmkpbmdongkuUK81felKyrm4cXhjXgouWIPpVcCnSRnNJAXQAnpMY1r6wcdYArrx+57UYEQy1HOlcz/AGwG"
        "270mRUkSoOmG8OmVqq1exxp+rNZKOBudTqJAahpeSBF483pwrGE68zTpReNfr4/JGbcDw3k3kwKDI63wbGmDVlkVVV5gJadb"
        "m0xI2R2zjYRFWbyytJZ7ax3D8RA4UK1OkYdiKnCsazWlag1AMxt2G3/d+/nJc4DtDbYFkE3hzb/1WbV+Dk5uBtq/OxuI19k7"
        "zOBVsW50vD93Agm4o6EZWZ75gmqVzq2CLokV8FAnxGw/boIOeRlZSe10XywswjK5u47vXDWlyY2nKHVkdpUDEfqpM4kYMb+i"
        "4okjZ3EhR6gZri9ocmNoCi3eFCF4+CRKmxpWRIq5lBkfTwUAU4UN3MJ6b4KAujp4lMsVEVBkeejZCU14IVyLwpHTEekWhR3F"
        "FmqU5PRnofii2s4eBys9Fec4Z2hHhIu6JvIixT3tMPODyRWt5gHTrppumrDvKqpZNiHZuQbWNbeHioKOD3QnniAsNhxXJjxd"
        "BfOqShbCrWVjEOyaRWKcZhsrpbG9xIuauNUeHo3k0T5upnG7jTws2L+D6dus3iUngnbI/BaJqr6e/6lgT3kF0vuqKq+0w+xL"
        "IOLFyQfJYmmEDbjhJ4/TZonZ2vBc2iMNbXidRoJ3KZ03F2kHYr9IZk0F9leeuMG3q2UHaGrK26RjTKLRKj/5Il6yhnwfqr3D"
        "8PhV8XTumO6zUh3oNB3eD4E4rTFHUle+IOhai5PXQRyfhLZfngxz+bkXl/WruHjlxEljUr7uK3dLnnGFnX6V1fhzVlw2ZVXu"
        "RLSut6WIPIzNFt7G6JS6grjO2y0bsul4sISqk2P2kf/CK9Jbxi/I5H0OKt2EFtx6NO6NgcfsrRDym29lWrdKQlIErRXa5tHv"
        "7xQgrmpmd3ADrQP9UWKSP29Hf4+DMg2a2U0ZZWGMUJnTZ7iYUK4yDIEbyXaz+wwh1MgUwbS+kX+avVhJ2M6OlSPCSkQgSdVG"
        "S3hP5BqX5ADzy7AEcRopuju6NhsqvGAciAgb6hOUVPoQECc3nC8ZlKw2UXoFVPfhJ7FvTrSjVBHEmptmcK3dT6nx7cKABP7e"
        "UlxO2GWCTt/w/2+yvnOpMZ/MCO0us18qH8aZ8eJYFg0VCoSV0RdDCTi0eNT7+jgWF5ZIcHGbTAYCoLZ215AV30HaYoYATmnU"
        "iB2jTsTvZX6G4xlsLguc+YtExlLvQfUMcyCMuRXvdPFMlPHZ9PdScIrB6zCVmNj1957z60unNbJVx/ZveerbqkBX+oIzR1Vx"
        "Zp8mgDBPXuw8+Wn7hxf9geCIip8ItXiw54H2RT2XE8+UG1lTvyr2i1H4nJ/oz1PG5Pga1iKjigKN5aQmjQ+x9VgFTjp1+Our"
        "SpdGw/Fi5TYSYPkEI02v1dUI/WUPWLw2xUgVID2QN1emN1aGSVsRapUFlqjYpWLuRNmBJ0gKed7E8vvlRHT0en+JTidFTuR/"
        "H98sJJ299f2W58trjjyy5ZEdL1aVjyHL/c0JCqIkfGyNGiSaMl+ytVmq7erojp74m0xUu3IWhsrk/6hCtk4fk5hCaidwB8i0"
        "qF/m83wB8CQm+6WqWKoNaOb7yU1UIkwyhB4WwHH89AqaEbYsPMEuZZbOyeBsOxnl4CD6uAqHNYgiSOaJR+lUS2naWaokBVk0"
        "0cMVK6R8ogJV5Ip1K5oHsCCc3AjzLZ2o+grzCRZqeNc+0fDj7vCgxrPMrHJDsECqmXD9haJdyTR+2VltpyjuvcXSMpvQtFXe"
        "03BLkBaUGVW40BpJoMx/e3W1JS2JWV9qCtG6Mo+rNYNuFYr/U2UI1c+ixuW+EdPJ6WF4bPhkse4HrctKcKXMNWNMmeI9YIL6"
        "w7HSZFND5jK7JQKphTvSxLUQ6BHLceOW+6i9nvMkWtGi/l6JyIyOYnK+RTaqTGMq77gWY8t0UcI8WbGBitg7Yka62iglT3+N"
        "ZtROKBFtlqXWkqDAixbOvb45lPbRtx+nxS7YNhLsNm8LNCTAvEhkxuJXJBizPvwWokdtN7L6GLXAaln0ZKrFNen16xmY2VLw"
        "hq5yQ2WLqlrlTP8tZMogH1YOEGozZiP4ByXBWovPf01xLwTlFhJLsHLKozGbxLoKRlZwPT12Ye7xKuIuVqWnr0tX36cHS6ei"
        "pa0eL53bFDibD4YUKC+gBvobqlyEXPtFSroeCGrFCjBaNwElEgntW8FziuhDK9Xt183jZ2rb31raXuUZlLf/Pnuttbrva00Q"
        "yUHGQdHqv7+ayKEvtPJcGkPt+f77BcCMICJJT/PlZNFm7qbBhpwiwuRkPIHzQmWp2RnfVRDk8KbcHwDY0JYxDXhl2F5BzvLa"
        "VTlsgfDzN1UN6y4keTYxE3iV1AuUg7N7mjE6W50oIpOFEHzJpJJzaiFLeQnmCACgrx81b0F7LsOHa4Py0Hx0HjOJIErpte6e"
        "nB0/SWKhfX3OJPGf9/f7u4cDQW3Z79wacTkXme1scS1H8ZuXY0kqKeTbG1ugN0+WcyTr/RVxNrPpG1+hN9vDd/AZwpmZMwu4"
        "1o6FpCTr1P+5FCOnJlq+B6CRqEXJIrMIII+VzTSaae+AWZm1gNprx3PP9jvJ5W6xUQ5ZyN1Aih2AUFuBdNZgfO7YnogkJvU6"
        "R+fg2XMKPKAYZCS1HB/PSJ07DlVkAou505JzJp/AiJYsd+3qS8kaAdARwXTvsBO7126vhSb/sjkSmkAdubPx+yQtr6Mmt7V6"
        "14oFEuEREMgwQ7nOFnmeVj6dJtNqsAT6WrhEiP5lwYhWlTwJYYQ1RqvfAIULIWdNRDVJndUKR0AURkfZtPmqtpOXZNpwoXBq"
        "iws/H1zaDO1EJ1hgdM4WUSGuKN/9GBFJRGAoMRjDRhoaoWihdZ0q4zGlt4h+x6jhpA1tZ8Mca1pXMUHpOkGGLpBfS+qfmhBS"
        "rq3pfShDpcUJu9nelBXHR7Et2cEnM8DX0lHH1RMEj2xCTCzuA6p+MEeQYasNWebUtNRglzBPYQ/ilrphyisEktHlpTym/ihS"
        "TFju4Hh7HBuZUmcMc5UeUkU6Vp1RLfyTJ7Xq+AZ5N1461EqGiEN117Pc7fVuBQVT3JeZgoaw4Pi7FOxyybIh8WB2dMUqaEcq"
        "9vOp1cLGTduoPjWOBKm1YB9WoY5PWcmAZxWDlpjbJ/YSrtQAv8dyBrx7XaRUs5xMFjNeA/wLRRns/W7JRlGLA57cV9VKW+iG"
        "HARBBPXvD/STRPEwPR2fN4+DCOrf7S6x865Jw11/YKhWHzLWVfqk7YEkpDOnNK4hqzKYU62YW+3h7xnCt9InXk8XGaKfGwA0"
        "aKfOVNmuWmJP18jmjZrwyyiqn66R1Wv0gnbN+t8iPdyziIuEa5a3v6qaYA5iEl1LjozIad0aJizzhmbELDJUtNN4rK12GYfD"
        "+i6Tw/WcJRnLQAGuEqMHGZf4sK3c6mZGv3Sl6mRpXq+TKmr6bYfVmn4rP+6t8rWUR63gn/LEHo4Zzjb8vHq6YgG9g77qraeK"
        "6kpcSZ3jI2AeW9z2qM6kybyJhRYKVzRTfcrjMS7SYiT/tdTgNNZhvU0kzMrWlyrMK5mC4NLWmhsQLQvfrjogyfjy9jSuKvpB"
        "57ZioBEMT9jdGAmIkJNvyQHr6EKmdnWmCIHUypmJh0Q8TeBM/PyZltIeEcz2+5BWyDDWnDFHq2mzaw86vrjVruTDltKB4yy4"
        "Wz2arPSB2rPPaqHFMNsoFkovl7mEQMjI6IUS6cx3E2HX5qj4Ah7Z7tb317D67P22if1rycN61+xdbddyLLdY7ctxySvhVQm2"
        "ieKKg2VyEUJuzBemk0mm8w1hl2o5VscaDOOx22snvXY0rUY5x0drJ7jUAlxQbTJacOw7DmpxOXvOVBKn6M7aZqVpUYwDX2xZ"
        "R6Fw9MSUqKHZZQ6WPRszORHoH9y5hbp4qu1qQWYUR5gB/io/kRwz3OnA7lqd+3ykQXpiyfD8XdkUVqENNVSb5UrZvnNvJbJK"
        "3m4rJPnNJBJ1PN1qopAlfaOcvq00/miNFULJNV1WjwjdWh90mW5D70IpBzwMzRtbsy0P4zKqAak+R8zS8E39SgIjk6bAfYPv"
        "o7cS73LNCnkUME41LQNL0tIKmJIzUJTyLf7npuTqFElWYpEjkfAKuaJgnGIG6yNsLOZ8UyeRF9FLdzursDlxVmFfS6zCsl1X"
        "0hr+kTRjne10TlQ98jKsZDMaya9lyaUM8rNnfZixKnZwB66OYoUuIe6CeicEiuy4aVxKiygqRwN2QqjrvTrXaXQItNwxan4j"
        "ejM7McIoeD2NRzO+WQUVYnnxMxNvnGwfu86hN5DBm51hw7Vpayr2OTcgMDUMU+Fm6DW/43hs0td6Qutk9HZZO/t63w8/Hx6K"
        "fXg1ctCmeGutY71u0+kothgUawd6LI2rDdbuPJ4oW7VOE69QEMozrCkFWK3ikKb9tOKJlaio6UXt3O1Fuhxsr+p76LClqh9v"
        "KmfZtCbMSd9UG+pUtzn1dt+bpYdLO3Er+XyLgReYCHKEB1J1q7d8+2CN42T7FL6RccfYqqkGV01vkmKe5en2WQoCXUnqUTJ1"
        "Kx/CnXl6IfH7IEMYY9j+oPsTgZx4G9BHOx6tq40BXe6GChsRH+nU9bJWigSJDaJ3sWZSs4bKjRHp5pPKJHMqTih35Cwb25bC"
        "pWpZ3GUFzgIZ7IaIEbOz1LnsvcdxQJve+Cx1EmB9cey/Q3FLPz80A12B9pO2oLx1swN9saZKR7D9AviUw+7/l6fzl5IfSa9Z"
        "PQeRbC5ypNGFQm9ayZpFzcjXUF2SJltlW0ls7Bpp/c7CoZ2n1n1LmLwD/JpVMdF9URXfEPC6mpse6l0Hdn8fm1ADyxur1atb"
        "TN7mz5IEhy9yuwGb4ZdaSDNAr8n0KcUmcT3dbOfMzJoWW4SFALWcBECATmaIY9U8+eaCJlGL7pihS9dA1UQhb4BkONhGEt/r"
        "Y8TlleZOCElMOUAkXAQl51O2Kj2+qZmKbirEqQTgsfYa8m+cTWHkjFwCdls7IMckODJrOHlSkQfBISiiC14UKEFCZTa/ZYYJ"
        "frqJP93oT70SAjwx76q7w/AiLnT6ZGbLLLhx561vAtzft/N111sT3Mb4Z+3+18Lmh6GQoQNmwIUY1r/QcXpQLMhAVkjS86S8"
        "WHGaS70b9wpLW6e5eur1Zo0TEj1HAhq/+U7MMl8/RErPkwvJYhsvL3WZ7ltGJ3M42jTUI9VVU4V87wrneBwl89gXpNZsaHKe"
        "fLd+cBe/kAin9x1pCHeozV/EwPx076ArYajioBQ47v1dQYYW6+Z3Ev7zzXex2Jigh+M1A52VljitLO31JnyaFQMlUscmqnUy"
        "GpaMReLHSWbYYDrNK0ND1cjv2dIPKgHr7QHr6FRSP889gxiroN4t2UDATNFGLOjUNF+r9AAU14L6SKkcIC4YuHBXXYZRSA8+"
        "cMeRstiKm6TzNppxseJCSUzHehNkRpD6+zbNlK2b9h2cKNHHnqYaWz602dQ6OhPuXzE7BuZ8cN3xTxfyc7r+cAJ85VNY+mEz"
        "/ODdUzPen7Kv5QdvmIgGapNHBF744aJ+COssxJ7OfTW7Wl4Rk0B8ChNNRIK9TFI63mYmwbg5KDFjqg3z9lcHEDWjXRoZ4uLI"
        "1s0ZkiGORrHga80NYko2NXCsKbtnNfihZHM1g2syDdfVBFjgWnIaN+IUVh5Xv4gnxSrNaAZpCz2tBe6r8NHjCkAaoCLy+VvL"
        "4meJVsyqHowB00lOOq0pD1tZr4yYEKJNJAV3ujB674h4ORmxfmceMhoFpG2MzOyFbtbUjsmJLmbLORRygjpOzpp3SpYuUTpK"
        "dif7CdygQqIoAJsQZqkEZPUtZngvLY46w5SqrJHgB7us4valRNm6PNIsdncGZvHCA3z2FDIwHfmK1Ej3CMbvvNMzy9qfTayu"
        "HqIYUTxCBeNbUmjfjcIh2qwuY7P9T4C5NFXFIiAs3hUVaQWg+7d+10GaFu0aDCHJkWp9eoEQtCw/W7gVCh3LM9ZvUYG+6RBs"
        "OMPVADJLMCnydwwP0FDxMmRhN+iKdAzKZYB4SRQXpHgc5MXyHPGmkAq8KL14HeWskO4GMYEpa+wVIC20vwDg8M2lJurHTBkH"
        "thXNpHpfoenhpcF3G3uv+rv9p4ODvZd9okoxKfybbxvP9p78fDA46B8eSvj3gV/1gu+izuB0qgmNCbndSOnG13fqArkR1KyK"
        "IAbYjxQO8cKQCbv9dzGaJlDs9uki8Kon7iPTGe0QUZ6YN7qarpnQpBWWoaMZp+i8xcK8fv4rUdkY6J7tHChSmwBs/dB/trff"
        "lxU7kCl50c8k5Ag/H4ilLoyheagKvxDAL8w0IaC9VojTeBnyy18URWxchNKswwhHEws6Tc3bRyNeLoh+IjIlJIiiK9CbJVFs"
        "iqKcM03kphIjv3RKFSKCCs7xAuSyUJ81qUFlEa+Lgv3gyTSsmBxpPQrzTMi28B19q7c0Na3K9CwNH6kxEMSBvoPqk2AY8hyh"
        "hz2+2U0uJcNDVwx855jcZJxQv4jraehFSm6QnaWvDNXh9LQ5TA9oCSg12LZ/J5JgDZqJbYAQqZvEjMxFuYCTfbUWS0rerZlh"
        "onktuC3FJb89ujEbIYJwq+kna85C2fQoCwdRvTL1sjXdVr1tc2YqdjQGRa8AVLQLQ6bzgChJrnKyHFuuqRur6QAYSsXtUDTQ"
        "owsg2cMZUAqjiNFQCFeeemXde+Gpx4l7QFLehkA1C1FhJ3ahnYQsmYGKJ4nbvfWXDfNqoZCh+tlFkC8M8qDbWAnfUXvkZ1aY"
        "OrZehZ9PP9y4f+FUyx/eLT5Jb6/ac1u8nAYMhQsP7OOj29FG1cartyYRReGCN/P155oRWhrA8TZAyIv2q2NqW7ucOJ/AzsNQ"
        "nXxNDaoDnw25MEAxA4uQsZbdy1UxQQd62kq2DrHNtCjpg7xiEPJkKHuuO3u7WlP8N9yL5T2p1g/dVKfcHOad5HRAcv4QOsYn"
        "0voZSsvpOHnqEsowliEoIcqRS1ZHqFeHUkJ2PKFF5kN65ZODfZLrGkeAjyXd8r1o/h4N200PXqoyM7a7Gut7IjU06Ash1tj5"
        "fDxslXyY6wNzw5MnDnZsWXrprPCabsKSeuyWv3Q+fnOue8sK8+2ywt6P0gIPionER7TKQlaHElHETeToY+dLk8rZoFg39Jkd"
        "2PcBsX9a+ninZtZdKmsn1ePWLUH5PQIXlBKc/yA1r6tiZG2AYnneV+b3zguhcy+W0SAgJfKEd4oWa/9CNMj2p9/50d9ct7gs"
        "OwGxZYMBB1VBHkcBigdDJB+pZEap5Zb2TEKVM2qa2KVNoiGos7kFIK7by29pzvaEGK+ialGt0PF55qvQkhXWW5bg26Uyewei"
        "j2UGoW5O/qrYoE4mjo7YeiGltoI5ec9H6VI6aUPlQpkl5Ygb0G88Oj28474C66aOrl2IjgQQlnmBRgUnlhbHMQdMvoiMjRJH"
        "nnk1r6SdGJw+m/XcX0NFEGGTzT88fBhFj80/bn7DC9H79nXiffuiQ+pzB9RvfDj9gwfTSm9qzyQHoQjiAmSdNDewZP49rAYg"
        "BzcixM/JeFSK+wlht3SnqjQZ4Gdtv9r9vCvmPQUPsaWj48lEmF2ESl4qx46sE/qKKn42hViqV9dJ1q24fd7CFmTCJyZnYzHb"
        "sPh+LVcvzbLajnfWfT9eB7Dk0XW95B8Jx16JF40xogPJojkUM+7uoSR4H9Smbn8ucvvNKnf+fCz3XYO3P/uC3yh3ti5fqC4r"
        "6E4yaxXWbg3FR+5U1bA0Tm+kJb4upKca21HiXRtOYGYeUIY2VU+l5o57Khb0LuVfGjtzCohQXMA1Y1u71PDXBLkjvzxlxepG"
        "UmBE8vy2Y7ZpgolHN0gzw1h+LFhkXQ7BAfXhkxnQzYbJ+PiHpQxxfYwxU6qoiKdR5JDv5ExfkwIdjfgWlf+5oPySXZbPlKP0"
        "b3mDXWAQjeAUY74SDYkpq+U9plNKAAUjqtJj2L0VgvlH9r51779aKkZ5TmKa7uelkgR+t7SltmO8RSncsVPeSZ3b5IEv2lOp"
        "t4LwFuvNBDDk0jSQYmHUgefc7o4idWpD2rU7E+mXbr00ldvz1qM1K/GVpNvQF9EqewygXbauxbsDcYLlTHTPlWFb02zJQ9oV"
        "FQL63/TJfwsOI4z+BiVPLDNxOoyVR6TZHg3i9Bh7Vc9pELglU1rcGnZyExc9xlUu7IVjWo2rq5p0eaWoIDsYDtRi/B+jcha7"
        "3oA8dkH+Ecf5xmbZThLbjhk/+sxRD62tyfKyW3BHr4REYB1ysAaE2tNQP4xIuR0VbHtlcfIWQ/v+KB8mIj4rVbTirXEI7axO"
        "MWGxF/2BLargo/Hcsl5dld4nE7dBhuwkLw+jh0wBk+bCrMu5HGOTM0utRC7inBDoyNoXm7YIVAJDd0H7ZQ7rHkrTiSFRwcMt"
        "rxWvkhBUIVD1GFhCK6VEhkpABj1hmRU711DkTgLKWVKH0uHJcjwZRnoyUlyIJoKMDEu0Tc74GJkOzgNDqFx5lxftkGlpIuQU"
        "6qSW0WHIgkAhaBTBLAYMhFkvaRjxcmJWjLeuxJV9gWGopCNwAKCEnuZzJJH5ofN3MRJBW416hDw5gKfCyDXlFu0v6LPhvvVK"
        "YYgWVqJJJnfomUXLlWZ3QBJsldnbSk/bX7pAmpigr6OltrRgJWPwbz9ZsSqC2JaCOs4cZHLMx7bvAp2bB80m+S5T+UXqq5lw"
        "trSbFuHY+Iwu22qGpQ4joJe0tOyWdRdEbLW3Nz+rMKMqEdZHYttvKumzZeuNxxBaUOCtRqbYemo5SdyT6lbREsG/eVXJ08U/"
        "qaqkLGadR5h/BgvxUZbS8Rp39QN/Di88aankbVa78brDzSuGpvVD6+rT363K6S0m5sQ+3TE//pYVLKjUeU9btPhNrXPwOTri"
        "I8XWo2rd+LTH2uBmhzLvViy1WlNv/gK2uOYtQ+INFZP7+mLK4zMzvVQZmgujtfkTqQukFG9QjTRwa3ZqPf+sU6TUeioqJRW9"
        "eSGxkZcqPajR8HUI61N+4nqFRPdl+35MqlSzEiRYaYp4PLGlEupELzWKioCVpPDzZK42peam3LBC4KovF+qRuE1lPLWqMfQS"
        "pPK0ynN5R4cmXabe/moui7vN/Q56Oe9mtF5xkd7NFZfoqHf1ObZXieVu3sY7+ezCMZdsoBqCVex9m6d/mHpDOZTP7IdbxQW+"
        "8rpC82Lv/zJBsDrGpOJ4uVOc6XozOr3z9a5ee+o/3dOLIWkVKtVySjJz80to1cqn0wzvo1lxD99lxbyu+51k8VvKutdx8LqK"
        "ZGrgniumm9Uo6UlJjEVMMYXd+x2dKqxzoamenUpbXuXUTOIWNVqMtJqTI/9GQvSWx0WZz91yYqXQuxzuIKR5hqL1FX/sHYrW"
        "xxfqHa1y7fpOllSur2MDlfO7thp8fAd+b1WErNrerq+InnTYb/IWYzn0uja595P23IFT0ndwbSDCuE6DfGiXcxr5CNhACLDG"
        "Y8+2d14cbD/rWzUevYn0bxavWrOI3VjJfLZoe9pcFfeu6X6WDQ0cb5oowopZp7MrrQMdUJcsCa55QJvigZr/iu7oPZLP/at0"
        "KRvlEl3k5orc/EMzKFbdZJJiPSFGlg9YeSNOz8rI5uO1c8oSRVUGaI/cxvzslooLdS41QShESRfts8JmTWc+iagaw9BTGcY1"
        "dKhWsSwA6irUkrRmWpcUHrvppE4xy8goxL4+afc0CkstcKMr2q4KjQvPF2lVPlssaZRxyGYUgdHOXBtIptPH0toJChCGplMf"
        "L3q7yAzETtMq/9/uvmi7jSPJ8p1fgYbPHgE2iKXknt49lOEetkW5OZZFDUm31kvr4IAkKKEFATwAKYrD4T7uB+zP7Pt8ynzJ"
        "xr0RkZlVlQUUZHt2z/pBJsFCVlZWZmRkxI17dQ+z2BVzjm+ZzxPKcaYdLltt5OnaSXYXN9etFwceHHU6vnHw0h6p7G+Wg4OX"
        "w1dHh98f7R8LtENe2SC859q9RQWH9F8rNy96tUzxswOVd+yfh/0A4gLXxX3obKHPFV7hfWGBne6K8OmbB5DKba3boxR0R95h"
        "GxEDR8SQdMXa6IUZc8KBS6yJq3c5BlNicUhb1WNhTGZaJVo5cn20WbQ+Za7oMuyF6M7PSr/bi1dnAF0Yd7tFnmXK+nIANNIr"
        "L8emyb09HA3f/rOHljRU/ePe8Q/yl25WCdQePuF3QIUU8uRISVDX0rfSXUGUy9jaDvuh/yse1gvzbHQbgw98LMi8L2x+wv8B"
        "ckxIXghF5lqsFhK0v7IvukKsIzrnc3vc7UgSNHG8DbOl7iplyyurs1mf2W7PeyFeW9rkbn/n8mFZB7fItjcj14mEil4cIKv2"
        "172X3wszpsgSyXL40xbkiY73Xzwf/vXgBDj+rwvTh3ZQXq877qWaHLf9iYGU3UEi8ISUi0+VShUYAG1p0DOcWmGwAaLhz5WE"
        "z6O3cCRbItjwFOgn/vRI7nV9S+C4wOm12lWscAe5M2UoFlmydrtI1miFEIzdy5cwGUzkjIdHjpM80MXcwOFeGUGLMKlSbKFf"
        "sCWqIBVoimMfsCHZmGzrE1qZLaXiV39PUUXb9v1CJPhtSjeAEalnKkSG6S3V8oxVeXyLGtw/Sj6uPA0a8t2hZETLHrEDXrEC"
        "gd61xNqQJ2GEAhRsrBxQzE1BDABsRYWTwVlC/N7Wd91GiXbPdWsEdLXozJS8nfE2XHS6W36AN93sepbi6DamTLs4Ht9WBiAW"
        "Q4fBTse20E3OwzW9lGs+v5P2otb0sSLxc0ZW+4Qq3HzHUFxbo6ziSVWuoqrzu7y+M1JaMWbOt8+cQFRe8VWWSGdpxDqsF72B"
        "TIQr3/rV1y0JZ/6yPN3+5ebJzuOv+e8f//XNL6ib9BpLBGtlkEIbheymran7q9iy3hXfAOl0J2nGW3gwjjkE5lVLfUzbiYGE"
        "XZSynuOhuGl7wiP8Wvr/+ImPcOlMiOOgZVA/v2rpcMYjstX9w/vSKNKyrRS9S/RwNI2SicuxPOLItPXEC/hguLIO1H2w6ck/"
        "Yp1xriQbiLjVdpCh1i9UU99F5l7dYFrKJjJn+lMj4Yo2upkpMaz0MMLOAE3gi31feLFU4YWbg3Hp+lbe0/cXLpUtvTLIBTUF"
        "bZ7K7Y9XHE015sNbhXQ7v6o0h2ijVIAgwJNK9kw+7E/wSq873VUafPVRJ96qgtysizc1dKY01rIBcvOe3QB1RsGzbxAyAl9y"
        "X50YQW78101cDOtl9Fl8lO4f9VqP1ELZ23yItPvmMJlj44wATRZQjDBdyB8J3xlo/yVIO5cUyuS8g50vKCHbTbpmqMhLXr78"
        "m9DYr5ouOmK5UQW15U7/cS92K/R+u9KdbjeMk0NLO4AXTWM4JwJmyzAZ+wZRdupPKB0kg0yTmYnPFCKxZIyUxZ9CXOx+64iR"
        "VUx44Jf3DVUfWuGfvwEcaCehAJnTmuEg2nYgjgN5Ff+t9Ct3jthvR83upMVsg0L35DQAo0WppDUUAHTu2Yw41P9JeGMyat1p"
        "e8m1+ebKY9afWX6iOG3Y8W8HdWPxFVTT8IbOpzcXCk0i+0OsX2hX7sHWHmcNhPoMGnVm4rvSWlESypolGCbbucu2Q2WsklIn"
        "1334ZnpIEYaJOVcuEW6zyQdsVd0ChYs1/XtUjYPmaz6/+h0S2XLCEVdyNLUNv0gi++VaA1ZJS4s1GDIUtQs0IY5gOz2nSBxi"
        "z78bato81V+LX68wqPScynIoZqLALtsj8fPwwzij5XY0XopcRKR7mC/el9ajBKUn04hjkrntK/SCASlsuw5jsgJqxQ0vRtKZ"
        "pcb0+MFbVDLfLlS1lApwyINSO1i7YQoIJPGDg/VrqnCdpWPQ2pyvQ82b4kUHreOfj0/2f+xbKUin/Y+Hx/8o1w2lXRIiOCFI"
        "1+WlZCZIICp63fEsJC3Msn8Az9Ay+xcjyYS7pTBMMCcCobCTPatpobmy64J2ysBwZpbPRhdDY9v15qaC5XFQUukEqIoiuMDj"
        "HyMnamXxuqvqeUFMQqc4TA77ukXITouQeXJgjwXXptHpNH24IfamtD05iEWiKhEGHVpdV3kc4hAwUb4gRRCIgYy2RPFRrcDx"
        "uGWlOZdDkwXbqRtSjw2j3OeGNPnitLPMfGWQRN/Z/O3bKb3HihBXYUx6pneqTFLA24cBUVqJW7rluhymk6urRm2yhEzbtfjI"
        "yNvzRuzlyTPKB0MJAs/KLX8RaOMRJt+O3XF0A6epjJTWXOkZAjEtwOI0ETxIwMecdubBtX1zuCL/qM/M2ODwQiMv8ev/IuHK"
        "IdZx9fERsBCihJlyKkhKcJun1TmNoFqYggdkJaQgrLq5yozmF05D5c6FhZXeMTbA2qHd5IbFdtlPFxa157yZ3ZAdObOGteBs"
        "Mk5mr76s1KcPCS2bkT46O4WGnkGH83wqe4F6fDIZx0zLzK4tL++4ONtzonERTM3QIoDS7Pbj8kpQCxSgK9oaJ6n1KL5hR+wm"
        "L9kii/mH1yWmDM9xEHS+yxGDNIczWEpAvU65EU90c71/0D5KFEqYMLG1mRBMBACK+/s+bUoB0LElM7xsqdgUZs7Ec4WWyjI7"
        "H5/1wvEjYAPCB95AeHgdElDdDcmUMciQWlWNLheZky0pLU1gy0MzsWmbmfQzawQgckQ3xdulbnx4pMrelLZKZ8W/HjYc6sn5"
        "oBmUWp98eb2qNcF8wM0SP1IOCMItFMLLt5amgx+gi1ZFuoSl8DaOsT4VjmjjWVJWU7aPihnzHCaiXk7u20JVdDcOql5j6hDU"
        "N1YnIbaF1IK20Y1U1DqmuM2WnQeJQcRsC3Os8n6upOhrrNo/lkkgLMJGYMuOvpeashS8Uodf8BCUnB/Gdp6mb8efEuAvjnuZ"
        "8/K2fjM9ukpXT9n0G/0C3Fh4SPysh+mFY/a1W7kUPILPQj/JpdIpnd3V35mBT3sa3JukHfN3vnJRtGxmT5N5HIdO04p1MKDE"
        "vi3ocnY0o2ZDKAZjyQg3f1P9dbrnFV85eeSjtKGB/i80NbD/K3JiOdA26wI7/vAD/6HnZoaMyB37pTZTrK9qcP8eCT0583U+"
        "isirBed6rY80Xfo2Udolfu9DN5lUcoABXKxURlXI1K6LiWhr+pDRY01fHg5maeJIkeZ60iHV0QQ5DjNvshtAIEKJav4cj3RJ"
        "a6m+8y4UzWkCP9wFvps2YAQXFKaTMxkS3SgAvKLpXAZXJTZ2KdreZBLH+3pqa09Wfjuh0DGqOu1e2xiZRxcFuqUvnPEUSf4p"
        "4BcthHoJVCIwfZsIUPdyXBEMzy9+CHENMQ87PPrp5fD4ZO/oZP8Ziv1sGeOfZPpj3JaU7sAPQ3TP6elhUgus9CHlIVdmQ5S2"
        "Pl7uC4ED1RRJ24q3z7sIZ69EFfnzgxjEnW4JY4Oba8W/aGW/H3shS3CSjZ8nEHkqP7YVvSZtRbYRvhD1uBWy0SbwxIkevMqa"
        "pXkKRNKQ31Z5p3pPxz3WZ4c+1fBmV4xPgo+SPg1HIPHazAoFbUPGJG29fJPEBIoU6/r3gkVMwpRctCuQPXyPxyeHr17tP+sp"
        "lT7fjhIkKCIJ7bTd5KE4zZZyYdkyYPiZIZSCmRpO83tR4Spz75MzO75Vughc6w7nCluvIwWtimXyoagSoazp/VI7Tqu7fTZa"
        "JtCIVkcnjWBkbjFoCKo9F+je5fyTJlH+Jvxwkl4poxWfTZYCVREv6HgKfvN+vxurwyaLkogrim0VEM6zdBm5LcESWtslIk7h"
        "2E1l8LdB7m9hYDY9O5JwNniHiZSWl8Pa89hZNTAJJgxr5iaikaesrrNC7hRSztyRKpvrMBmvCc8EPCxCuE7iYHNn5r3VFb6o"
        "DBhPZs7A0FPGR8d1XZeh6kUu0FA8S0LQXsuwDwoj54V00fiT+Wl/GBS8u63MTurx+9d7P+wPT472hYunmsxlSc7aWeooElyc"
        "EJimz4C+Ivul15iMkWTBvh3wY14aPt3N7v+2YCL5WuCKj08KBzY7IsUFWrZ4Gn/TeBqpg8BULbOQbZXw5OvhU1XrpCCnnjGD"
        "e4y9wEGiN0Qqa/wQLFUF6hgO8mU3JUYMKmmN4saVOQvZ0pTTxDUPCkp1EBjeR0USv/QkB5ElpS4NEYKexUE1EGF2KUUpjjIt"
        "adGORV2cIiQqZaM4w7UksHiFK1LiuJSMyDTmIhJ/B1WeqLGm5+O2hlmjpqxXsKEKLdOW6kMgE/0BHp3WHNUw4KycXeWoDmcZ"
        "PuiYss6X/mq79d/1SItW/6kJEUdlkXupySvZtVQYbiAvugksvz26VtQLHVmMJLGx78asMp7oYCLd5IIO9JiIS23WvuZbZJ8Z"
        "k2vZ4TaPu+3q8692OHKjWymUKQXAin/zAK29FfI7u4TNskgqXbLMf3CWZk1KnRb5BIuED6e78GuzAoUWBNaD/r2TVoihdxxM"
        "WXvewAfd7unun3ZqMDgRfV2URnQ1RDT3ULYvMVyOVeSWFMY8CVTTlhfi4JmV8zpAnVPNRwYsYMCNIms658QVefJliNRs1cX9"
        "ex6b0kWbyEguCwZGHnp6QWGJZc7WjLViHpUYF5PRdP5210p9z+/Owak+mXV7CSp6/OlKia1yhsuPNz0TQDFrbKZH/XbczmJy"
        "JmiTs1pRiF57b/T8ijWWdJAsXALlgv3CUFaNj7MeD0roxML76iUzLruT27fyCy3OEeZOE50O6bOSOF/G2cbgC80raAG13Yd+"
        "3kZgsk6KfBIeElBCie3HJUaJTN/tG6eTNynyWJLd0fl/6LdOzX9qb3/bxh3jt3ZXmq94nT39v7r2iKeJksdcbQmLCJxKcqlX"
        "zA3FN9YL67Lik1+UEyrId2iq5c+q100P1BMmWrVxOTq/LpxKTQCYxeVIuWJXkZOrngfOyzy4aCRJjsxn5bNHMZNTqfyz3FFt"
        "lRW9KZpDmqweV8TAv7dVlSe6HXKTRP9hOOtNIJlpxLQt0rqXFZWU680xDSX+0NV6huzish6WPTj9uG80A+v+LDsPahDzyygM"
        "eKcwcMUmuusXd8dW971ribmIGDt322inl4X3yO74KD59eA7um4+Yp7GLxDiUvPVCdrEYbFC3gWA9FR34+9X4LUihOqfBH7DP"
        "5N7RRbDtunzY/gv8cvq9ugb/3Pqe6GnN5LMcdyF+bQrWtoA8huSdpXLSVB3QpYoskADzkvvdU8ADQquytq5uFlfI4XZC4o4k"
        "fvPqiRRGgOQpojY1jiBH6g4RqSyEKaxsCjVGDFHpw5TLHoBzSLI36QxVSylns6P9vx0cH5wMnx8d/igBuv1XmXMTQZxMq6my"
        "5NDyDfwZ2QYFxBKIetFJExinu9uP39RYc1O80sbCaVJ/yzPkFVzGDDds6I+LijITImEpf8jjvR/3661/HDBZFkL3KsT438mp"
        "+aWJ3oFRHw209o5beyctjJUKeMm4PKiYle0dzepipRjmHdSKooKYDCQ3f68AlQ11cpkmAKcMj8x6TW9gOlwB/i4uhqzOp2gV"
        "NyTtZ3aONmy/OJV18vYg/rC4o4Jzvd9a3RrTaeOw9Y5lG5KpUXi1xfbBc1SafH/cKTrsWKxDLlaNSgTn49uWvO+Tw6Ofh8d/"
        "PXz9slSwPdcsKONfQ/21owFpa0B7GERUg3pdg2EEpGaAf1Sxa0nJLqDWxU4PgrFu0hKM3/hikBwkqxax3agAXH3ZwWmSZ2b6"
        "THIw70M2hjUDaVLbczIbFIXDFMEKsZpH1tYQcZSfjvbfNOllTMcO4o8844S3HJgamrRn639g/y8+RxjHXvGkrkWNJQtrkdpB"
        "zHNSkhAVXYwc52LTmj5p/erYtASBhKn6BxEBEct1cCJDe3Kyf3RcuibNOoVQzuy9oVk1FOquoZ6exMJeoIoC45pprKNCBDIR"
        "3qvTyXXxiAxmFglkyoIG7vH2E1iMrxEY+LqVCHPG9r5W+Kf2hO+S6d//8SfozrGiY6E213tp5fRI6GSagy9bSNjB6+pYkAXH"
        "QcimqYMfabHR4UxbRADq3oxvsfA2Fd1551TRFPQNDMydUaatIGajRIz41cAjohRdlBBiRFwxgAKkANlRtTkVxdOpBCVLVOhP"
        "74p+AV+0hSI6numUzAzaTvB136qEVMC7fNva2Volo5ACOGRFv9x/PdTtc+W3lIzRtk0b0c4HBP+SI5v4EDQ6/rlEW376y4v9"
        "bsn+aw42AFhRwvwm61MGHrTSshUIjC7CNYkd8kAoNkbGMR5nn2Q8ndUprt8izVUJEChmoXnUEikolM/fpdRpmLZ3PIk53KsH"
        "bREBjS2BSQOEsaYxkUzbtkLzbkgK56diHALcDKXny/ee8NWAQ8923144CTSw5JzhgzjPOa/i+5LJvrM+BlkT9g/d7SXzSDcB"
        "jf0b8sF2Ro3252aFPnNtLL84Uf0nnEblCYz5m4W+juGvTgPBPc9uxs3nAY8TA9QeSCQVv3TYx/x+XnXgkkH8G/g19sltUT+K"
        "CR0hK8vrLoLvpUfVX2a/zH4+/Omo9QoO/eFPx+LYv3rxc+u1eOQvD09aPx3viVngkPfXu7CXQgOKV6AxjoCr/KdjUVmfn/0d"
        "XFNIm1QPq8z83uuOvmt7PZjUONXlk7jp20e9YFm6D9X89/iqfhYEqGUldZ6bRZge4RvmVf300kalge2JSayDJHcFlPKoZa1G"
        "n+De3t9DI48yl+1y2yOgVOxt4Dj1pyG78dxwNT0T0uIHcAWqRsR2Cj83hFigzAOmT7ThCgpVimn8KVB+vX7G2P6gUyYEanXz"
        "b+dMcWYNpvDZjB+oDEHigs5vliEsbuFm6iNbxq21xg9EurYIXybduoH7K10VP8uhfSi5ECSSJoBk8hLjKR88O3jGZfb68OiH"
        "toa/dlkEZd1rP5yy5J+ewPz9m7q3xP3cY6t8PeyfTCnrxAMKlTv5yFcbBVDhLrfv7lw8O/0sEnBZXzCnFKqa1ddOVUbK38gv"
        "nMRRyi5Nn9v1qFce6hGs/fv8DG6uAZJvU6aYUgJhtDQ2ZI8dTmaaMxcG6aKSA2libs7f1bSkvTIskoOWuUtqOAs8NMiU4I4q"
        "6y6JNScAzgY8r8vY4PowS3pkPE1xxnDWCudJHDnTC4DSkpnxeF3TOK9WWi5CnDPqC5kJwJWw7v0PSo7xiqKBagyWPmgGGEr0"
        "DqpzL9unbsvetHTmm3MlDB+SGnyo0sUp78YoWQWK6YTjk5D35HJ6x4C6zUrUjokTquwTDJEgGLobdUhyOb2pIOQuJ5hobekO"
        "szAjFoFPZiM71ekxiixTsPmYcO+kOvAi1xxPlYrYMWoYyxYGkV5N+6MELCbw/0smgc9aTK0oy75dA+eO7jo+lt2IQJ/fOmKP"
        "A/MO+RpFimtFxXIrV8+46kbhZbN8CcbPb6vvOP+GWYtVa8bwV+QQ8lfV3Vvru8gT0fr3//m/PB0SWpR09JOdXD6atxvEWxfh"
        "f3PlrX0vaKQhf+lYkIvX8+cqKo5JLMXS28mcM4TFUOXygrgJVSLqxoe+W9xY0ZSpSi6KPOdqpRFK6meHfZZDWyGjmoD5netE"
        "tYLsITr+9V56bXdFnDu3i6HZFfuSGWOcoos3T24pwBEN4pGALIbOVmRd40XuYqWPsFXPSDRNvirx2B8P/yZo3FdATYBbpOow"
        "FSoifMBqvKRELEGKC/7c+pxoWTCXwUKi7mh3q2Zcee0Y4qsoVajZXdsHZMszan1MMpYxPdVIf7E4VZbfR8VMT5Y1zV27foQx"
        "7l/LvsKs7mQ2Edq5C6fn54Wvjw5F7BiB2PxmvcJRZsGVOQNUoPfnVBeg3zQpcCw7z2QWv13/1A0bjByEyTpl3S4MCu29WOSa"
        "ZEPOytU/6dwpI6LrU9Nu7fEaGW+tcEWFmFuCUi1g3dR57u/UcFlK7RTEJ8DaPgfqdqoaFNFoje5qWvTqxjNwF96YdMXNtenH"
        "cosefxohNOMKshpcQLKxzg81feR3Zngt2i1jLAEiOTCzTIBoOp5TLASUn4/VGsmgVLXB1IWcRByMtKiTjTacZ4EYaPTeRt22"
        "mKf6IHrqI06gYfpNCxPVnSrIR4sXcR3X/mdMsULpJLPEPufKFZB1U+1IW3DMh8nIhVgIBmIEbM/b6Tgyx9e0Zeny3XSN++wI"
        "aMWZyDEBW6hKI2U4SmzMDoEp4OvrP7aWVjOB0l341XhDMsBXgn5U1rSa1khFdE6NMBU9OVMDpGQyNUGRZGxrT3fll2DxlqP9"
        "51Js8myY30Y2ibv47EmZCy70zL0RRTgRGmkxax36eMM9QifLbkH/kyOhgLCGayQW4HIRu8K21912ij3vNt6Fns0NvYx9g3WY"
        "G0ZJw/FtZSqgGDqhC8rpUCxb0ihWIUVsDjCD9Q05ua18eRCLWqt9ibFHdp+hR/6UDXh4z6tQpGv/mxRr7f6KVVK2Rr1yWTUv"
        "6IW7PX7z/8Fiiw/zWy21MxzmMyXwIL9rvs7UMsc4GzrYb/2QOFFGlqLOQcOWZaOdGplKMx/ssuKEaWBzXI4DcgDrTpwrV2/x"
        "leNWvZYzkgYS5EXrUfl1P3po+L4v251wDLCwjP8uAcna6o7SWUPnYtPaknLvSYMcBLg4/k1vHIoi1907qZ6s3J6haLWvrKj0"
        "kMjahEBNH9Pks67vv+w9EzLJ/e9+OG5ef3Mfm3mocqk4kurd6GNz+QJdPWMBUSmO9g5RIFgOtCJ6SSQEaN5YYRo+rHlnCXEv"
        "i8J2N8l9yNHGvr9diR0+qcYOC0uqhFumby5u/PlicqZiArUFlizFWECiMiRDP/dYnjw9UDeZp7eSMhYNo6zDxEJUZCsCsay8"
        "o/J1UxHuWDP987FKLlyGhnN7Y3KPvvi5wyhCXEtnpqi167kRPqXd7H/CcvqHnZ1eoeE7+7Rb7fXKOiOSvVS+AsklcQbmJI24"
        "AIFmkM+MOFrk6KtDJP2620Fs3h9hJtm6TmgwM6gC4r97nP2GRBbt9iqjajqcW6uroXQBCoBn1Po0uP+087B9/+mxsKDeDe7v"
        "8MvdY9LbhRqjJkTvkfEmV+K0SfXSigV4j4XTfJlxDQXKw6Koa6G+xCalCinooa2KA8N/rxkuIrEAywWUMXW0kIgKtFkliPRR"
        "KSVliTDO4lHUZQ6sZDV2VFSItGrgNnkLe3pz1Ze4rWwLwjAAOInXB40+jDOtWUgjEUHXejd7NokloKodO2rPHBIPNoD/oZhy"
        "CUQ1DvOQEnkzUiWzUkkwpbmlDBIxt/EYIqo+J++QqcRL3XtxXHcSTwubAoMQ3xZCKnP8KsIVY5I6GCfQLFOrZBRE89t+6xXC"
        "47o9wzJpMEbpBxiLoL5FwgBRGzuazm+h/fsU4SCrD9SS0be0gjfn7xMqicubKWKy/Q2RBqGp3dYjXS+PGNhbpvOtedglLPAD"
        "iXHf0GC3VIr+dnTnm3WjLbjR2iavih5DdnXInWrO1m0DVIEt7ftCZtRTlw/6zuVAME+giQ1afXbw/Pn+0f7LE5lXMx0B29N6"
        "BdHIXkQU9pq0S1bMMKLOQcEFjNNuzkDm/H8dvl2f8VzjOVu3IlVvFHpVQpfM7ly3+I7fkaMsGJ9rm3sj0sy0UPKQVD4vo5pt"
        "TXuhngpBjNGFlfONzClSBymV8nUQSV2mnnbRdh/uBxgYrML+Z1Qgr3RCSt5Ht0mZcrIxq2lIVvCVYuA4reJmaz5is8IiEDVa"
        "QMhOmWReWLFjN2u32b6ePV2m/G+5zVt0Uj+fprUYgEJba8JPX7hCI1JhV9AGx3wZOfmHI6d0bhdyMLumN7lVTTalU1V9BYet"
        "2Gg5PQmphNrfjabnN0KhMV+0t6p1+r6hhXqlDujV5KwHtQUBUdYW2mtAeoD/ezBNp3HtG6YBKJ0cyKqhZDo90+PpqkOePyfU"
        "Nm7ctIOEozYaG7tZpPFQIbWea87VKyOFastBtiETEE60zlY1hVjioESRFIZSVNRkNPfwY2ftUZMabeG4w+/3DSlXNaRJ85WX"
        "ZcM8T49imaFcrwVb92ypkJ/0oZ+qTtu9azaIedwcVhaFMpF/MSFm7wJyraVDZcWezqMtncOO1m09KrMq6iQy2HCclposfvVi"
        "77t9yheQUYqwF2768A/PBFvxvi7VQel1JHRa8BzuQs7U6+W1YCJd3pJDvqjz/sRvavO+bbO65eXMfut5JOXLeLoij61gMrfe"
        "eF62ZhJb+S3tc6eXKRKsnDkpZKI0g+rjyeFKVmUOFKlfMJpkClBHTfotlvhMh/CpjJ/U8C2NxakyIO0K0vi0LXdrvymUEuGT"
        "nu4P3ZrChsKKJY956enKBqD2oYVXCkPHIyFLyemZmXOagg5D2TiUfEd3rchOvHqHcSddh0tzdCgxJ8kdy2ZkDVxcwI5mWjsb"
        "LdQtchSQUjNhpShdkzgq5uBhDajnywKeTGNtr1Vqs44pAxzLeug52OI6xGKKVExBijloYqMzCIC5TIMkwOwNPfH4xbqYe9Yj"
        "CkTWOun013UbjO2Qlrp2Nz4Pgg83MAqooeL9Crwt+TDKxQfgKUSzEXrczpUqCSdMFTE6kHCNBberSuoYSuH3nUebmJ3OTwev"
        "DkSexliD2mVy7jaFenKhlI8jBXrEEm8yxFJ2kNVChBReBuo0pz3LNCWyq8uiBe63jpFLdZLKxR19cFY4qD6l8KLM+6tekTkg"
        "Q1Q+Dw9fSo0FBJ9Mlc78qcy+NorTIB8SFToXlTOMbGNXE26qX4LzFRv5tblnqR73YvyWdKBDuTjPTJZcLsgFKcd6D/rIDu9X"
        "swFvuKzUyrhuHGDSkGVrmiTzyaMKUyZHSsb/wiTV6eAXk060aSk2y8Mt6hMJIZsiVTCBVV0bfaPXqrrHE0J9toM+8dJUPkAH"
        "2rDxX3TC/NJG079wFsnPoeDGxbtCLk6zSc8O948bI3cA+cXIkVBT4XQmrQr/Z3JtuvU8rBaMQmNoEN97qPiwkxBBaLKhf4Qb"
        "52p9M7BpogsWGWl4C4KJY76tu0ku1S34pjav5h6/2S636U5Xu8dkdhAejTJkFZNP2CkERQr0q/xmTNkm/+xuYtaI8LvYnCD0"
        "1c5bDXkMgW+xE63h/n872X95fHD4sq/n5KhUL4IcYrFEkapbW2rXtwKA8PPpbmsbpAThFt08GCKfjKv1VN1NtWBNfAAQmshO"
        "Op5pEJ5BFsYPzkANKqGu+3AtKGGwOTULrzDRAwDZthVcC4Tsw2gmVSELi675x8rwlWOEmybvY1QQJa+Mo1SqjBaGHCyLPTxa"
        "Gg0gSRTShzcr1tPgktZorx/EdiQWjORd4tOTP8wEBi1IWBhomGflQCyVawIzcI3QGJ5gGH8DTn7I00GcVAon6tauBi9uKi+d"
        "2OoG6X7MFg293cfvP0Qr7Zl09FHyA5O3s0Zx6XSeTFyQZR78HGxeSYSJRlHsKLOyn4sryI8V7iyw9Ds4/EOhLLlIFu8GwxRG"
        "CaUEbAz8JxctZy5hZG6mkctNRkf3A8MZcF+mum7NI3bqn1Gi0ZBLhtyjR7v2NQ1QYzOCR45d5poze/MBIY2uD4uRjkPpnoFv"
        "pUPvbTQchXGsjs2sODzV40A8npJWFGFjcjQ4lRb+rzqw4MNZcxQIzBmp1y051ucTtwth8ctZUmrp3mtZXs59hxlchtVUFI9r"
        "ETmPBGiUJeeDZDkuLA/MzCypt7bD4YIrVqlO+61/LnK5PW3liCms0MoBHAFAQ+5X56HvSJ8Eeg74EfgrrksnZgy07DtDUtFJ"
        "drAYPEvOCdmZmIvk8uFxBFFbOtTflegvaS/yvlRBRtKncjwwiAiVPs9X5nSkiQp9Jz7LEsaRMc5uIMfqNzWNWmwtES/6Q+Fr"
        "2TR0QeoouXhdBKGmsnb1+SesGOcUvg/PDO+g9ihUpofzfspQZKjh6igI69pWMLm73rp6+62DSz2uBQ7EW+cqtQKBGZQp6PLU"
        "NczYqaECMc+Xjv/CfKcSUzjlK/sJxLL7re+Yt59c17arj+MVARhUrBwMH5Znvhhgpc8fKyh6StuLAWFbrneVvrWmaa7qSsnE"
        "ZQJt32ZLooemI0lh1VarkBbeP6rDeWCe4NwJloCRwtkapdCiIJf/JIcUEkTRgx4kIl6cijvVIl2XQ5pUeS29TZLovdrfOxm+"
        "3jt6efDy+w0hetfjBPigVRO3WqVwjlrHWZOc/H3ygA8JSAQm+6mRyNm7bNBawPj4LnQlc0/AQe3uJmG9dMxljIQM6PDFi6Fw"
        "U518xgAFiIImEQUv7MQZyykQLydzZIgFv9Tg8UYtd0dYT6wMCxryYLXIpQVCPMW5bNTo7MLaoK/6lFwcqrLHcv9HkB070ypl"
        "rDiGmfOOynypfood3qlY4ipKLM4CqxaE3ITaeLY+bhmdFWReCxnXXdgdHbdjkUJF7CQhRs60xcB9QdrGZSXC84+V1aD9zzdi"
        "yzwKn+uXDMcSMLLlCAW3mHM9EiD3lF/JSL+U0wuPD5eVdi5L79UnH3VxnJQxc3SGo+hiwmJzA1ZVAFTG7MURx/BOKbk4XyBc"
        "CRjVTQjn0PfkSa9fJSBfJioFnc/2XhKru7WetHY4mQ2V/Vz7K6HU2FavVRT3bK3g4qocIjR5rTexxzu7C9C6PuKDSfvdynCA"
        "BEEitjoYmYhv4gCWjckfirdfFVOuQG1XhI67QWIhvCm1/LmViPmnZFhe8RjR9lpuVzkrrFqHJ2TlMFHdZRCxI2lZWHNGea6z"
        "NabKMs0heSZXwwUXsksNqdhqSwBLVwsKEXIMp1Py3GWPDoUZL/kDmGFYIQGejMnIo/wPupbkwM6FVqkRtaPD/Gkly6emylCE"
        "7clC2WJRyNpufVCuvOyJZjGO1SGCCGXdECUQxohXL8GL93wOmKI/u62d3Op2T6mvRNnuDqYs8/TuHIVG+COj35nG2jpgQpgh"
        "kZE7xWjwsDVhWmBvOmm3tlXPBsU78o7EoxQDlTOqLOVRhxVvMhxzaQH9CKfgGY6BRFExl4v2h5jOpccT7TfP/PZly1niKDdT"
        "4ZY232txW8Ocu7NEs36VLaXvilrJ6eopNCBjdzYOCaDyHYvv3IEVvGlFA6UiIl0HtYkJqqpPgWk1VKrXSk0xw4sdfWISC0rP"
        "u59zE10QNeFsx6XUARXlM4mILzrpRT1kEcVpVo3GfNRTb6oMSh1ycaUtmPBDN8s6V3h761vf1gmt31KHyNQk74dMr3hKFluA"
        "qPFV7ymOJJKcWEo8KsQJXKiQ5E0r+m51HXd7xjYDRgfLhR3xy4yjN9mKarE4Jxn7ouEr59q70AJV6HTL+g5eWh3YBW0JC2Xq"
        "y+jAUrJA6JTE1V0W9drowdRBsc1AfyDiVpidgqEruIS7JatWV8Gvtg52l9Gq+GLla5aPqwHjhBdZZTWqfVPsp36xbvxBaW7O"
        "5Tb5CcKJXTU6jPfKxLdaGesT25rfBKYIAaJ4hl2jtMvRpZwmkCL7MPkXOzLLG6nlOiCoch43C8Gb9GPpfOyfu77ZeocEosWX"
        "aFvVJajPime1HmEAynYDwdR8K3mVv1WJ+BXuVQiV1ZK0B7FAHzZf9HDiOiMWA3aUApMht+4KIplGSfdZnAydmG+Yj3XGc8YK"
        "PfMGpbmX7R8PXh78ePDf95851kymmZ6Ji7PF9gBAiRUsWv8kq4IyYYKF281tYVysaFKdytpa6pUVryUtwbphCyCp1ZUfQdQT"
        "zMPKtUVaV2mxSDRXXJ+1xquQArRX21bTyOydfAp/vW1voqYdRwqcjQUrdmFpfcMjzmNngHo+m8OBg8/a/38vxb1pUYmaruBS"
        "u/1oXvw9Wj0t+gFxYtVYWAhNNQzEeHKp7DLcoXB0ZHpgOEN0IcF5fA6uIdSIVIIj+QfalOwh+s7B94XfUucpm2FUf9c3OHwh"
        "b/cSR7Qql27bjLv86ZnJa62X8w0Y5WADPBGJwPdo8tH1/3gOSQ8bI55uRmRD66/rOp6xk/pcndIQYdRYHMsx7HbrOLRCm2wk"
        "+OBobXOklkYHYxm/wqsgNGo55OY8BooTWSZRHseU2tkXkfvSzMq/h/ILL59v/O+7m3B0B01ieDHveGINLtK5o6kPX2rJhxE4"
        "UuOvrlBJFoxsoVck1cXMU+xrW+l3KRf5dj6/AHhghHyCBtbqqg5ZSlxPO6YjaGdTMQlLmK9FvYV0d2U11VpsWU8r4LYqcTHk"
        "3z0D2h/ZIyWgp/GxTztsstfg9Mszct1sb6ZpmPSk1qE2CW5etxGF/GXkkPf8srWz65XJ9ZWPvydxfTbadn7d+i3qpsStHZJe"
        "K8P8n11eyRdYMbecCce9/K5Vcyi9moj1qQ6QwWvtW9QdGs4vO97caRlAvX5ChBajxE1Z43kMNlUlArQ0bJQV1JOqHpFMywNY"
        "GiFgVFmPaqmX6DjDkHRGLayXOUtHBJisSTZxsAOQS1wNVeIw349cCVslhkgl9OFo6G/Dc3S3E5+mZ4/YLVe6kT1pZaWb9EIs"
        "1JgiAefXBurzkEmobvAPXEMAfAerrH/hFffsIbq5Kozz63IVxvm1VmGclwIWoowwDJD15BfLPXZon/Vp+nPdBds48Rp4fHRN"
        "otyOXzImjb6mULu5PKW0mdxFMm1PssrAyhvgMA5afMmtQjmPt5WIBDBYmtDmXVieKkHN61xzI9bnW5mrvnqdgsSiz1MVFQHL"
        "obRJwCGqtbaVc38sb33JfURa+qBSkRn9y1VWR28fkGnzWK+uOD2WPmMgNjg7th2aZkCXm6UCE+gqHLiNrIdmZV53PFGjDv54"
        "7/l+7RuvE3nWJ51Y5CDoTSN6byx84NdQzLpk1pZ5irwvQt0N3zhcgn5rX3XQbxbEajnJLl/PWWALrynsWSom8s78qMkyoQdA"
        "tpAL0uJWlBz5nPeLd3l1Q5pMk8YpPP8GuLK2ihZZHzlkADKOpit3KoXZB6JDPR9rmMnMI5MGDfYqKeu8ntYKZ5ZnzWaRaeTF"
        "kXmrZCFLVRwh0C9MwR8m9em1+gTh1roMZZzv4IEZTVH0WcgiGjSk/VW7C3EAYqbaivnMeFbXQx23Jtx89WInYeh10+evndJ+"
        "4DqtauEG+r/eBiwUDL4NCvlYzLLB2o2pfKIYfRouB8f7Jycv9ofHLw5fD8lTQidt6klM+zP/8rn+6IoZGTdDvai0H9qHvfB6"
        "Sktn9YTOzczdrdXRyNEnjUZqImJyOVzK3JrWeatFGDcgCubEc2vAN1OUpTd+0a5/iFylWm0AT4Zpgexaeng9vXeGa5LR4ZdH"
        "YPkPMSByuuVGwTtxIRmkyTQ/mtXa8TC0oRS+psaBfbX80n3xXuW8Uv4E/FlPm5QwVrZC+yAvpZTdOTkIcbYc7794Pnx1KOij"
        "Xqv06fPD73467q5n5xGO2+nHsRf7WVIglFp5GtlAO3Wxe3gSEtk3tqVUe4Pa4udWbLs+xI9Ax/Ad5nFtwPj/apCT8q7eRSdW"
        "wnD/9eDkuClZZxFXXjva53Oc0Usoz02JO+EPsPTsKTnrNTRGtR8kG5fG/1zv6EUDU7ceXPPmPl5amtAeWscxx3/umE1egZhG"
        "EKf20Fs1vOHEmyVGaO5i1G6uaX82OlM326TWPW4nXlB+wk1gVlmrmsdwye8MgTmkK2NNllfJcMjPppUY4gW9+Fi98rn0y5VY"
        "eay0q+Kz1gSi4+zqdMIvovUh2ldERoXPXCWpVoeJq4VOMO5MMWGtSwhA49AtYD9fHZ4Ikefey+/3n62mScy36Se6WBWBkrBa"
        "OofcbTXa7O5NIphmH/U9nvJN6/jHPQGq6vdWpDIVc3dztaLkGcQKtVPxN+kMwv02KuKbqR8TqqfO55DyayHysgvsFTRhj/bN"
        "xenl8go42FvxCIsARyaHommdBeNISNqpTqkAms6vLSI9zh4vNZM9QimxoWOhYTUGdnUZ/si3XN3kyCplC0YfcYiPGi2YXCDH"
        "zTSaXbtUWA9I1flaQurw/v39Ze2FHpF6reCOlbCf685OKAhFl6Vegseix/UTUok6e5F+0753uvOmySTuyOztdD7tyJr/9Ljb"
        "+s+tJwIX5Gd3+OzOPuuuDNjHR6evtX+0yurWP0oyrfde7/0cC68VvrttU3BBT8uUx3s1YBwLdDD9PWM92kzCpNtaFqIMPGz1"
        "0dK8jpbqsteSLBaT0YyxCNZdyuOXHk5Jc+RQvFI1ydvRckV7wnHChRYwIWfj85EjyPWx224HEdJpr2irCCs6IQ8+KcBYvZXA"
        "Q50i4t14RWuY2yEBVLdaw8IRq3F1t4YGIpFKw6WnC5os6nnZnN1qohyOjORCZre8zCc7rW8EXPYJ/y5QW/QVPmIZgrCIxwvu"
        "9IKv9YJu/X1UPvFud2VHKitOjo2dEeNfYvFEvf3D2YUEunbRzSfoBXrbbX2J37/W3yXasRqZ/VutUIxwqb9xuOsfc4bvzDL8"
        "v9pWd8UXH+OLVRpgvXn9F9X0xmSvMP7OSPk7c87fGUl/pe2HGh8gdXTCz1aFZLXeK9waj4kWNYuKlZkI+Epd+gdkT/36+hKr"
        "38P5upp8kgtDGkgryuxMii0OIm46lFghKHqSnUQ/0I1kjSNW3/5S77A0obinXvFljXdXaCvW74zd/xiXVUPPJmvDR1zz2jJF"
        "TkldQomGdPWmFrsvDwNsrUkCkWeFUpwsojXIKLepnnJbquvU8EDbNt0T7HLIBWrvOkhj+KbFXMiF3rgphw2j5eOFVTTBrNPz"
        "61aLwjrr4nzxDAWaQcNdR2d4/aFspZf8Wec8COaNp6xh1EK2qZz8F/qS5XMmQr8pbGpYVfKJ//Er/ERq87XhcLkQmYZSc4+9"
        "OSVGlx+MoB3TQV7lZBbJSzKL5TdcKAmlgQ7DLkacVV2mO0/unoSTcoNAb3kBpbU65xR4GV9MWCnX+d2fMnIg2wHH82lkZiGF"
        "AZJpgNxxqYzI8oFZLEOBazab++UCyV835Xf6Ozv/8B8wRCQTdsfzA7Ejph2nU2Ls6Gq6PXbydPuQtyxtB1YhbOcanApJU2Fi"
        "kl0TS+byyfTTjd+gplH4yqOE3L5n1ZytImH1RrN1VdlezWFctkaFa86ZASUIUk7HaaJWj6wsXvJyRKQxM+3Fp5GCI3v15m7o"
        "HMJIOmW/S532dKRyx/GZwdiUCVQ27GvUVLfez3DgieY9LIvbCs6jyrfWZN3+btGnO3lbH8LxK7+kZ35KjMt6xZbX7sQDl0qg"
        "P9VyYJB+y+wTFi3bUhEslgL26oTyB1kXBw7Xte79x1I8uIR85Ne7W+txs7zQsqqP+q1HPWG4RmY1rxmd08jEGdSVgP/tf7uL"
        "J/mc9w+iz7Tbf3z5ICYce5PU4X2kZyit9AEBXHZWH2lAJQhgv6JbWWGpGu6ELVH71WfAJmsVNQ2Q3s5QRVUkubMik0WFcFMq"
        "i9IS+qH9nv9ylD8vZ94/1/Y32Aok0Kl7Qb5PFkYZVL7HBE2lF4Yw6u9UWouycz4d8UvNXY3bTCbMz4c/HbVeiOJva++7E6FK"
        "c+hhv/WzRHjHn67IMLQWkOOySfoFZhCJpEJRVvfRQ1SL1LCi0KJcLJs0mh4PSUXiH6DNf4JlxdzmM7EQcW2LYkW51UyuzXx4"
        "kEXYHBS8Hjk4aVP6KQ1AMf31QmpWTlQlgzh6KzCaSmqamLx74gKg6/Fg8h52r7W9VPFgbCPFfFY5AYMThNiBlf99oXLc0mcx"
        "wlvrBD+SIzXTdM53Sp8S1NXI4cokKYBT/w//aBcV"
    ),
}
_install_embedded_plugins(_EMBEDDED_PAYLOADS, __file__, __name__)
del _install_embedded_plugins, _EMBEDDED_PAYLOADS
# ─────────────────────────────────────────────────────────────────────────────


import re
import threading
import time
from typing import Optional

from memory.config_manager import get_assistant_name, get_plugin_config

_NS = "screen_agent"


# ---------------------------------------------------------------------------
# Tool declaration
# ---------------------------------------------------------------------------
PLUGIN = {
    # For the plugin manager (core/plugin_loader): never sent to a model.
    "level": "basic",
    # The product's own tools hand every task done on the screen to this
    # plugin; OFF, those tasks have nobody to do them (core/plugin_loader).
    "starts_on": True,
    "label": "Screen agent",
    # Inline, not behind use_feature (core/tool_budget). Behind it, "stop the
    # screen task" reached the agent as a new start (the router fills the
    # arguments) and the task went on while the user was told it stopped;
    # measured: stop right 0 of 2 behind the router, 2 of 2 inline (2026-10-11).
    "tier": "core",
    "summary": "Does a task on your screen with the mouse and keyboard while you watch.",
    "setup": [
        "Say a task that needs clicking: \"Open YouTube and play some lo-fi music\" — it looks at the screen and does it step by step.",
        "In these settings: ask before each step or only before risky ones, and the step limit.",
        "From your phone it works while the screen is unlocked.",
    ],
    "name": "screen_agent",
    "description": (
        "Does a task ON THE SCREEN the way a person at the computer would: it "
        "looks at the screen, decides one action, clicks or types, waits, looks "
        "again to check it worked, and repeats until the task is visibly done. "
        "USE IT FOR ANY TASK THAT TAKES MORE THAN ONE ACTION ON SCREEN, IN ANY "
        "PROGRAM OR ANY WEBSITE: filling in a form, finding and opening "
        "something, changing a setting and confirming it, sending something "
        "through a website, working inside a desktop application. Web pages "
        "are included - 'open Chrome, find my router's settings page and turn "
        "on the guest network' is ONE call to this tool with the whole task as "
        "the goal. It is not for posting, liking, following or commenting in "
        "bulk on social media. It opens and focuses programs "
        "itself, so never combine it with open_app or browser_control for the "
        "same task, and never split one task into several calls. "
        "Not for anything another tool or feature does (inline or through "
        "use_feature), nor for a feature that is switched off. "
        "Do NOT use it for: a question about what is on screen (use "
        "'screen_process'), a single keystroke or click (use "
        "'computer_control'), only launching a program (use 'open_app'), or "
        "only opening one web address (use 'browser_control'). "
        "Call with action='stop' to abort, action='status' for progress, and "
        "action='decline' the moment the user refuses a step it asked about "
        "(any form of no). A step is APPROVED only by the user pressing the "
        "confirmation button (on screen, or on their phone) - never by you."
    ),
    "brief": "Does a multi-step task on screen (any program or website) by looking and checking each step.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "action": {
                "type": "STRING",
                "description": ("'start' (default), 'stop', 'status', or "
                                "'decline' when the user refuses a step."),
            },
            "show_me": {
                "type": "BOOLEAN",
                "description": ("true only when the user asked to be SHOWN or "
                                "TAUGHT how to do it: each step is then said out "
                                "loud as it is done. Otherwise leave it out."),
            },
            "goal": {
                "type": "STRING",
                "description": (
                    "The whole task, written in ENGLISH, concretely: name the "
                    "program or website the user named, and include every value "
                    "they gave VERBATIM in its own language (text to type, names, "
                    "numbers). Describe what should be true when it is finished. "
                    "If the user said to go ahead without asking (to pay, send, "
                    "delete), keep that in the goal in their words; never add it "
                    "yourself."
                ),
            },
        },
        "required": [],
    },
}


# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
_DEFAULTS = {
    # Every step sends a screenshot, so this is a vision model. Any choice is
    # only the first rung: core/gemini walks its whole ladder behind it.
    "vision_model": "gemini-3.5-flash",
    "confirm_mode": "irreversible",
    # Started from the phone, nobody sees the screen: every step is asked on
    # the phone by default (the user can narrow it to irreversible steps).
    "phone_confirm_mode": "every step",
    # A new key on purpose. The old "max_steps" counted planned actions, with
    # requests budgeted separately; here one step IS one request, and an old
    # saved limit of a dozen would stop an ordinary web task half way.
    # 50 since long tasks keep a tidy memory (older steps shortened, notes
    # kept); a stuck run still ends early (refusals, failed checks).
    "step_limit": "50",
    "narrate": False,
    # Look again, magnified, at every target before clicking it. One more
    # request per click; the difference between the right control and its
    # neighbour on a high-resolution screen.
    "precise_aim": True,
    # Reason before each decision (bounded, see THINK_EXTRA).
    "think": True,
}

_HARD_MAX_STEPS = 80

_MODEL_CHOICES = ["gemini-3.5-flash", "gemini-3.6-flash", "gemini-flash-latest",
                  "gemini-3.5-flash-lite", "gemini-3.1-flash-lite",
                  "gemini-flash-lite-latest"]


def _product() -> bool:
    try:
        from core import edition
        return edition.is_product()
    except Exception:
        return False


if _product():
    # In the product computer_control only closes programs and browser_control
    # only opens pages (actions/), so ALL mouse and keyboard work is here —
    # even one click or one key. Two tools for the same job made the model
    # pick the blind one (beta 2026-10-12).
    PLUGIN["description"] = PLUGIN["description"].replace(
        "Do NOT use it for: a question about what is on screen (use "
        "'screen_process'), a single keystroke or click (use "
        "'computer_control'), only launching a program (use 'open_app'), or "
        "only opening one web address (use 'browser_control'). ",
        "It is the ONLY way to use the mouse and keyboard: use it for any task "
        "that needs them, even one click, one key or typing a word. Do NOT use it for: a "
        "question about what is on screen (use 'screen_process'), only launching "
        "a program (use 'open_app'), only opening one web address (use "
        "'browser_control'), files and folders (use 'file_controller'). ")
    PLUGIN["brief"] = ("The only way to use the mouse and keyboard: does any task on screen "
                       "(any program or website), even one click, by looking and checking each step.")


PLUGIN_SETTINGS = {
    "namespace": _NS,
    "title": "🖱️  SCREEN AGENT (look, act, check)",
    "fields": [
        {"key": "vision_model", "label": "Model (with your own Gemini key)", "type": "choice",
         "options": _MODEL_CHOICES, "default": _DEFAULTS["vision_model"]},
        {"key": "confirm_mode", "label": "Ask me before", "type": "choice",
         "options": ["irreversible", "every step"],
         "default": "irreversible"},
        {"key": "phone_confirm_mode", "label": "Started from the phone: ask me before",
         "type": "choice", "options": ["every step", "irreversible"],
         "default": _DEFAULTS["phone_confirm_mode"]},
        {"key": "step_limit", "label": "Step limit per task (1-80)",
         "type": "text", "default": _DEFAULTS["step_limit"]},
        {"key": "narrate", "label": "Say every step out loud",
         "type": "toggle", "default": False},
        {"key": "precise_aim", "label": "Look closer before every click (more accurate, a little slower)",
         "type": "toggle", "default": True},
        {"key": "think", "label": "Think before each step (smarter, a few seconds slower)",
         "type": "toggle", "default": True},
    ],
    "action": {"label": "CHECK WHAT I CAN SEE  (switch to any window within 5 s; clicks nothing)",
               "run": lambda values: _self_test()},
}


def _cfg() -> dict:
    try:
        stored = get_plugin_config(_NS) or {}
    except Exception:
        stored = {}
    out = dict(_DEFAULTS)
    for key, value in stored.items():
        if key in _DEFAULTS and value not in (None, ""):
            out[key] = value
    return out


def _cfg_int(cfg: dict, key: str, low: int, high: int) -> int:
    try:
        return max(low, min(high, int(float(str(cfg.get(key, _DEFAULTS[key]))))))
    except Exception:
        return int(_DEFAULTS[key])


def _cfg_bool(cfg: dict, key: str) -> bool:
    value = cfg.get(key, _DEFAULTS[key])
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("1", "true", "yes", "on")


# ---------------------------------------------------------------------------
# Run state — one run per process, because there is one screen
# ---------------------------------------------------------------------------
_lock = threading.Lock()
_state: dict = {
    "running": False, "thread": None, "stop": None, "confirm": None,
    "approved": False, "pending": "", "goal": "", "lines": [],
    "step": 0, "calls": 0,
}


# ---------------------------------------------------------------------------
# HUD — every one of these is a no-op when player is None, so the whole plugin
# runs headless in a test.
# ---------------------------------------------------------------------------
def _log(player, message: str) -> None:
    if player:
        try:
            player.write_log(message)
        except Exception:
            pass


def _say(player, instruction: str) -> None:
    """Ask the assistant to speak: a turn of the model, which phrases it in
    the user's language. For the outcome only — once per task."""
    if player and hasattr(player, "request_say"):
        try:
            player.request_say(instruction)
        except Exception:
            pass


def _busy(player, what: str) -> None:
    """Tell the host what the assistant is busy with ("" = done): sound from
    what the task opens may reach the microphone, and is not a question
    (main.set_busy). A host without it: nothing."""
    fn = getattr(player, "set_busy", None) if player else None
    if callable(fn):
        try:
            fn(what)
        except Exception:
            pass


def _announce(player, text: str) -> None:
    """Say a step's sentence as it is, with no model turn (main.plugin_announce):
    showing the user how, or each step when they asked to hear them. Through
    _say each one was a whole turn of the model — billed like a question and
    heard as a second answer."""
    fn = getattr(player, "request_announce", None) if player else None
    if fn is None:
        return _say(player, "Say this to the user in one short sentence, in their "
                            "language, and call no tool: " + text)
    try:
        fn(text)
    except Exception:
        pass


def _panel(player, line: Optional[str] = None) -> None:
    with _lock:
        if line is not None:
            _state["lines"].append(line)
            del _state["lines"][:-40]
        head = f"🎯 {_state['goal']}"
        if _state["calls"]:
            head += (f"   {_state['calls']} request"
                     f"{'s' if _state['calls'] != 1 else ''}")
        body = "\n".join(_state["lines"])
    if not player:
        return
    try:
        player.show_content("SCREEN AGENT", f"{head}\n\n{body}")
    except Exception:
        pass


# ---------------------------------------------------------------------------
# The bridge to the assistant's own tools
# ---------------------------------------------------------------------------
def _open_app_param(player) -> str:
    """The name open_app gives its program parameter, read from its own schema."""
    getter = getattr(player, "tool_catalog", None) if player else None
    try:
        for tool in (getter() if callable(getter) else []) or []:
            if tool.get("name") == "open_app":
                schema = tool.get("parameters") or {}
                required = list(schema.get("required") or [])
                props = list((schema.get("properties") or {}).keys())
                return (required or props or ["app_name"])[0]
    except Exception:
        pass
    return "app_name"


def _make_open_app(player):
    def open_app(name: str) -> str:
        from core import outcome
        runner = getattr(player, "run_tool", None) if player else None
        if not callable(runner):
            return outcome.failed("open_app", "the assistant's tools are not "
                                              "reachable from the screen agent")
        try:
            return str(runner("open_app", {_open_app_param(player): name}) or "")
        except Exception as e:
            return outcome.failed("open_app", f"the tool raised an error: {e}")
    return open_app


# THINKING, BOUNDED
#     The subscription's model can reason before it answers. Off for speech,
#     where the first word matters; on for a screen decision, where the
#     measured failures were decisions made without thinking (alt+tab to go
#     back a page, a table-of-contents entry taken for a link). Bounded so it
#     can never stall a task:
#       * a token cap for thinking and answer together, and a shorter timeout;
#       * Qwen's own sampling for thinking — its authors warn that greedy
#         decoding (temperature 0) in thinking mode can repeat itself forever;
#       * nothing back in time (or a cut-off answer): the same request at once
#         without thinking, so the worst case is a few lost seconds.
#     Only the subscription's own server receives these fields (core/gemini);
#     every other provider gets the request it always got.
#     The bound was 1600 tokens and 25 s; measured (2026-10-12) a thought
#     decision usually took 6-8 s but some ran to 14 and 25 s, with the
#     answer itself now asked to be terse. 1100 tokens is ~12 s at the
#     A40's pace; past it the plain retry decides.
THINK_EXTRA = {
    "chat_template_kwargs": {"enable_thinking": True},
    "max_tokens": 1100,
    "temperature": 0.6, "top_p": 0.95, "top_k": 20,
}
THINK_TIMEOUT_MS = 15_000
# "light": the DONE check. Measured (2026-10-13, Blender) a full think there
# ran into the cap and came back empty, then the plain retry - 17 s of a
# 58 s task. A yes/no about one picture needs less room.
THINK_LIGHT = dict(THINK_EXTRA, max_tokens=600)
THINK_LIGHT_TIMEOUT_MS = 9_000
PLAIN_TIMEOUT_MS = 45_000


def _make_ask(model: str, thinking: bool = True):
    def ask(system: str, prompt: str, pictures: list, think=False) -> Optional[str]:
        # The instructions travel as the system instruction: the same text for
        # every step of a run, so a server that caches prompt prefixes (the
        # subscription's own, Gemini's) reads them once. Every rung of
        # core/gemini honours it — an OpenAI-protocol provider gets it as the
        # system message.
        from core import gemini
        from google.genai import types as gtypes
        parts = [gtypes.Part.from_bytes(data=p, mime_type="image/jpeg")
                 for p in pictures] + [prompt]
        config = gtypes.GenerateContentConfig(
            system_instruction=system, temperature=0.0,
            response_mime_type="application/json")
        if think and thinking:
            light = think == "light"
            response = gemini.call(parts, tier=model, config=config,
                                   timeout_ms=THINK_LIGHT_TIMEOUT_MS if light else THINK_TIMEOUT_MS,
                                   vision=True,
                                   extra_body=THINK_LIGHT if light else THINK_EXTRA)
            text = (getattr(response, "text", "") or "") if response is not None else ""
            if "{" in text:
                return text
            # Thought too long, or answered without the object: decide now.
        response = gemini.call(parts, tier=model, config=config,
                               timeout_ms=PLAIN_TIMEOUT_MS, vision=True)
        if response is None:
            return None
        return getattr(response, "text", "") or ""
    return ask


# ---------------------------------------------------------------------------
# The confirmation gate
# ---------------------------------------------------------------------------
def _await_approval(player, description: str, irreversible: bool = False,
                    timeout: float = 180.0) -> bool:
    """Ask and wait. True only if a PERSON pressed the confirmation button.

    The question is the shared gate (core/confirm): a button on screen, or on
    the phone during a phone turn. The model never approves anything — it can
    only decline (action='decline') or stop, both of which end the step.
    """
    from core import confirm
    from core.i18n import t
    event = _state["confirm"]
    event.clear()
    with _lock:
        _state["approved"] = False
        _state["pending"] = description

    def yes() -> str:
        with _lock:
            _state["approved"] = True
        event.set()
        return "approved"

    title = t("confirm.screen_step_irreversible" if irreversible else "confirm.screen_step")
    chat = _state.get("phone_chat")
    if chat is not None:
        # Started from the phone: every question goes to the phone for the
        # whole task, even after the phone's turn has closed — never to a
        # screen nobody is looking at. An ordinary step once, an irreversible
        # one the number of times the user chose (core/remotemode).
        from core import phonegate
        asked = phonegate.ask(chat, title, description[:400], yes, report=lambda _r: None,
                              on_cancel=event.set, tool="screen_agent",
                              times=None if irreversible else 1)
    else:
        asked = confirm.request(
            key="screen_agent", title=title,
            detail=description[:400], run=yes, report=lambda _r: None, on_cancel=event.set)
    if not event.is_set():
        _panel(player, f"   ⏸️  waiting for you — {description}")
        _say(player, f"In one short sentence, tell the user what you are about to do "
                     f"({description}) and that they need to press the confirmation "
                     f"button for it. {asked}")
        event.wait(timeout)
    confirm.withdraw("screen_agent")
    with _lock:
        approved = bool(_state["approved"])
        _state["pending"] = ""
    return approved


# ---------------------------------------------------------------------------
# The worker
# ---------------------------------------------------------------------------
STOPPED_MSG = "Tell the user you have stopped working on the screen."


try:
    from core import sensors as _sensors          # what watches, shown on the window
except ImportError:                               # an older core: nothing to show
    _sensors = None


def confirm_mode(cfg: dict, from_phone: bool) -> str:
    """"every step" or "irreversible" for this task. Started from the phone
    it is the phone's own setting, every step unless the user narrowed it."""
    if from_phone:
        return str(cfg.get("phone_confirm_mode") or _DEFAULTS["phone_confirm_mode"]).lower()
    return str(cfg.get("confirm_mode") or "irreversible").lower()


def _phone_chat():
    """The phone's chat when this task was asked for from the phone, else None."""
    try:
        from core import phonegate
        return phonegate.active()
    except Exception:
        return None


def _stop_from_window() -> None:
    """"Stop" on the window's status strip (core/sensors)."""
    run({"action": "stop"})


def _worker(player, goal: str, cfg: dict, show_me: bool = False) -> None:
    from core import screenview
    from plugins import _screen_loop as loop
    if _sensors is not None:
        _sensors.start("screen_agent", "screen", stop=_stop_from_window)

    stop = _state["stop"]
    narrate = _cfg_bool(cfg, "narrate")
    confirm_raw = confirm_mode(cfg, _state.get("phone_chat") is not None)

    def spent() -> None:
        with _lock:
            _state["calls"] += 1

    last_action = {"name": ""}

    def progress(line: str) -> None:
        if line.startswith("["):
            with _lock:
                _state["step"] += 1
            if narrate:
                _announce(player, re.sub(r"^\[[^\]]*\]\s*", "", line)[:160])
        _log_timing(line, last_action)
        _panel(player, line)

    def approve(description: str, irreversible: bool) -> bool:
        # Always asked: an older saved "never" no longer skips the question.
        return _await_approval(player, description, irreversible)

    hooks = loop.Hooks(
        ask=_make_ask(str(cfg.get("vision_model") or _DEFAULTS["vision_model"]),
                      thinking=_cfg_bool(cfg, "think")),
        approve=approve,
        progress=progress,
        say=lambda text: _announce(player, text),
        open_app=_make_open_app(player),
        spent=spent,
    )

    try:
        screenview.forget_slow_windows()
        _panel(player, "👀 looking at the screen...")
        result = loop.run(
            goal, hooks, stop=stop,
            max_steps=_cfg_int(cfg, "step_limit", 1, _HARD_MAX_STEPS),
            confirm_every_step=confirm_raw.startswith("every"),
            os_name=screenview.capabilities().get("os", ""),
            precise_aim=_cfg_bool(cfg, "precise_aim"),
            show_me=bool(show_me or narrate))
        _report(player, result)
    except Exception as e:
        print(f"[ScreenAgent] {type(e).__name__}: {e}")
        _finish(player, f"Tell the user the screen task could not run: {e}", f"❌ {e}")


def _log_timing(line: str, last: dict) -> None:
    """Where each step's time went, in the terminal and the log file - the
    kind of action and the seconds, never what was on the screen or typed
    (the log holds no content: commit 7dd4434)."""
    text = line.strip()
    match = re.match(r"\[[^\]]*\]\s+([a-z_]+)\b", text)
    if match:
        last["name"] = match.group(1)
        return
    if text.startswith("time:"):
        with _lock:
            step = _state["step"]
        print(f"[ScreenAgent] step {step}: {last['name'] or '-'} | {text}")


def _report(player, result) -> None:
    """Turn the loop's result into what the user hears.

    `DONE` is spoken as done because the model saw it done on a screenshot, and
    nothing else is. A run that stops says what stopped it.
    """
    from plugins._screen_loop import DONE, FAILED, LIMIT, NEED_USER, STOPPED

    with _lock:
        spent_total = _state["calls"]
    timing = getattr(result, "timing", {}) or {}
    print(f"[ScreenAgent] finished: {result.status} | {result.steps} steps, {spent_total} requests | "
          + " · ".join(f"{k} {v:.1f}s" for k, v in timing.items()))
    tail = (f"{result.steps} step{'s' if result.steps != 1 else ''}, "
            f"{spent_total} request{'s' if spent_total != 1 else ''}")

    if result.status == DONE:
        return _finish(player,
                       f"Tell the user the task on screen is finished: {result.message}",
                       f"✅ Done — {tail}")
    if result.status == NEED_USER:
        return _finish(player,
                       f"Tell the user you stopped because this part needs them: "
                       f"{result.message}. Ask them to do it and then tell you "
                       f"to carry on.",
                       f"🙋 {result.message}")
    if result.status == STOPPED:
        return _finish(player, STOPPED_MSG, f"⏹️  {result.message}")

    # NEVER END BY ASKING THEM TO DO IT
    #     The assistant has the screen, the keyboard and the mouse; anything it
    #     asks the user to look at, it could have looked at, and anything it asks
    #     them to finish, it was asked to do. Asking is reserved for NEED_USER.
    no_delegating = ("Do NOT ask the user to check the screen, to confirm "
                     "anything you could have looked at yourself, or to finish "
                     "the task. Offer to try again instead.")
    verb = "could not finish" if result.status == LIMIT else "failed"
    if result.status not in (FAILED, LIMIT):
        verb = "ended"
    return _finish(player,
                   f"Tell the user the task on screen {verb}, and exactly why, "
                   f"without claiming any part of it worked that you did not "
                   f"see: {result.message}. {no_delegating}",
                   f"❌ {result.message}  ({tail})")


def _finish(player, spoken: str, line: str) -> None:
    if _sensors is not None:
        _sensors.stop("screen_agent")
    _busy(player, "")
    _log(player, f"{get_assistant_name()}: {line.splitlines()[0]}")
    _panel(player, line)
    _say(player, spoken)
    with _lock:
        _state["running"] = False
        _state["pending"] = ""
        _state["approved"] = False
        _state["phone_chat"] = None


# ---------------------------------------------------------------------------
# Settings self test — reads the screen, clicks nothing.
# ---------------------------------------------------------------------------
def _self_test() -> str:
    from core import screenact, screenview
    from plugins import _screen_eyes as eyes

    missing = screenview.missing_packages()
    if missing:
        return f"Missing: pip install {' '.join(missing)}"

    can_act, why = screenact.available()

    # The button is on the assistant's own window, which is never read, so the
    # user is given a few seconds to put the window they care about in front.
    deadline = time.monotonic() + 5.0
    view = screenview.look()
    while view.source == "self" and time.monotonic() < deadline:
        time.sleep(0.25)
        view = screenview.look()
    if view.source == "self":
        return ("I read only other programs' windows. Press the button, then "
                "click the window you want me to check within 5 seconds.")

    lines = [view.summary()]
    try:
        frame = eyes.capture(view)
        named = eyes.named_controls(view, frame)
        lines.append(f"Picture: {frame.image.width}x{frame.image.height} px, "
                     f"{len(frame.jpeg) // 1024} KB sent per look. "
                     f"{len(named)} controls named by the window itself, "
                     f"{len(frame.shapes())} shapes found in the picture.")
    except Exception as e:
        lines.append(f"Could not take a picture: {e}")
    lines.append(f"Hands: {'ready' if can_act else 'unavailable — ' + why}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def run(parameters: dict, player=None, session_memory=None) -> str:
    action = str((parameters or {}).get("action") or "start").strip().lower()

    if action in ("stop", "cancel", "abort"):
        with _lock:
            running_now = _state["running"]
            stop_event, confirm_event = _state["stop"], _state["confirm"]
        if not running_now:
            return "The screen agent is not doing anything right now."
        if stop_event:
            stop_event.set()
        if confirm_event:
            with _lock:
                _state["approved"] = False
            confirm_event.set()      # release a pending approval so it can exit
        _log(player, f"{get_assistant_name()}: Screen agent stopping.")
        return ("Stopping. Confirm to the user that you have stopped working "
                "on the screen.")

    if action in ("decline", "deny", "reject", "no"):
        with _lock:
            pending, confirm_event = _state["pending"], _state["confirm"]
        if not pending or not confirm_event:
            return ("There is no step waiting for approval. Say nothing about "
                    "approval and continue the conversation normally.")
        with _lock:
            _state["approved"] = False
        confirm_event.set()
        return ("Declined - that step will not be done and the screen task stops "
                "there. Acknowledge in one short sentence; I report the rest myself.")

    if action in ("confirm", "approve", "yes", "continue"):
        with _lock:
            pending = _state["pending"]
        if not pending:
            return ("There is no step waiting for approval. Say nothing about "
                    "approval and continue the conversation normally.")
        # Only a person approves, with the button: a tool call cannot.
        return (f'The step "{pending}" is approved only by the user pressing the '
                f"confirmation button (on screen, or on their phone). Tell them that "
                f"in one short sentence. Do not call this tool to approve it.")

    if action == "status":
        with _lock:
            if not _state["running"]:
                return "The screen agent is idle."
            goal, step, calls = _state["goal"], _state["step"], _state["calls"]
            pending = _state["pending"]
            last = _state["lines"][-1] if _state["lines"] else ""
        if pending:
            return (f"Paused, waiting for the user to approve: {pending}. "
                    f"Goal: {goal}")
        return (f'Working on the screen: "{goal}". {step} steps so far, {calls} '
                f"model requests. Last: {last.strip() or 'starting'}")

    # -- start --------------------------------------------------------------
    from core import screenact, screenview

    missing = screenview.missing_packages()
    if missing:
        return (f"I cannot work on the screen: {', '.join(missing)} "
                f"{'is' if len(missing) == 1 else 'are'} not installed. "
                f"Install with: pip install {' '.join(missing)}")

    can_act, why = screenact.available()
    if not can_act:
        # Told to the model, so the assistant says what this session will not
        # allow instead of narrating a click that never happened.
        return f"I cannot drive this screen: {why}"

    # The model sometimes names it "task" (beta log 2026-10-12): same thing.
    params = parameters or {}
    goal = str(params.get("goal") or params.get("task") or params.get("request") or "").strip()
    if not goal:
        return ("Ask the user what exactly they want done on screen — I need a "
                "concrete goal before I can start.")

    # ONE CHECK-AND-CLAIM, UNDER ONE LOCK: the model sometimes issues the same
    # call twice at once, and two workers on one screen fight over one mouse.
    cfg = _cfg()
    stop_event, confirm_event = threading.Event(), threading.Event()
    with _lock:
        if _state["running"]:
            return (f'I am already working on the screen: "{_state["goal"]}". '
                    f"Ask the user whether to stop that first.")
        _state.update({
            "running": True, "stop": stop_event, "confirm": confirm_event,
            "approved": False, "pending": "", "goal": goal, "lines": [],
            "step": 0, "calls": 0, "phone_chat": _phone_chat(),
        })

    _panel(player, "👀 Looking at the screen...")
    _log(player, f"{get_assistant_name()}: Working on the screen — {goal}")

    # The list of installed programs takes a couple of seconds to read the
    # first time; read it now, while the first look is being decided, so an
    # "open" step does not wait for it.
    try:
        from core import installed_apps
        threading.Thread(target=installed_apps.catalog, name="installed-apps",
                         daemon=True).start()
    except Exception:
        pass
    show_me = params.get("show_me") in (True, "true", "True", 1, "1")
    thread = threading.Thread(target=_worker, name="screen-agent",
                              args=(player, goal, cfg, show_me), daemon=True)
    with _lock:
        _state["thread"] = thread
    _busy(player, f"working on the screen ({goal[:120]})")
    thread.start()

    return (f'[SCREEN_AGENT_STARTED] I am now working on the screen: "{goal}". '
            f"Tell the user you are starting, in one short sentence, then stop "
            f"and say nothing more — I narrate the steps and the result myself. "
            f"Do not call this tool again unless the user asks to stop, or "
            f"declines a step.")
