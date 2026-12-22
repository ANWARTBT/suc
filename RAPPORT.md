# Rapport de projet — Vérification de lots de données par preuves de Merkle

**Projet universitaire · Blockchain et intégrité des données**  
**Titre officiel :** Vérification de lots de données par preuves de Merkle  
**Version :** prototype React / TypeScript / Solidity sur réseau local Hardhat

## Résumé

Ce projet permet de calculer localement l’empreinte SHA-256 de plusieurs fichiers, de construire une racine de Merkle déterministe, puis d’enregistrer cette racine sur un contrat Solidity. Pour vérifier un fichier, le navigateur recalcule son empreinte et son chemin de preuve, puis compare la racine obtenue à celle lue depuis le contrat. Les fichiers complets ne sont pas envoyés au contrat ni à un serveur applicatif.

Le résultat prouve une inclusion cryptographique et l’intégrité par rapport à un lot enregistré. Il ne prouve ni la vérité du contenu, ni son auteur, ni sa validité juridique. Le réseau Hardhat local sert à une démonstration pédagogique, pas à une production décentralisée.

## 1. Besoin et modèle de confiance

Une organisation peut vouloir montrer qu’un document est resté identique depuis son inclusion dans un lot. Enregistrer chaque fichier sur la chaîne serait coûteux et exposerait du contenu. Le projet publie donc un engagement compact : la racine de Merkle. Le manifeste et les fichiers restent hors chaîne ; l’application garde les données du calcul en mémoire de session et peut exporter un manifeste JSON.

Pour que la vérification ait une référence de confiance, elle interroge le contrat via RPC. Un digest ou une racine fournis seulement par l’utilisateur ne suffisent pas à prouver qu’un batch a été enregistré.

## 2. Architecture

```mermaid
flowchart LR
  U[Utilisateur] --> R[Navigateur React]
  R --> F[Fichiers locaux]
  F --> H[Web Crypto SHA-256]
  H --> M[Module Merkle et preuves]
  M --> J[Manifeste JSON local]
  R --> W[MetaMask / portefeuille]
  W --> C[Contrat BatchRegistry]
  C --> B[Hardhat local, chaîne EVM]
  R -->|lecture RPC racine| C
  M -->|racine calculée comparée à la racine de confiance| R
```

**Flux de création :** sélection → normalisation des noms → tri → SHA-256 fichier → hash feuille → arbre et preuves → manifeste local → transaction signée → confirmation et lecture de l’identifiant.

**Flux de vérification :** lot et preuve → fichier choisi → SHA-256 recalculé → feuille recalculée → étapes de preuve → lecture de la racine enregistrée → comparaison → résultat explicite.

## 3. Cryptographie et construction de l’arbre

### 3.1 Entrées et ordre

Le navigateur lit les octets du fichier. Le nom est normalisé en Unicode NFC. Les doublons après normalisation sont refusés. Les fichiers sont ordonnés lexicographiquement par leur nom normalisé ; l’indice affiché correspond à cet ordre. Ainsi, deux créations avec les mêmes fichiers et noms produisent le même arbre.

### 3.2 Formules

Pour `fileBytes` :

```text
fileDigest = SHA-256(fileBytes)
leafHash   = SHA-256(0x00 || fileDigest)
nodeHash   = SHA-256(0x01 || leftHash || rightHash)
```

La concaténation porte sur les octets bruts. Les hexadécimaux affichés ne sont que leur représentation lisible. Le préfixe `0x00` sépare les feuilles des nœuds internes préfixés `0x01` (séparation de domaines).

### 3.3 Arbre RFC 9162-style

Pour une seule feuille, la racine est la feuille hachée. Pour `n > 1`, on coupe au plus grand `k` puissance de deux strictement inférieur à `n`, puis on combine récursivement les sous-arbres `[0,k)` et `[k,n)`. Il n’y a aucune duplication de dernière feuille. Pour trois fichiers, gauche contient les fichiers 0 et 1, droite le fichier 2.

### 3.4 Inclusion et vérification

La preuve fournit, dans l’ordre feuille-vers-racine, chaque hash frère et sa position gauche/droite. Le vérificateur contrôle l’indice, la taille et le nombre de frères attendu par la structure récursive. Il rehash le fichier. Si son digest diffère du digest enregistré, il échoue immédiatement avec une raison lisible. Sinon, il reconstitue la racine et la compare à la valeur lue du contrat. Le chemin d’une preuve à un seul fichier est vide et la racine candidate est la feuille.

