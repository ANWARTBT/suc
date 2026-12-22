# Vérification de lots de données par preuves de Merkle

Prototype universitaire d’intégrité vérifiable : les fichiers sont hachés localement, une racine de Merkle est enregistrée sur un réseau Ethereum local et une preuve d’inclusion est recalculée dans le navigateur. Il prouve la correspondance exacte au lot engagé, jamais la véracité du contenu.

## Architecture et prérequis

React + TypeScript + Vite, ethers.js v6, Web Crypto SHA-256, Solidity 0.8.24, Hardhat et Vitest. Le navigateur lit les fichiers sans téléversement. Le manifeste et les preuves sont téléchargés localement. La chaîne ne stocke que racine, nombre de fichiers, hash du manifeste, créateur et date.

## Installation et lancement

Node.js 20+ recommandé, npm installé.

```sh
npm install
npm run chain
```

Dans un autre terminal, depuis ce dossier :

```sh
npm run deploy:local
npm run dev
```

Ouvrir l’URL Vite affichée (généralement http://localhost:5173). Dans MetaMask, ajouter le réseau `http://127.0.0.1:8545`, chain ID `31337`, puis importer un compte de développement Hardhat. **Ne jamais utiliser une clé Hardhat sur un réseau réel.** Copier l’adresse affichée au déploiement dans le champ Adresse du contrat et connecter le portefeuille.

## Démonstration

Cliquer « Charger les exemples », puis « Calculer les empreintes et l’arbre ». Exporter le manifeste JSON si souhaité. Enregistrer via le portefeuille ; seul l’état confirmé de la transaction présente le lot comme enregistré. Garder les onglets ouverts : les octets des fichiers ne sont pas conservés dans localStorage. Choisir un fichier du lot puis le sélectionner dans « Vérifier une inclusion » ; le contrat est interrogé pour sa racine de confiance.

Pour le cas modifié, avant le calcul du lot créer une copie modifiée de `samples/inventaire.txt` (p. ex. ajouter un caractère), l’inclure dans le lot, puis vérifier le fichier original contre sa preuve : échec issu du hash réellement recalculé. Ou construire un lot contenant la version originale puis sélectionner sa copie modifiée lors de la vérification.

## Algorithme

Pour chaque fichier trié par nom normalisé NFC : `digest = SHA-256(octets)`, feuille `SHA-256(0x00 || digest)`. Un nœud interne vaut `SHA-256(0x01 || gauche || droite)`. Les concaténations utilisent des octets bruts. Pour `n > 1`, couper récursivement au plus grand entier puissance de deux strictement inférieur à `n`; ne jamais dupliquer de feuille. Une seule feuille donne sa propre racine feuille. Les détails sont dans [docs/algorithm.md](docs/algorithm.md).

L’empreinte du manifeste on-chain est `keccak256(UTF-8(JSON.stringify(manifeste)))`, choix ethers cohérent et distinct de SHA-256 des feuilles. L’export JSON indique l’algorithme; on conserve les octets des fichiers uniquement en mémoire pour la session.

## Commandes

```sh
npm test                 # tests Merkle Vitest
npm run build            # vérification TypeScript et bundle Vite
npx hardhat test         # tests Solidity (réseau Hardhat éphémère)
```

## Structure

- `src/merkle.ts` — tri, digests, arbre, preuves, vérification.
- `src/main.tsx`, `src/style.css` — interface française responsive.
- `contracts/BatchRegistry.sol` — registre minimal.
- `scripts/deploy.ts` — déploiement local et adresse `deployment.json`.
- `test/merkle.test.ts` — tests de tailles 1, 2, 3, 4, 5, 7, 8, 10.
- `samples/` — exemples sans contenu externe.
- `docs/` — algorithme, traçabilité, script et architecture.

## Limites

Prototype réseau local : pas de consensus public, de disponibilité garantie des données, d’identité attestée, de provenance ni de preuve de vérité. Les métadonnées du lot et le hash du manifeste sont publics. Le manifeste exporté est une preuve locale ; il ne remplace pas une racine obtenue par RPC depuis un contrat fiable. Le portefeuille doit être sur le réseau local et le contrat doit y être déployé. Les fichiers ne quittent pas le navigateur.
