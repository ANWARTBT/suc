# Architecture

```mermaid
flowchart LR
  User[Utilisateur] --> Browser[Navigateur React]
  Browser --> Files[Fichiers locaux]
  Files --> SHA[Web Crypto SHA-256]
  SHA --> Tree[Module arbre et preuves Merkle]
  Tree --> Manifest[Manifeste JSON local]
  Browser --> Wallet[MetaMask]
  Wallet --> Contract[Contrat BatchRegistry]
  Contract --> Chain[Blockchain Ethereum locale Hardhat]
  Browser -->|lecture racine par RPC| Contract
  Tree -->|preuve vérifiée contre racine lue| Browser
```

Les fichiers et preuves restent dans l’environnement local. Le contrat conserve uniquement racine, quantité, empreinte Keccak-256 du manifeste, créateur et date. Le navigateur effectue le calcul SHA-256 et la vérification. Le wallet signe la transaction d’enregistrement ; la racine fiable vient ensuite d’un appel RPC au contrat.
