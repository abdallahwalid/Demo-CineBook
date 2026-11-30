# CineBook

CineBook est un prototype local de réservation de places de cinéma, réalisé pour une expérimentation de veille technologique INFO5. Il permet de parcourir des films, choisir une séance et des places, puis confirmer une réservation conservée après redémarrage. L'objectif est aussi d'observer comment une spécification pilote la conception, l'implémentation et la vérification.

## Contexte : Spec Kit et Spec-Driven Development

L'expérience utilise GitHub Spec Kit avec Codex : les besoins sont d'abord formalisés et clarifiés, puis déclinés en plan, tâches, contrôles et code. Les artefacts et jalons Git permettent de retracer ces étapes. Spec Kit et Codex sont nécessaires pour reproduire **ce processus de développement**, pas pour installer, utiliser ou tester l'application terminée.

## Fonctionnalités

- Catalogue de films et synopsis, séances à venir et horaires locaux de Paris.
- Plan de salle distinguant places disponibles et réservées, sélection et compteur ; séance complète signalée.
- Récapitulatif avant confirmation, référence unique et reçu accessible depuis la session d'origine.
- Réservation persistante, détection de conflits, reprise après erreur et protection contre la répétition d'une même confirmation.
- Données de démonstration locales, y compris des places déjà prises et une séance complète. Pas de compte, paiement, courriel, annulation ni administration de catalogue.

## Prérequis et technologies

CPython **3.13** avec son module standard `sqlite3`, données de fuseaux horaires IANA, Git, un navigateur et un répertoire accessible en écriture. L'installation des dépendances nécessite un accès aux paquets ou un cache local. Flask 3.1.1, SQLite, Jinja2, HTML/CSS et JavaScript local composent l'application ; les tests utilisent `unittest`. Après installation, aucune API externe n'est nécessaire au fonctionnement.

## Installation et lancement

Depuis un clone du dépôt, dans un terminal Bash :

```bash
git clone <URL_DU_DEPOT> CineBook
cd CineBook
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export CINEBOOK_INSTANCE_PATH="$PWD/instance"
python -m flask --app cinebook seed-demo
python -m flask --app cinebook run --host 127.0.0.1
```

Ouvrir <http://127.0.0.1:5000/>. Arrêter le serveur avec `Ctrl+C`. Dans chaque nouveau terminal, revenir à la racine, activer `.venv` et définir le même `CINEBOOK_INSTANCE_PATH` avant d'utiliser Flask. `seed-demo` crée le schéma et les données initiales : trois films, quatre séances et une salle de 32 places. Sur une instance déjà initialisée, il conserve les réservations et ne renouvelle pas les horaires.

### Nouvelle instance sans supprimer les réservations

Les dates des séances sont calculées **une seule fois**, à l'initialisation : 26, 28, 30 ou 50 heures après celle-ci. Pour la présentation du 30 novembre 2026, créer une instance distincte le jour même, juste avant la répétition ou la présentation ; vérifier les horaires affichés et choisir une séance future avec des places disponibles. Réutiliser une ancienne instance ne prolonge pas ses séances.

```bash
source .venv/bin/activate
export CINEBOOK_INSTANCE_PATH="$(mktemp -d /tmp/cinebook-demo-XXXXXX)"
echo "$CINEBOOK_INSTANCE_PATH"
python -m flask --app cinebook seed-demo
python -m flask --app cinebook run --host 127.0.0.1
```

Conserver le chemin affiché pour redémarrer le serveur avec la même instance. L'ancienne instance et ses réservations restent intactes. Une nouvelle instance possède sa propre base et sa propre clé de session ; son reçu ne remplace pas ceux de l'ancienne. Les fichiers sous `/tmp` peuvent être supprimés par le système : utiliser un chemin persistant privé si les réservations doivent être conservées durablement.

## Tests

Depuis la racine, après activation de l'environnement :

```bash
python -m unittest discover -s tests -v
```

Les tests utilisent des bases temporaires isolées. Ils couvrent notamment le parcours, la persistance, les erreurs, le rollback, l'idempotence et les confirmations concurrentes, dont 20 essais avec chevauchement partiel.

## Organisation

```text
cinebook/                  application Flask, base, logique de réservation
  templates/               pages Jinja2
  static/                  styles et JavaScript
  schema.sql               schéma SQLite
specs/001-cinema-ticket-reservation/
  spec.md, plan.md         exigences et conception
  tasks.md                 tâches et état d'avancement
  checklists/              contrôles des exigences
  contracts/, data-model.md, quickstart.md
                           contrat, modèle et vérifications
tests/                     suite unittest
.specify/                  configuration, constitution et modèles Spec Kit
.agents/skills/            neuf skills Spec Kit du projet
requirements.txt           dépendances Python
DEMO_PRESENTATION.md       conduite de la présentation
```

## Architecture et intégrité des réservations