## 4. Fonctions et code

### `src/merkle.ts` — logique cryptographique

- `digestFile` : SHA-256 sur un buffer d’octets.
- `leafHash` : validation du hash de 32 octets, puis SHA-256 du préfixe feuille et digest.
- `normalizeFiles` : rejette un lot vide, normalise NFC, rejette les noms vides/chemins/doublons, calcule digest et feuille, trie les enregistrements.
- `merkleRoot` et sa fonction récursive interne : validates les feuilles et applique la découpe RFC 9162-style.
- `makeProof` et `pathFor` : génèrent les frères du bas vers le haut et leurs positions.
- `verifyProof` : valide les paramètres, attend exactement le nombre de frères calculé, refait les hashes et compare au root transmis par l’appelant.

### `src/main.tsx` — interface et appels blockchain

- État React : fichiers sélectionnés, empreintes, preuves, wallet, adresse du contrat, lot confirmé, statut et résultat de vérification.
- Création : sélection multiple et glisser-déposer, calcul, ordre, racine et export JSON.
- Connexion : `BrowserProvider` ethers.js expose le wallet de navigateur ; le signataire soumet l’appel de contrat.
- Enregistrement : `registerBatch`; la confirmation `tx.wait()` est exigée avant d’afficher le lot confirmé. Le contrat fournit le batch ID via `getBatchCount()` après inclusion de la transaction.
- Vérification : le contrat est lu par un provider RPC, `getBatch(batchId)` donne la racine de confiance, puis la preuve est vérifiée localement.
- Trace : digest, feuille, frères, racine candidate et racine blockchain sont affichés.
- Les lots sont conservés dans `localStorage` sans les octets des fichiers. Pour vérifier après rechargement, l’utilisateur doit resélectionner un fichier et la racine doit être lue sur chaîne.

### `contracts/BatchRegistry.sol` — contrat

`Batch` stocke identifiant, racine `bytes32`, nombre de fichiers, hash du manifeste, adresse créatrice, date et existence. `registerBatch` refuse la racine nulle et zéro fichier, attribue un identifiant croissant, enregistre `block.timestamp` et émet `BatchRegistered`. `getBatch`, `getBatchCount` et `batchExists` permettent de lire l’état. Le contrat n’accepte ni fichier complet ni tableau de preuve.

### Déploiement et configuration

- `hardhat.config.cjs` configure Hardhat, ethers et le compilateur Solidity local 0.8.26 fourni comme dépendance ; cela permet les tests sans télécharger le compilateur.
- `scripts/deploy.cjs` déploie le contrat et écrit `deployment.json`.
- `package.json` définit le serveur Vite, les tests, le nœud local, le déploiement et les tests du contrat.

### Présentation

`src/style.css` définit une interface française, sobre et responsive : fond neutre, bleu profond, tables et textes monospace pour hashes. `index.html` charge React. Le dossier `samples/` fournit des données de démonstration. La création du lot se fait avec les exemples dans l’interface.

## 5. Pourquoi ces choix, et pourquoi pas les alternatives ?

| Choix | Raison | Alternative non retenue |
|---|---|---|
| SHA-256 via Web Crypto | Standard largement disponible, calcul direct navigateur, pas de dépendance de hash côté interface | Hash côté serveur : exige d’envoyer les fichiers et crée une confiance/dépendance serveur |
| Hash brut et préfixes 00/01 | Sérialisation non ambiguë et domaines feuille/nœud séparés | Hash de chaînes hex : hache les caractères, pas les octets convenus |
| Découpe RFC 9162-style | Structure unique pour les tailles non puissance de deux, sans duplication implicite | Dupliquer le dernier nœud : autre convention, ambiguë si non spécifiée |
| Tri par nom normalisé NFC | Racine reproductible entre postes à noms équivalents | Ordre de sélection utilisateur : dépend de l’ordre du navigateur/de sélection |
| React + TypeScript + Vite | UI à états explicites, types pour les structures de preuve, boucle de développement rapide | HTML statique : moins adapté aux états wallet, transaction et preuve ; framework serveur lourd : inutile pour calcul navigateur/local |
| ethers.js v6 | Provider, signer, lecture et transaction EVM dans une API concise | SDK plus lourd ou interaction RPC manuelle : réimplémente ABI et encodage |
| Solidity / contrat minimal | Engagement public lisible et vérifiable sur EVM | Base SQL : opérateur modifiable et pas de vérification publique par consensus ; stocker fichiers sur chaîne : coûts et exposition inutiles |
| Hardhat local | Démo reproductible, comptes de test et exécution sans fonds réels | Mainnet/testnet distant : dépendance réseau et frais, hors besoin de démonstration locale |
| Manifeste hors chaîne | Métadonnées par fichier et preuves sans coût de stockage on-chain | Tout stocker en contrat : coûteux et inutile pour l’inclusion |

