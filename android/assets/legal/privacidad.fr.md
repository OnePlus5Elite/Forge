# Confidentialité

Version 2 · 18 octobre 2026 · S'applique à Hefesto 0.7.6 et suivants.

## L'essentiel

Hefesto ne collecte pas tes données. Pas de comptes, pas de compteurs d'utilisation, pas de publicité ni d'analyse, et aucun serveur du projet ne reçoit ce que tu fais dans l'app. Tout reste sur ton téléphone sauf ce que tu envoies toi-même, et voici, point par point, quand cela arrive.

## Ce qui est stocké sur ton téléphone

- Tes projets, leurs fichiers, leurs conversations avec l'agent, leur mémoire (MEMORIA.md) et leur corbeille, dans le stockage privé de l'app.
- Tes réglages : apparence, langue, agent choisi, thèmes enregistrés, fonds et couvertures (une copie réduite des images choisies est conservée).
- Tes clés d'IA et des sources de la Bibliothèque, et l'accès GitHub si tu le connectes, chiffrés et exclus des sauvegardes Android.
- L'environnement Linux, les outils de l'Agora et les modèles que tu installes.
- Le journal d'activité de l'app et les rapports de fermetures inattendues, pour que tu puisses examiner une panne. Ils ne sortent pas de là si tu ne les envoies pas.

Rien de tout cela n'est envoyé nulle part tout seul. À la désinstallation, Android efface tout.

## Quand quelque chose quitte le téléphone

Seulement quand tu le demandes, et toujours vers qui tu choisis :

- Agent avec ta clé d'IA : ta demande, le contexte du projet que l'agent doit lire et les pièces jointes que tu lui donnes vont au fournisseur de cette clé (OpenAI, Google, Anthropic, OpenRouter ou celui que tu configures), selon ses conditions. Hefesto ne voit ni ne conserve cette conversation hors de ton téléphone.
- Agents externes (Antigravity, OpenCode, etc.) : tu les installes depuis l'Agora et ils parlent à leurs propres services avec ton compte. Leurs conditions s'appliquent.
- Modèles locaux : ils tournent sur le téléphone. Les télécharger est une connexion à Hugging Face ; les utiliser ne connecte à rien.
- GitHub : cloner, pousser des changements ou ouvrir des pull requests utilise ton compte GitHub. Pour le connecter sans mettre de secrets dans l'app, l'échange d'autorisation passe par un petit intermédiaire du projet (un Worker Cloudflare) qui garde l'état de cette étape pendant cinq minutes puis l'efface ; il ne voit jamais ton code ni tes fichiers.
- Agora et Bibliothèque : télécharger un outil ou une ressource est une connexion au serveur où elle vit (GitHub, les dépôts Ubuntu, Hugging Face, Sketchfab, Pexels, Pixabay, Freesound, Poly Haven…). Les sources à clé utilisent la clé que tu as saisie.
- Vérifier une nouvelle version : une requête à GitHub pour la liste des versions publiées. Elle n'emporte rien de toi au-delà de ce qu'emporte toute connexion (ton adresse IP).
- Signaler un problème : c'est toi qui l'envoies. Il contient ce que tu écris, les versions de Hefesto et d'Android, le modèle du téléphone, la mémoire, l'agent actif et les dernières lignes du journal. Les clés, jetons et mots de passe sont caviardés avant l'envoi, même collés par erreur. Tu vois le texte complet avant d'envoyer. Il arrive dans le courriel de l'auteur via un service de formulaires ; tu peux aussi le copier ou le partager comme tu veux au lieu de l'envoyer.
- Soutenir le projet : le bouton ouvre la page Ko-fi dans ton navigateur. Ce qui s'y passe est entre Ko-fi et toi.

## Autorisations

- Internet : pour tout ce qui précède.
- Micro : seulement pour dicter dans le chat, avec la reconnaissance vocale de ton téléphone. Demandé la première fois que tu touches le micro, et refusable : l'app continue de fonctionner.
- Notifications : pour te prévenir quand l'agent termine, demande une autorisation ou échoue, et pour continuer à travailler écran éteint.
- Appareil photo : Hefesto ne demande pas cette autorisation. « Prendre une photo » ouvre l'app appareil photo du téléphone et reçoit la photo.
- Fichiers : Hefesto utilise le sélecteur d'Android. Il ne touche que les fichiers que tu choisis d'ouvrir, d'importer ou d'exporter.
- Installer des applications : pour que tu puisses installer les APK que tu compiles. Toujours via l'installateur d'Android.
- Sans limites de batterie (optionnel) : pour qu'Android ne coupe pas une compilation ou une longue réponse.

## Mineurs

Hefesto ne s'adresse pas aux moins de 16 ans et ne demande de données à personne.

## Tes droits

Comme Hefesto ne conserve aucune donnée te concernant nulle part, il n'y a rien à demander ni à effacer hors de ton téléphone. Pour effacer ce qu'il contient : supprime les projets voulus, efface le journal depuis Réglages › Aide, ou désinstalle l'app. Si tu as envoyé un rapport et veux qu'il soit supprimé, écris depuis Réglages › Aide et il est effacé.

## Modifications

Si ce texte change, son numéro de version et sa date changent, et l'app le signale avec les nouveautés de la version. Les versions précédentes restent dans l'historique du dépôt public.

## Contact

Réglages › Aide › Signaler un problème, ou le dépôt public de Hefesto sur GitHub.
