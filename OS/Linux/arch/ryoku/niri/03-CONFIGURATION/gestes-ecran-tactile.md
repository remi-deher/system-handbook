# Gestes à 3 et 4 doigts sur écran tactile — Niri

Résumé : Niri 26.04 n’offre les gestes à 3 et 4 doigts qu’au pavé tactile. Un petit démon utilisateur lit l’écran tactile et lance les actions Niri correspondantes.

- Statut : testé ; gestes reconnus sur le matériel d’après le journal du service, confort d’usage à confirmer par l’utilisateur.
- Date : 2026-12-17.
- Dernière vérification : 2026-12-17 ; Arch Linux, noyau 7.3.6-arch1-2, Niri 26.04, Python 3.14.10.
- Portée : Arch Linux, Ryoku, Niri, écran tactile.
- Environnements testés : Dell Latitude 7440, écran tactile `Wacom HID 4A13 Finger`, eDP-1 sans rotation.
- Prérequis et exclusions : Python 3 (bibliothèque standard seule), écran multitouch, lecture de `/dev/input/event*` (groupe `input`), `NIRI_SOCKET` présent dans l’environnement de `systemd --user`. Ce groupe donne accès à tous les périphériques d’entrée, clavier compris.

## But ou problème

Retrouver sur l’écran les gestes du pavé tactile.

| Geste | Action Niri |
| --- | --- |
| 3 doigts vers la gauche / droite | `focus-column-right` / `focus-column-left` |
| 3 doigts vers le haut / bas | `focus-workspace-down` / `focus-workspace-up` |
| 4 doigts vers le haut / bas | `open-overview` / `close-overview` |

## Diagnostic

Niri 26.04 ne propose pas ces gestes sur écran tactile. Les propositions amont [#3180](https://github.com/niri-wm/niri/pull/3180) et [#3771](https://github.com/niri-wm/niri/pull/3771) n’étaient pas fusionnées à la date de la fiche. Le démon évite de maintenir un Niri patché. Vérifier ces propositions après une mise à jour : un support natif rendrait le démon inutile et provoquerait des actions en double.

## Procédure ou utilisation

Depuis le dossier de cette fiche, dans un shell POSIX (`sh` ou `bash`) :

```sh
install -Dm755 niri-touch-gestures.py ~/.local/bin/niri-touch-gestures
install -Dm644 niri-touch-gestures.service ~/.config/systemd/user/niri-touch-gestures.service
systemctl --user daemon-reload
systemctl --user enable --now niri-touch-gestures.service
```

Fichiers : [script](niri-touch-gestures.py) et [service](niri-touch-gestures.service). La sensibilité se règle avec `SEUIL_MM` (15 mm par défaut), puis `systemctl --user restart niri-touch-gestures`.

Pour voir les gestes reconnus :

```sh
journalctl --user -u niri-touch-gestures -f
```

Lancé à la main avec `--dry-run`, le script affiche les actions sans les exécuter.

## Validation

- Simulation d’événements : les six gestes, et le rejet de 1 ou 2 doigts, d’un mouvement trop court et d’un doigt à contresens.
- Essai sur le matériel : service actif, écran détecté (40 unités/mm) ; le journal montre les changements de workspace, `focus-column-right` et `open-overview`.
- Non observés sur le matériel : `focus-column-left` et `close-overview`.

## Limites

- L’action part une fois par balayage ; la vue ne suit pas les doigts.
- L’écran n’est pas capturé : l’application sous les doigts reçoit aussi les contacts.
- La rotation de l’écran n’est pas prise en compte ; avec [la rotation automatique](rotation-automatique.md), les directions sont fausses en portrait.

## Persistance et maintenance

Les deux fichiers sont des fichiers utilisateur, hors de la gestion de Ryoku.

## Sauvegarde et retour arrière

```sh
systemctl --user disable --now niri-touch-gestures.service
rm ~/.local/bin/niri-touch-gestures ~/.config/systemd/user/niri-touch-gestures.service
systemctl --user daemon-reload
```
