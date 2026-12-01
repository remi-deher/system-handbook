# Verr. Maj. et chiffres sur un clavier AZERTY

Résumé : sous Ryoku et Niri avec la disposition française, l'option XKB `caps:digits_row` permet de saisir les chiffres de la rangée supérieure avec Verr. Maj. activé tout en conservant les raccourcis habituels.

- Statut : résolu, fonctionnement confirmé par l’utilisateur le 1er décembre 2026.
- Date : 2026-11-25.
- Dernière vérification : 2026-12-01 ; noyau 7.3.6-arch1-1, Niri 26.04-1, Ryoku Hub 1:1.1.0.r6233.g0bf1174-1, xkeyboard-config 2.49-1.
- Portée : Arch Linux, Ryoku, Niri, clavier AZERTY français.
- Environnement testé : session Niri, disposition XKB `fr`, shell Bash ; chiffres et raccourcis confirmés par l’utilisateur.

## Problème et diagnostic

Avec la disposition `fr` et aucune option XKB, Verr. Maj. verrouille les majuscules mais ne transforme pas nécessairement les touches accentuées de la rangée supérieure en chiffres. Par exemple, la touche `é` ne produit pas `2` comme avec Maj. Ce comportement dépend de la disposition et de ses options.

## Réglage

Dans **Ryoku Hub → Input → Key Remaps → Extra options**, ajouter `caps:digits_row` aux options XKB, séparé par une virgule des éventuelles options existantes, puis appliquer. Le Hub s'ouvre avec `Super` + `,`. Sur la machine testée, les options étaient initialement vides. Le Hub écrit la configuration Niri générée : ne pas modifier `settings.kdl` à la main.

Cette option applique le niveau chiffres à la rangée supérieure avec Verr. Maj., tout en conservant le verrouillage normal des majuscules. L’option précédemment essayée, `caps:shiftlock`, verrouillait Maj sur toutes les touches et perturbait des raccourcis ; la remplacer si elle est présente. Ce réglage concerne la session graphique ; l'écran de connexion et les consoles ne sont pas vérifiés.

## Validation

Le Hub et la configuration générée indiquent `caps:digits_row`. `niri validate -c ~/.config/niri/config.kdl` a réussi, Niri a rechargé sa configuration et `xkbcli compile-keymap --layout fr --options caps:digits_row` a compilé la disposition. L’utilisateur a confirmé le fonctionnement des chiffres et des raccourcis le 1er décembre 2026.

## Retour arrière

Dans **Input → Key Remaps → Extra options**, retirer uniquement `caps:digits_row`, conserver les autres options et appliquer. La valeur précédente sur la machine testée était vide.

## Référence

- [Raccourcis AZERTY sous Niri](raccourcis-azerty.md), pour les raccourcis utilisant la rangée supérieure.