Le navigateur échange avec les routes Flask (`cinebook/routes.py`), qui affichent les modèles Jinja et délèguent la validation et la confirmation à `reservations.py`. `db.py` ouvre SQLite avec clés étrangères activées ; `schema.sql` définit films, séances, places, réservations et billets. La disponibilité est déduite des billets pour une séance donnée.

La sélection n'est pas une réservation temporaire : au récapitulatif, une tentative signée associe séance, places et session visiteur. À la confirmation, une transaction SQLite `BEGIN IMMEDIATE` sérialise les écritures. Après recherche d'une réussite antérieure, elle vérifie l'horaire et les places, puis enregistre réservation et billets ensemble ; en cas d'échec, rollback. La clé primaire `(screening_id, seat_id)` interdit deux billets pour la même place à la même séance. Une tentative inchangée déjà réussie retrouve sa référence, même après redémarrage ou début de séance ; une autre sélection exige une nouvelle tentative. En cas de conflit, l'interface indique les places devenues indisponibles ; une contention temporaire propose de réessayer.

La base et la clé de signature se trouvent dans le répertoire d'instance. Leur conservation ensemble permet de retrouver les données et les sessions existantes ; le reçu reste limité à la session d'origine. Ne pas partager ces fichiers privés.

## Neuf skills et jalons Git

| Skill | Rôle | Jalon existant |
| --- | --- | --- |
| `speckit-constitution` | Principes du projet | `demo-01-constitution` |
| `speckit-specify` | Spécification initiale | `demo-02-specification` |
| `speckit-clarify` | Clarification, notamment persistance | `demo-02-specification` (même jalon) |
| `speckit-plan` | Architecture et conception | `demo-03-plan` |
| `speckit-checklist` | Contrôle et enrichissement des exigences | `demo-04-checklist` |
| `speckit-tasks` | Tâches ordonnées | `demo-05-tasks` |
| `speckit-analyze` | Cohérence des artefacts | `demo-06-analyze` |
| `speckit-implement` | Implémentation et tests | `demo-07-implement` |
| `speckit-converge` | Détection des travaux restants | `demo-08-converge` |

`demo-09-final` pointe sur `c55a859`, correction de convergence et deuxième passage d'implémentation. Pour inspecter sans changer de branche :

```bash
git tag -n
git log --oneline --decorate --all
git show demo-02-specification:specs/001-cinema-ticket-reservation/spec.md
git diff demo-05-tasks demo-06-analyze -- specs/001-cinema-ticket-reservation/tasks.md
git show demo-08-converge:specs/001-cinema-ticket-reservation/tasks.md
git show demo-09-final
```

Remplacer le nom du tag pour examiner un autre jalon ; `git show TAG:CHEMIN` exige un fichier déjà présent à ce jalon.

## Résultats et limites

L'expérience rapporte neuf skills explorés, 12 exigences fonctionnelles, 17 tests automatisés réussis, 20 essais concurrents réussis lors de l'implémentation initiale, 24 tâches terminées sur 28 et quatre constats Converge. Le constat critique sur les indications de reprise a été corrigé. Temps cumulé d'exécution des agents : **20 min 53 s**, hors opérations manuelles et discussions.

Les tâches T024 et T026–T028 restent ouvertes : l'accessibilité complète (notamment lecteur d'écran, clavier et largeurs exactes 360/1280), le parcours navigateur sans JavaScript, la démonstration navigateur hors services externes avec redémarrage/réinitialisation conservatrice et l'étude de première utilisation auprès de dix personnes restent à vérifier. Des observations partielles au clavier et à d'autres largeurs ainsi que des tests en processus existent ; elles ne constituent pas une validation complète. Voir [quickstart.md](specs/001-cinema-ticket-reservation/quickstart.md) et [tasks.md](specs/001-cinema-ticket-reservation/tasks.md).

## Dépannage

- `python3.13: command not found` : installer CPython 3.13 avec `venv` et SQLite, puis recréer l'environnement.
- `No module named flask` : activer `.venv` et relancer `python -m pip install -r requirements.txt` ; vérifier l'accès réseau ou utiliser un cache de paquets.
- `no such table` : définir le chemin d'instance puis exécuter `seed-demo` avant le serveur, dans le même environnement.
- Aucune séance future : créer une nouvelle instance comme indiqué ci-dessus ; relancer `seed-demo` sur l'ancienne ne change pas ses dates.
- Port 5000 occupé : arrêter l'autre serveur ou lancer `python -m flask --app cinebook run --host 127.0.0.1 --port 5001` et ouvrir `http://127.0.0.1:5001/`.
- Erreur de fuseau `Europe/Paris` : installer les données IANA du système. Vérifier les droits d'écriture du répertoire d'instance en cas d'erreur SQLite ou de clé.
- Reçu inaccessible : utiliser le navigateur et la session ayant confirmé, avec la même instance ; une session privée distincte ne peut pas consulter ce reçu.

## Raffinement visuel après l’expérience

La refonte de l’interface est documentée séparément dans [Visual refinement](VISUAL_REFINEMENT.md).
