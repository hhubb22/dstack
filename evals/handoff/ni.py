import re


def cancel(queued: bool, scan: int | None, request: int) -> bool | None:
    if scan is None:
        return True
    if request == scan:
        return None
    return request < scan


def history(events):
    return list(dict.fromkeys(events))


def play(hours: float, downloaded: bool, revoked: bool, renewed: bool,
         synced: bool) -> bool | None:
    if revoked or not downloaded:
        return False
    if not renewed and hours >= 48:
        return False
    if not synced:
        return None
    return True


def measure(raws: list[int]) -> tuple[list[int], list[float]]:
    alarms = []
    readings = []
    streak = 0
    for i, raw in enumerate(raws):
        if raw == -9999:
            streak = 0
            continue
        readings.append(raw / 10)
        streak = streak + 1 if raw > 300 else 0
        if streak == 2:
            alarms.append(i)
    return alarms, readings


def valid(text: str) -> bool:
    return re.fullmatch(r'[A-Z]{1,8}', text) is not None