Le hash du manifeste enregistré est `keccak256(UTF-8(JSON.stringify(manifeste))` via ethers. Ce hash est un engagement de métadonnées séparé du SHA-256 utilisé dans l’arbre. Le manifeste exporté doit rester disponible si l’utilisateur veut conserver les métadonnées/proofs après sa session.

## 6. Exécuter et démontrer

À partir de `D:/sucproject` :

```sh
npm install
npm run chain
```

Autre terminal :

```sh
npm run deploy:local
npm run dev
```

Sur cette session, `npm run chain` a démarré sur `http://127.0.0.1:8545/`; `npm run deploy:local` a affiché `0x5FbDB2315678afecb367f032d93F642f64180aa3`. Le serveur Vite a démarré sur `http://localhost:5174/` parce que 5173 était déjà utilisé. Ajouter dans MetaMask le réseau local, chain ID `31337`, et un compte Hardhat de développement. Ces comptes et clés sont publics et ne doivent jamais être utilisés ailleurs.

1. Ouvrir l’interface et connecter le wallet local.
2. « Charger les exemples », puis calculer ; observer l’ordre, digests et racine.
3. Entrer l’adresse du contrat, approuver la transaction et attendre le message de confirmation.
4. Sélectionner l’indice du fichier et choisir le même fichier ; observer le succès et développer la trace.
5. Pour le cas négatif, créer une copie modifiée du fichier original après l’enregistrement, puis sélectionner la copie. Le digest est différent et la preuve doit échouer.

Les résultats de tests réellement obtenus après les derniers changements : `npm test` : 10/10 tests Vitest réussis ; `npm run build` : typecheck et build Vite réussis ; `npm run contract:test` : 2/2 tests Solidity réussis. Le test Merkle comprend tailles 1, 2, 3, 4, 5, 7, 8, 10 et contenu modifié. Il ne remplace pas une démonstration UI E2E complète.

## 7. Limites et améliorations possibles

- Le projet est un prototype mono-interface sur Hardhat local, pas une chaîne de production.
- Le lot et les proofs sont en état de session/navigateur ; le manifeste JSON est nécessaire à une conservation autonome. Les octets n’y sont pas inclus.
- L’utilisateur doit sélectionner l’indice du fichier correspondant à sa preuve. La correspondance nom/indice doit être traitée avec soin ; une preuve externe importée et sa validation structurée complète seraient une extension utile.
- L’import de manifeste externe et la visualisation graphique de l’arbre ne sont pas implémentés, malgré les boutons/intentions de démonstration décrits initialement ; l’interface affiche la liste et la trace, pas un diagramme complet de nœuds.
- Aucun résultat transactionnel, hash de transaction ou lot de démonstration réel n’est revendiqué dans ce rapport, hormis le déploiement du contrat observé.
- Le contrat n’impose pas l’unicité des racines ni un schéma de manifeste ; il enregistre des engagements simples.

## 8. Questions probables du professeur et réponses

**1. Que prouve exactement votre système ?**  
Il prouve que les octets du fichier fourni donnent une feuille dont le chemin de Merkle mène à une racine enregistrée dans le contrat du réseau interrogé. Il ne prouve pas que le contenu soit vrai ou légal.

**2. Pourquoi ne pas enregistrer le fichier sur la blockchain ?**  
Le stockage de fichiers est volumineux, coûteux et public. La racine de Merkle engage de façon compacte l’ensemble ordonné ; les fichiers restent hors chaîne.

**3. Pourquoi hacher deux fois la feuille ?**  
La première opération SHA-256 calcule l’empreinte des octets du fichier. La seconde ajoute le préfixe `0x00` pour créer une feuille distincte du domaine des nœuds internes.

