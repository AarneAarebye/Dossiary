# Guide de l'utilisateur Dossiary

*Nouveau sur Dossiary ? Vous êtes au bon endroit. Vous cherchez les
détails techniques — le schéma de la base de données, les rouages de la
migration, la configuration des tests ? Consultez [README.md](README.md)
(en anglais) ou [README.de.md](README.de.md) (en allemand). Ce guide est
délibérément non technique.*

*[This guide in English](USER_GUIDE.md) · [Diese Anleitung auf Deutsch](USER_GUIDE.de.md) · [Esta guía en español](USER_GUIDE.es.md) · [简体中文版](USER_GUIDE.zh-Hans.md) · [繁體中文版](USER_GUIDE.zh-Hant.md) · [Այս ուղեցույցը հայերեն](USER_GUIDE.hy.md)*

## Qu'est-ce que Dossiary ?

Dossiary est une archive de documents privée et personnelle. Vous
numérisez ou photographiez vos documents papier — factures, courriers,
reçus, contrats, tout ce qui finirait autrement dans un tiroir — et
Dossiary les garde organisés, consultables et lisibles, pour toujours.

Quelques éléments distinguent Dossiary d'une "app de gestion documentaire"
classique :

- **C'est juste un fichier.** Un seul fichier `dossiary.html`, téléchargé
  une fois. Pas d'installation, pas de compte, pas d'abonnement.
- **Lorsque vous utilisez une bibliothèque locale, vos documents restent
  sur votre ordinateur.** Dossiary fonctionne dans votre navigateur et
  lit et écrit les données directement dans un dossier de votre choix
  sur votre disque. Aucune donnée n'est envoyée en ligne. Si vous
  souhaitez aussi utiliser une bibliothèque sur d'autres appareils, vous
  pouvez configurer Dossiary Sync séparément.
- **Vous gardez vos données même si vous arrêtez d'utiliser l'app.**
  Votre bibliothèque est un dossier ordinaire contenant des fichiers (une
  petite base de données plus vos documents originaux) que vous pouvez
  ouvrir, copier ou sauvegarder comme n'importe quel autre dossier.

Si cela vous intéresse, le reste de ce guide explique comment utiliser
l'application concrètement.

## Premiers pas

