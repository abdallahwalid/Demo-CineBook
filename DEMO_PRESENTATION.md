# CineBook — guide de démonstration INFO5

**30 novembre 2026 · Abdallah et Youssef · 5 minutes**

## Objectif

Montrer, à partir des jalons Git existants, comment une demande courte devient une spécification clarifiée, puis une application testée ; illustrer à la fois la valeur des contrôles et les limites restantes. Aucune génération IA n'est relancée pendant la présentation.

## Préparation avant le passage

- Installer Python 3.13 et les dépendances selon le [README](README.md), vérifier Git, le navigateur, le projecteur et le grossissement.
- Le 30 novembre, depuis la racine, créer une instance **nouvelle** avec les commandes ci-dessous. Les séances sont créées 26 à 50 heures après l'initialisation ; vérifier qu'une séance de **The Quiet Orbit** est future et dispose de places libres. Ne pas réinitialiser une instance contenant des réservations à conserver.
- Prévoir deux fenêtres de terminal : **T1** pour le serveur, **T2** pour Git et les tests. Préparer deux fenêtres de navigateur indépendantes : normale A et privée B, toutes deux sur la première séance de The Quiet Orbit. Ouvrir le récapitulatif du même siège libre (par exemple A1) dans chaque session ; ne confirmer dans aucune fenêtre avant le direct. Une simple sélection ne bloque pas le siège.
- Dans un éditeur, ouvrir `specs/001-cinema-ticket-reservation/spec.md`, `checklists/reservation-integrity.md`, `tasks.md` et ce guide. Préparer une diapositive de résultats et des captures de secours : clarification, diff Analyze, reçu, conflit et résultat des tests. Vérifier la lisibilité des captures et répéter les commandes.

**T1 — création et serveur** (depuis la racine) :

```bash
source .venv/bin/activate
export CINEBOOK_INSTANCE_PATH="$(mktemp -d /tmp/cinebook-presentation-XXXXXX)"
echo "$CINEBOOK_INSTANCE_PATH"
python -m flask --app cinebook seed-demo
python -m flask --app cinebook run --host 127.0.0.1
```

Noter le chemin affiché : il permet de redémarrer T1 avec la même instance. Ouvrir <http://127.0.0.1:5000/>. Si A1 est déjà prise, choisir la même autre place libre dans A et B. Si une répétition a confirmé ces réservations, préparer à nouveau les deux récapitulatifs sur une autre place libre ou créer une nouvelle instance.

**T2 — préparation** :

```bash
source .venv/bin/activate
git tag -n
```

## Déroulé chronométré et texte oral

| Temps | Responsable | Action et texte proposé |
| --- | --- | --- |
| 0:00–0:35 | Abdallah | Afficher le prompt ci-dessous puis `demo-02-specification`. « Nous sommes partis d'une demande courte en anglais. Avec Spec Kit et Codex, nous avons transformé cette intention en exigences vérifiables avant de développer. » |
| 0:35–1:05 | Abdallah | Montrer la clarification dans la spécification. « La persistance n'était pas précisée : la clarification confirme que les réservations et places occupées survivent au redémarrage. Cette réponse devient une exigence, FR-008. » |
| 1:05–1:40 | Youssef | Montrer CHK008 et le diff Checklist. « La checklist a fait apparaître un manque : le cas de confirmations simultanées portant sur des places différentes n'était pas explicite. La spécification précise désormais qu'elles peuvent toutes deux réussir. » |
| 1:40–2:10 | Youssef | Montrer le diff Analyze. « L'analyse a relevé une incohérence dans l'ordre de validation des tâches : une confirmation déjà réussie doit retrouver sa référence avant de vérifier l'horaire ou la disponibilité, sinon une nouvelle tentative pourrait être rejetée à tort. Les tâches T019 et T020 ont été précisées. » |
| 2:10–3:15 | Abdallah | Dans A, confirmer le récapitulatif préparé et montrer le reçu ; dans B, confirmer le même siège et montrer le conflit et le plan actualisé. « La première réservation reçoit une référence. La seconde voit que la place vient d'être prise et doit en choisir une autre. » C'est un conflit sur données devenues périmées, pas une preuve de simultanéité réelle. |
| 3:15–3:50 | Youssef | Lancer les tests dans T2. « Les tests automatisés vérifient aussi vingt courses concurrentes avec places communes, ainsi que les reprises et l'atomicité. » Montrer `Ran 17 tests` et `OK` quand ils apparaissent. |
| 3:50–4:30 | Abdallah | Montrer T025 au jalon Converge puis le correctif final. « Converge a identifié quatre travaux restants. Le défaut critique concernait des pages de session invalide et de reçu indisponible sans indications de reprise suffisantes. La seconde implémentation ajoute des liens de retour et des tests, sans révéler si le reçu appartient à un autre visiteur. » |
| 4:30–5:00 | Youssef | Afficher la diapositive des résultats. « Neuf skills, douze exigences, dix-sept tests réussis et vingt essais concurrents réussis : vingt-quatre tâches sur vingt-huit sont terminées. L'accessibilité complète et l'étude auprès de dix participants restent à faire. Le temps cumulé des agents est de vingt minutes cinquante-trois secondes, hors manipulations et discussions. Passons aux résultats expérimentaux et à leurs limites. » |