**4. Pourquoi les préfixes `0x00` et `0x01` ?**  
Ils séparent cryptographiquement les types de données, empêchant l’interprétation ambiguë d’une même préimage comme feuille ou nœud interne.

**5. Pourquoi les octets bruts et pas les chaînes hexadécimales ?**  
Les spécifications hashent 32 octets de digest et deux blocs de 32 octets pour un nœud. Hacher le texte hexadécimal donnerait un autre engagement.

**6. Comment traitez-vous trois fichiers ?**  
La plus grande puissance de deux strictement inférieure à 3 est 2. Les feuilles 0–1 forment la gauche, la feuille 2 la droite, puis les deux racines sont combinées.

**7. Pourquoi trier les noms ?**  
Pour qu’un même ensemble nommé produise une racine reproductible, indépendamment de l’ordre de sélection. NFC réduit les différences d’encodage Unicode équivalent ; les doublons NFC sont refusés.

**8. Pourquoi le nom n’est-il pas dans le hash ?**  
Dans cette version, le leaf commitment est explicitement défini comme `SHA-256(0x00 || fileDigest)` ; l’identité du fichier est reliée au nom et à son indice par le manifeste local. Si le nom devait être cryptographiquement engagé, il faudrait versionner une nouvelle formule incluant une sérialisation non ambiguë du nom.

**9. Comment le vérificateur sait-il quelle racine croire ?**  
Il lit `merkleRoot` avec `getBatch` du contrat à l’adresse configurée sur le réseau du provider. Une racine entrée par l’utilisateur ou calculée localement ne suffit pas.

**10. La blockchain stocke-t-elle les preuves ?**  
Non. Le contrat conserve racine, nombre de fichiers, hash du manifeste, adresse du créateur et timestamp. Les preuves sont recalculées localement.

**11. Que se passe-t-il si un fichier est modifié ?**  
SHA-256 produit un digest différent. Il ne correspond plus au digest du manifeste/proof, et le vérificateur renvoie l’échec avec la raison. Ce n’est pas un résultat simulé.

**12. Pourquoi un hash de manifeste Keccak et SHA-256 pour les fichiers ?**  
SHA-256 est la formule imposée pour les feuilles. Keccak-256 via ethers est utilisé pour l’engagement du JSON, pratique EVM ; les deux usages sont documentés et ne sont pas confondus.

**13. Pourquoi utiliser un réseau local ?**  
Il permet une démonstration répétable sans fonds ni frais, avec de vrais appels EVM et transactions locales. Il ne fournit pas la sécurité économique ou le consensus d’un réseau public.

**14. Un fichier vide est-il autorisé ?**  
Oui : il a une empreinte SHA-256 valide correspondant à zéro octet. Le lot, lui, doit contenir au moins un fichier.

**15. Que protège la normalisation NFC ?**  
Elle rend équivalentes des séquences Unicode canoniquement équivalentes pour le tri et la détection de doublon. Elle ne normalise pas le contenu fichier.

**16. Quels tests avez-vous réellement exécutés ?**  
10 tests Merkle Vitest et 2 tests Hardhat Solidity, tous réussis ; `npm run build` a passé TypeScript et Vite. Pas de test Playwright/UI automatisé.

**17. Que manque-t-il pour une production ?**  
Réseau et RPC fiables, audit contractuel, gestion versionnée des manifests et proofs, import/validation structurée, protection contre mauvaise configuration réseau/adresse, tests E2E, politique de conservation et éventuellement mécanisme d’identité/provenance distinct.

**18. Le créateur est-il prouvé ?**  
Le contrat enregistre l’adresse qui a soumis la transaction. Cela prouve qu’une clé contrôlant cette adresse a signé l’opération, pas l’identité civile de la personne.

## 9. Références de fichiers

- `src/merkle.ts` — hashes, arbre et preuves.
- `src/main.tsx` — interface, provider et flux transactionnel.
- `src/style.css` — style et responsive.
- `contracts/BatchRegistry.sol` — contrat de registre.
- `scripts/deploy.cjs`, `hardhat.config.cjs` — déploiement et configuration locale.
- `test/merkle.test.ts`, `test/BatchRegistry.cjs` — tests.
- `docs/algorithm.md`, `docs/architecture.md`, `docs/demo-script.md`, `docs/requirements-traceability.md` — documentation complémentaire.