1. **Téléchargez `dossiary.html`** depuis le
   [dépôt GitHub](https://github.com/AarneAarebye/Dossiary) et ouvrez-le
   dans Chrome ou Edge (l'un de ces deux navigateurs est nécessaire —
   Safari et Firefox ne prennent pas en charge la technologie sous-jacente
   dont l'app a besoin pour lire et écrire des fichiers sur votre disque).
2. Vous verrez l'écran "Aucune bibliothèque ouverte". C'est normal —
   c'est la toute première chose que vous voyez avant d'avoir choisi un
   dossier pour vos archives.

   ![L'écran de démarrage "Aucune bibliothèque ouverte"](docs/user-guide/fr/01-no-library.png)

3. Cliquez sur **Ouvrir ou créer une bibliothèque…** et choisissez où
   votre bibliothèque doit se trouver — votre dossier Documents, par
   exemple. Votre navigateur vous demandera la permission de lire et
   d'écrire dans ce dossier ; autorisez-la, c'est ainsi que Dossiary
   enregistre vos documents.
4. Comme il n'y a pas encore de bibliothèque à cet endroit, Dossiary
   propose d'en créer une. Saisissez un nom (ou gardez « Mes documents »)
   et cliquez sur **Créer la bibliothèque dans ce dossier**. Dossiary crée
   un dossier portant ce nom suivi de `.dossiary` — `Mes
   documents.dossiary` — avec à l'intérieur un petit fichier de base de
   données et quelques dossiers. C'est tout ce qu'il touche sur votre
   disque. (Si vous avez déjà créé un dossier vide pour la bibliothèque,
   choisissez-le et cliquez plutôt sur **Utiliser ce dossier comme
   bibliothèque**.)
5. Vous disposez alors d'une bibliothèque vide, prête à l'emploi — prête
   pour votre premier document.

La prochaine fois que vous voudrez utiliser Dossiary, ouvrez simplement à
nouveau `dossiary.html` — l'app se souvient de cette bibliothèque et vous
propose de la rouvrir en un clic.

## Ajouter votre premier document

Cliquez sur **+ Ajouter un document**. Cela ouvre le formulaire de
capture :

![Le formulaire vide "Ajouter un document"](docs/user-guide/fr/03-capture-blank.png)

1. Cliquez sur le cadre en pointillés en haut et choisissez un fichier —
   une photo ou un scan de votre document (JPEG/PNG), ou un PDF. (Si vous
   ne l'avez pas encore numérisé, le lien "Besoin de numériser d'abord un
   document papier ?" vous donne des indications rapides selon votre
   système d'exploitation.)
2. Une fois le fichier choisi, cliquez sur **Rendre interrogeable**. Cela extrait
   le texte de l'image pour qu'il devienne ensuite consultable — par
   défaut, Dossiary reconnaît l'anglais et l'allemand (le français et
   d'autres langues sont aussi disponibles en les sélectionnant dans le
   menu déroulant). Patientez quelques secondes ; le texte extrait
   apparaît dans le champ ci-dessous, modifiable si l'OCR s'est trompé
   quelque part :

   ![OCR terminé, avec le texte reconnu déjà rempli](docs/user-guide/fr/04-capture-ocr.png)

3. Complétez le reste : choisissez ou saisissez un **Type de document**
   (Facture, Courrier, Reçu — ce qui a du sens ; les nouveaux types se
   créent simplement en les tapant), un **Titre**, la **Date** réelle du
   document, une **Catégorie** et les **Étiquettes** que vous souhaitez
   utiliser plus tard pour filtrer. Rien de tout cela n'est obligatoire
   à part le type de document — ne remplissez que ce qui vous est utile.

   ![Le formulaire de capture complété et prêt à être enregistré](docs/user-guide/fr/05-capture-filled.png)

4. Cliquez sur **Enregistrer le document**. C'est fait — votre document
   se trouve désormais dans votre bibliothèque de façon permanente,
   accompagné du texte extrait.

Répétez ce processus pour autant de documents que vous le souhaitez.
Dossiary affiche vos documents sous forme de vignettes :

![Les documents sous forme de vignettes après quelques captures](docs/user-guide/fr/02-table.png)

Le bouton **☰ Liste / ▦ Grille** à côté de "Showing N of M documents"
passe à un tableau, une ligne par document, et inversement ; le curseur
voisin règle la taille des vignettes. **▤ Calendrier**, sur le même
bouton, affiche un mois à la fois, chaque document à sa date.

## Le retrouver ensuite

Tout cela n'a d'intérêt que si vous pouvez retrouver quelque chose en
quelques secondes, des mois ou des années plus tard. Au-dessus de vos
documents :

- La **recherche** parcourt les titres, catégories, notes, étiquettes et
  le texte reconnu par OCR — donc même si vous ne vous souvenez plus
  comment vous avez appelé un document, taper un mot que vous savez avoir
  figuré *sur* le document le retrouvera généralement.
- Les **filtres** (catégorie, type, personne) réduisent la liste à ce
  qui correspond.
- Dans le tableau, cliquez sur n'importe quel **en-tête de colonne** pour
  trier selon celle-ci ; les vignettes suivent le même ordre.

![Résultats de recherche filtrés sur un document correspondant](docs/user-guide/fr/06-search.png)

## La pile de papiers du quotidien

Capturer un document à la fois via le formulaire fonctionne, mais la
plupart des gens ne reçoivent pas leurs documents un par un — ils
arrivent en pile, ou sortent d'un scanner par lots. Dossiary propose un
chemin plus léger pour cela : la **Boîte de réception**.

Chaque bibliothèque possède un dossier `inbox` juste à côté de votre
fichier de bibliothèque. Déposez-y les fichiers numérisés — en les
glissant vous-même, via la fonction "enregistrer dans un dossier" de
votre propre scanner, ou (pour une version entièrement automatisée) avec
le script `scan_watch.py` fourni et décrit dans le README technique —
puis cliquez sur **Vérifier la boîte de réception** dans Dossiary.

Chaque fichier en attente est immédiatement ajouté, avec seulement un
titre dérivé du nom de fichier et rien d'autre de rempli, et atterrit
dans une file de révision plutôt que directement dans votre liste
principale de documents :

![La boîte de réception avec un scan nouvellement ajouté, pas encore révisé](docs/user-guide/fr/07-inbox.png)

Cliquez sur l'un d'eux pour remplir à votre rythme les détails qui vous
importent (catégorie, type, étiquettes, date), puis marquez-le comme
**Terminé** — ou **archivez-le**, ou **supprimez-le** s'il s'avère qu'il
ne mérite pas d'être conservé. Rien n'est jamais silencieusement écarté ;
chacune de ces actions peut être annulée depuis la propre vue de détail
du document.

![La vue de détail d'un document en cours de révision, avec les actions disponibles](docs/user-guide/fr/08-review-detail.png)

C'est la réponse pratique à "comment faire entrer toutes mes archives
papier ici" : numérisez tout vers la Boîte de réception par lots, puis
traitez la file de révision dès que vous avez quelques minutes de libre,
plutôt que de devoir remplir soigneusement un formulaire pour chaque
feuille de papier numérisée.

## Numériser directement dans Dossiary

Si vous avez un scanner, Dossiary peut numériser directement dans la Boîte de
réception. Il lui faut pour cela une petite application auxiliaire sur votre
ordinateur : [dossiary-scan-helper](https://github.com/AarneAarebye/dossiary-scan-helper)
pour la plupart des scanners, ou [scanix500](https://github.com/AarneAarebye/iX500)
pour un ScanSnap iX500.

1. Lancez l'assistant.
2. Cliquez sur **📷 Numériser**. La première fois, la boîte de dialogue
   demande un code d'association : choisissez **Pair a Browser…** dans le
   menu de l'assistant et saisissez le code à 6 chiffres affiché.
3. Choisissez votre scanner et les réglages, puis cliquez sur **Numériser**.
   Les pages arrivent dans la Boîte de réception, prêtes à être vérifiées.

Dossiary se souvient de votre scanner et de vos réglages pour la fois
suivante. Avec un scanner capable de séparer une pile sur les feuilles
blanches, cochez **Séparer la pile aux feuilles blanches** dans la fenêtre
pour transformer une pile en plusieurs documents : il suffit de glisser une
feuille blanche entre eux (Scan Multi).

Pour numériser une photo, choisissez **JPEG** ou **PNG** sous **Format**
(le chargeur de documents ne numérise qu'en PDF) et la taille du tirage
sous **Format du papier**, par exemple 10 × 15 cm. Les résolutions qui
donneraient une image énorme ne sont pas proposées pour les formats
standard.

## Votre iPhone ou iPad

L'application Dossiary pour iPhone et iPad vous montre vos bibliothèques
loin de votre bureau. Elle les reçoit de [Dossiary Sync](https://github.com/AarneAarebye/dossiary-sync),
une petite application distincte sur votre Mac, que vous installez et avec
laquelle vous partagez chaque bibliothèque une fois (voir ses propres
instructions).

Dossiary dans le navigateur se connecte seulement à Dossiary Sync, afin
qu'une bibliothèque synchronisée reste protégée pendant que vous la modifiez
ici :

1. Choisissez **🛠 Outils → 🔗 Dossiary Sync…**.
2. La première fois, cliquez sur **Se connecter** : Dossiary Sync affiche un
   code dans une notification sur votre Mac. Saisissez-le dans la fenêtre.

Un enregistrement sur le Mac écrit directement dans la bibliothèque sur le
disque. Les modifications faites sur le téléphone sont appliquées aussitôt,
même quand Dossiary est ouvert sur le Mac. Si un enregistrement sur le Mac
entre en conflit avec une modification du téléphone, celle du téléphone
l'emporte et la version du Mac est mise de côté dans le dossier `.kept-aside`
de la bibliothèque. Si vous avez connecté Dossiary à Dossiary Sync
(ci-dessus), Dossiary Sync règle cela et Dossiary affiche seulement un message
dans sa ligne d'état : les modifications du Mac de ce jour n'ont pas pu être
combinées et sont conservées en lieu sûr. Sinon, Dossiary affiche une
notification qui indique le dossier.

Quand un enregistrement sur le Mac rencontre une modification d'un autre
appareil, un Dossiary Sync à jour combine les deux. Si les deux ont modifié la
même information d'un document, la valeur du Mac est utilisée, et un avis
au-dessus des documents l'indique. **Afficher** montre ce qui a été remplacé :
**Restaurer** rétablit l'autre valeur, **Ignorer** retire seulement l'entrée.
Les entrées disparaissent après 30 jours.

## Un rapide tour de tout le reste

Une fois à l'aise avec les bases ci-dessus, il y a d'autres éléments qui
valent la peine d'être connus — chacun est réellement utile, mais aucun
n'est nécessaire pour démarrer, donc cette section reste volontairement
brève.

- **Rapports** — des totaux regroupés par catégorie, type ou personne,
  avec un filtre de plage de dates et un graphique circulaire montrant où
  est passé l'argent. Utile pour la déclaration d'impôts ou pour le
  remboursement de frais. Cliquez sur une ligne ou une part pour voir les
  documents correspondants.

  ![La vue Rapports, montrant le nombre de documents et les totaux par catégorie](docs/user-guide/fr/09-reports.png)

- **Répartir un ticket** — un ticket peut concerner plusieurs catégories
  (un ticket de supermarché avec de l'alimentation et des produits
  ménagers). Sous les champs du formulaire d'ajout ou de modification,
  cliquez sur **+ Répartir entre catégories** et ajoutez une ligne par
  catégorie avec son montant, et une note si vous le souhaitez. Ce que vous
  ne répartissez pas reste dans la catégorie du document. Les rapports par
  catégorie comptent alors chaque part au bon endroit, et filtrer par une
  catégorie trouve aussi les documents qui en relèvent en partie.

- **Une barre plus épurée** — vous n'utilisez pas certains boutons de la
  barre (sans scanner, par exemple) ? **🛠 Outils → 👁 Boutons de la
  barre…** les masque pour cette bibliothèque ; les recocher les fait
  revenir.

- **Partager** — **Partager…** dans le panneau d'un document (ou sous
  Plus ▾ pour plusieurs documents sélectionnés) envoie les fichiers par
  Mail, Messages, AirDrop ou toute autre app proposée par votre système.

- **Collections** — regroupez des documents ensemble, soit manuellement
  (sélection et ajout, ou en faisant glisser des documents sur le nom
  de la collection dans la barre latérale), soit sous forme de "Collection intelligente" qui
  se met automatiquement à jour selon votre recherche/filtre actuel à
  mesure que de nouveaux documents arrivent. Des dossiers (dans Outils →
  Gérer les collections) gardent une longue liste lisible.
- **Archiver** — une marque signifiant "je n'ai plus besoin de voir ceci
  dans ma liste quotidienne, mais ne le supprime pas", indépendante de la
  Corbeille.
- **Corbeille** — supprimer un document ne détruit rien sur le disque ;
  il est déplacé vers la Corbeille, entièrement récupérable, pour
  toujours (il n'y a pas de bouton "vider la corbeille" — cette
  application ne détruit jamais vos données de façon permanente).
- **Vérifier la bibliothèque** — **🛠 Outils → 🔍 Vérifier la bibliothèque**
  liste, sous « Fichiers sans document », les fichiers du dossier « files » de
  votre bibliothèque qu'aucun document n'utilise (les fichiers modifiés depuis
  moins d'une heure n'y figurent pas). **Ouvrir** affiche un PDF, une image ou
  un fichier texte (les autres sont téléchargés), **Ajouter à la
  bibliothèque** en fait un nouveau document, et **Retirer** (ou **Tout
  retirer**) le sort du dossier « files ». **Ajouter à la bibliothèque** n'est
  pas proposé pour un fichier .txt, car c'est le plus souvent le fichier de
  recherche d'un document qui n'existe plus ; pour l'ajouter quand même,
  déposez-le sur la page. Les fichiers retirés ne sont pas supprimés : ils
  vont dans le dossier masqué .removed de la bibliothèque, et rien ne le vide.
  Dans une bibliothèque synchronisée, le retrait atteint aussi le hub et vos
  autres appareils.
- **Champs personnalisés** — au-delà des champs intégrés, vous pouvez
  ajouter les vôtres (Auteur, Payé, Remboursable, tout ce dont vos
  documents ont besoin) directement depuis le formulaire de capture ou
  d'édition, par type de document.
- **Rappels** — donnez à un champ personnalisé le type « Reminder » (date
  de renouvellement, fin de garantie, tout ce qui nécessite un suivi), et
  Dossiary vous préviendra le moment venu — automatiquement à l'ouverture
  de la bibliothèque, ou à tout moment via le bouton « 🔔 Check reminders »
  de la barre d'outils, avec un report possible si vous n'êtes pas encore
  prêt à vous en occuper. Pour un rappel rapide sans configurer de champ,
  faites un clic droit sur un document et choisissez « Add reminder ».
  Rien ne s'exécute en arrière-plan — Dossiary ne vérifie que lorsque vous
  ouvrez réellement l'application ou cliquez sur le bouton.

- **Une bibliothèque par an** — en créant une nouvelle bibliothèque,
  « Copier la configuration de » la démarre avec les champs
  personnalisés, types de document, descriptions de champs, collections
  intelligentes et réglages d'une autre bibliothèque. Ses documents
  restent où ils sont.

## Et ensuite ?

- Curieux de savoir comment Dossiary stocke réellement vos données, ou
  vous voulez voir la liste complète des fonctionnalités et de leurs cas
  particuliers ? Consultez le [README](README.md) technique.
- Vous migrez depuis une ancienne bibliothèque Mariner Paperless ?
  Consultez [MIGRATION.md](MIGRATION.md) — c'est une étape de conversion
  unique que ce guide ne couvre pas.