Total : **5 minutes**. Les rôles peuvent être inversés si un présentateur pilote le clavier pour l'autre.

## Prompt initial et preuves à afficher

Le champ `Input` de la spécification au jalon `demo-02-specification` conserve le prompt anglais :

> Create a cinema ticket reservation web application called CineBook where users can browse movies, select screenings, choose seats and book tickets.

Commandes exactes à exécuter dans T2, selon le temps disponible ; elles sont en lecture seule et ne changent pas de branche :

```bash
# Prompt et clarification de persistance
git show demo-02-specification:specs/001-cinema-ticket-reservation/spec.md | head -n 16

# Checklist CHK008 et enrichissement de FR-009 / scénario disjoint
git show demo-04-checklist:specs/001-cinema-ticket-reservation/checklists/reservation-integrity.md | grep CHK008
git diff demo-03-plan demo-04-checklist -- specs/001-cinema-ticket-reservation/spec.md

# Analyze : corrections des tâches T019 et T020
git diff demo-05-tasks demo-06-analyze -- specs/001-cinema-ticket-reservation/tasks.md

# Tests complets
python -m unittest discover -s tests -v

# Quatre tâches ajoutées par Converge et correction critique
git diff demo-07-implement demo-08-converge -- specs/001-cinema-ticket-reservation/tasks.md
git show --stat demo-09-final
git show demo-09-final -- cinebook/__init__.py cinebook/routes.py cinebook/templates/error.html
```

Prépositionner les sorties ou utiliser les captures si les diffs sont trop longs pour le direct. Le jalon final `demo-09-final` correspond au commit d'implémentation `c55a859`. Les neuf skills sont constitution, specify, clarify, plan, checklist, tasks, analyze, implement et converge ; specify et clarify partagent le jalon `demo-02-specification`.

## Résultats et limites à annoncer

- 12 exigences fonctionnelles ; 17 tests automatisés réussis ; 20 essais de réservation concurrente réussis lors de l'implémentation initiale.
- 24 tâches sur 28 terminées ; quatre constats Converge, dont le défaut critique de reprise corrigé.
- Vérification complète de l'accessibilité encore inachevée, notamment lecteur d'écran, clavier et tailles exactes. Parcours navigateur sans JavaScript et vérifications hors services externes / redémarrage restent également à compléter.
- Étude de première utilisation auprès de dix participants en attente : ne pas présenter le critère des neuf réussites en trois minutes comme atteint.
- Les 20 min 53 s correspondent au cumul d'exécution des agents, sans les opérations manuelles ni les discussions ; ce n'est pas le temps total du projet.

## Plan de secours

Si le serveur, le réseau d'installation, le navigateur ou le projecteur échoue, présenter les captures locales préparées dans le même ordre : prompt et clarification, CHK008, diff T019/T020, reçu et conflit, résultat des tests, puis T025 et le correctif. Préciser que ce sont des captures, et ne pas prétendre qu'un test a été exécuté en direct. Si seule la démonstration de conflit échoue, montrer le reçu et la capture du conflit ; les essais réellement concurrents restent illustrés par le test automatisé. Si les tests ne se lancent pas, montrer leur dernier résultat enregistré dans `quickstart.md` en distinguant ce résultat d'une exécution actuelle.

## Répétition

- [ ] Chronométrer les cinq minutes et tester la transition entre les deux présentateurs.
- [ ] Vérifier version Python, installation, port, URL, horaires futurs et deux sessions indépendantes.
- [ ] Vérifier les deux récapitulatifs sur la même place libre et la lisibilité du reçu et du conflit.
- [ ] Exécuter les commandes Git et les 17 tests ; préparer les sorties et captures de secours.
- [ ] Vérifier que les limites et le statut des quatre tâches ouvertes figurent sur la diapositive.
- [ ] Après répétition, préparer une nouvelle place libre ou une nouvelle instance pour le passage.
