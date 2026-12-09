# Log Insight CLI

Un petit outil Python qui transforme un journal applicatif JSON Lines en synthèse exploitable : volume par niveau et service, erreurs les plus fréquentes et filtre temporel.

## Pourquoi ce projet ?

Quand une application produit beaucoup de lignes de journal, il faut pouvoir distinguer rapidement une erreur isolée d’un problème récurrent. Ce CLI donne une première vue sans infrastructure supplémentaire.

## Format d’entrée

Chaque ligne est un objet JSON avec `timestamp` (ISO 8601), `level`, `service` et `message`. Les lignes invalides sont signalées avec leur numéro ; elles ne bloquent pas l’analyse des autres lignes.

## Utilisation

```bash
python -m log_insight sample/events.jsonl
python -m log_insight sample/events.jsonl --since 2026-12-01T00:00:00+00:00 --top 3
python -m log_insight sample/events.jsonl --json
```

Python 3.10 ou plus récent suffit. Aucun paquet externe n’est nécessaire.

## Qualité

```bash
python -m unittest discover -s tests -v
```

Les données de `sample/` sont fictives. Ce projet est une démonstration technique créée en 2026 ; son historique Git reflète les étapes réelles de réalisation.
