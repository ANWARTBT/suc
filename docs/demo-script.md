# Script de démonstration — 4 minutes

1. Démarrer le nœud Hardhat local, déployer `BatchRegistry` et ouvrir le frontend.
2. Configurer MetaMask sur localhost:8545, chain ID 31337 ; connecter un compte de développement.
3. Charger les exemples. Montrer que les fichiers restent locaux et que les noms apparaissent dans un ordre trié.
4. Calculer les empreintes SHA-256, les feuilles et la racine. Exporter le manifeste JSON.
5. Entrer l’adresse affichée par le déploiement, puis enregistrer. Montrer l’approbation wallet, hash de transaction, confirmation, numéro de bloc et identifiant du lot.
6. Choisir un fichier enregistré, sélectionner le fichier d’origine. Montrer la racine relue du contrat et le résultat réussi.
7. Ouvrir la trace : digest, feuille, frères ordonnés et comparaison finale.
8. Sélectionner une copie modifiée du fichier (ou modifier un octet après la création du lot). La vérification doit échouer car le digest ne correspond pas au digest engagé.
9. Conclusion : l’inclusion exacte est vérifiée contre une racine blockchain locale ; cela ne garantit ni vérité, ni auteur, ni disponibilité. Le réseau local est un prototype, pas une blockchain de production.
