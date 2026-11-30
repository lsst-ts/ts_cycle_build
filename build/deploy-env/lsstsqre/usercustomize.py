import sys


def _configure_astropy_iers():
    import fcntl
    import os
    import time
    import urllib.request

    iers_dir = "/home/saluser/astropy"
    iers_path = os.path.join(iers_dir, "finals2000A.all")
    lock_path = os.path.join(iers_dir, "finals2000A.lock")
    max_age = 86400  # 24 hours
    urls = (
        "https://datacenter.iers.org/data/9/finals2000A.all",
        "https://maia.usno.navy.mil/ser7/finals2000A.all",
    )

    os.makedirs(iers_dir, exist_ok=True)
    needs_refresh = True
    try:
        if (time.time() - os.path.getmtime(iers_path)) < max_age and os.path.getsize(iers_path) > 0:
            needs_refresh = False
    except OSError:
        pass

    if needs_refresh:
        try:
            with open(lock_path, "w") as lock_fd:
                fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                try:
                    if (
                        os.path.exists(iers_path)
                        and (time.time() - os.path.getmtime(iers_path)) < max_age
                        and os.path.getsize(iers_path) > 0
                    ):
                        needs_refresh = False
                except OSError:
                    pass

                if needs_refresh:
                    tmp_path = f"{iers_path}.{os.getpid()}.tmp"
                    for url in urls:
                        try:
                            with urllib.request.urlopen(url, timeout=15) as resp:
                                data = resp.read()
                            if data:
                                with open(tmp_path, "wb") as out:
                                    out.write(data)
                                os.replace(tmp_path, iers_path)
                                break
                        except Exception:
                            if os.path.exists(tmp_path):
                                try:
                                    os.remove(tmp_path)
                                except OSError:
                                    pass
        except OSError:
            pass

    if os.path.exists(iers_path):
        try:
            from astropy.utils import iers

            iers.earth_orientation_table.set(iers.IERS_A.open(iers_path))
        except Exception:
            pass


class _IERSPostImportLoader:
    def __init__(self, orig_loader):
        self._orig_loader = orig_loader

    def create_module(self, spec):
        if hasattr(self._orig_loader, "create_module"):
            return self._orig_loader.create_module(spec)
        return None

    def exec_module(self, module):
        self._orig_loader.exec_module(module)
        _configure_astropy_iers()


class _IERSPostImportFinder:
    _done = False

    def find_spec(self, fullname, path, target=None):
        if self._done or fullname != "astropy.utils.iers":
            return None
        self._done = True
        for finder in sys.meta_path:
            if finder is self:
                continue
            spec = finder.find_spec(fullname, path, target)
            if spec is not None and spec.loader is not None:
                spec.loader = _IERSPostImportLoader(spec.loader)
                return spec
        return None


sys.meta_path.insert(0, _IERSPostImportFinder())
