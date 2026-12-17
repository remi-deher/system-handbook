#!/usr/bin/env python3
"""Gestes à 3 et 4 doigts sur écran tactile pour niri (comme au pavé tactile).

Lit l'écran tactile via evdev, sans le capturer : les applications continuent
de recevoir les contacts. `--dry-run` affiche les actions sans les lancer.
"""
import fcntl
import glob
import os
import struct
import subprocess
import sys

SEUIL_MM = 15  # déplacement moyen des doigts avant de déclencher

# (doigts, direction du balayage) -> action niri, défilement « naturel »
ACTIONS = {
    (3, "gauche"): "focus-column-right",
    (3, "droite"): "focus-column-left",
    (3, "haut"): "focus-workspace-down",
    (3, "bas"): "focus-workspace-up",
    (4, "haut"): "open-overview",
    (4, "bas"): "close-overview",
}

EVENT = struct.Struct("llHHi")
EV_SYN, EV_ABS = 0x00, 0x03
SYN_REPORT, SYN_DROPPED = 0, 3
SLOT, X, Y, TRACKING_ID = 0x2F, 0x35, 0x36, 0x39


def ioc_read(nr, size):
    return (2 << 30) | (size << 16) | (ord("E") << 8) | nr


def trouver_ecran():
    """Premier périphérique multitouch à contact direct (pas le pavé tactile)."""
    for chemin in sorted(glob.glob("/dev/input/event*")):
        try:
            fd = os.open(chemin, os.O_RDONLY)
        except OSError:
            continue
        try:
            props = fcntl.ioctl(fd, ioc_read(0x09, 8), bytes(8))
            absolus = fcntl.ioctl(fd, ioc_read(0x20 + EV_ABS, 8), bytes(8))
            direct = props[0] & 0b10  # INPUT_PROP_DIRECT
            if direct and int.from_bytes(absolus, "little") >> SLOT & 1:
                res = []
                for axe in (X, Y):
                    info = fcntl.ioctl(fd, ioc_read(0x40 + axe, 24), bytes(24))
                    res.append(struct.unpack("6i", info)[5] or 1)  # unités/mm
                return chemin, fd, res
        except OSError:
            pass
        os.close(fd)
    return None


class Gestes:
    def __init__(self, resolution):
        self.res = resolution
        self.slot = 0
        self.doigts = {}  # slot -> {"pos": [x, y], "debut": [x, y] | None}
        self.fait = False  # un seul déclenchement par pose de doigts

    def evenement(self, type_, code, valeur):
        """Retourne l'action à lancer, ou None."""
        if type_ == EV_ABS:
            if code == SLOT:
                self.slot = valeur
            elif code == TRACKING_ID:
                if valeur < 0:
                    self.doigts.pop(self.slot, None)
                else:
                    self.doigts[self.slot] = {"pos": [None, None], "debut": None}
            elif code in (X, Y) and self.slot in self.doigts:
                self.doigts[self.slot]["pos"][code - X] = valeur
        elif type_ == EV_SYN and code == SYN_DROPPED:
            self.doigts.clear()
            self.fait = True
        elif type_ == EV_SYN and code == SYN_REPORT:
            return self.analyser()
        return None

    def analyser(self):
        if not self.doigts:
            self.fait = False
            return None
        deltas = []
        for doigt in self.doigts.values():
            if None in doigt["pos"]:
                continue
            if doigt["debut"] is None:
                doigt["debut"] = list(doigt["pos"])
            deltas.append(
                [(doigt["pos"][i] - doigt["debut"][i]) / self.res[i] for i in (0, 1)]
            )
        n = len(deltas)
        if self.fait or n < 3:
            return None
        dx = sum(d[0] for d in deltas) / n
        dy = sum(d[1] for d in deltas) / n
        if max(abs(dx), abs(dy)) < SEUIL_MM:
            return None
        # Tous les doigts vont dans le même sens (écarte pincements et paumes).
        if any(d[0] * dx + d[1] * dy <= 0 for d in deltas):
            return None
        self.fait = True
        if abs(dx) > abs(dy):
            direction = "gauche" if dx < 0 else "droite"
        else:
            direction = "haut" if dy < 0 else "bas"
        return ACTIONS.get((n, direction))


def main():
    essai = "--dry-run" in sys.argv
    ecran = trouver_ecran()
    if ecran is None:
        sys.exit("aucun écran tactile lisible (groupe input ?)")
    chemin, fd, resolution = ecran
    print(f"écran tactile : {chemin}, résolution {resolution} unités/mm", flush=True)
    gestes = Gestes(resolution)
    while True:
        donnees = os.read(fd, EVENT.size * 64)
        for _, _, type_, code, valeur in EVENT.iter_unpack(donnees):
            action = gestes.evenement(type_, code, valeur)
            if action:
                print(action, flush=True)
                if not essai:
                    subprocess.run(["niri", "msg", "action", action], check=False)


if __name__ == "__main__":
    main()
