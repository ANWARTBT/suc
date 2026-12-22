# Traçabilité des exigences du cours

| Exigence | Implémentation | Preuve dans le dépôt / démonstration |
|---|---|---|
| Calculer les empreintes d’un lot de fichiers | SHA-256 Web Crypto sur octets bruts | `src/merkle.ts`; test Vitest |
| Construire un arbre de Merkle | Préfixes 00/01, découpe RFC 9162-style | `src/merkle.ts`; tests 1, 2, 3, 4, 5, 7, 8, 10 |
| Enregistrer la racine sur blockchain | `BatchRegistry.registerBatch` et transaction portefeuille | `contracts/BatchRegistry.sol`, `scripts/deploy.ts`, UI « Enregistrer » |
| Générer preuve d’inclusion | Chemin ordonné feuille-vers-racine avec position | `makeProof` dans `src/merkle.ts`; interface de vérification |
| Vérifier par interface frontend | Rehash fichier, preuve, racine lue depuis contrat | `src/main.tsx`, `verifyProof` |
| Tester fichier modifié | Le digest recalculé différent invalide l’inclusion | UI « Vérifier une inclusion » et tests Vitest |
| Ordre déterministe et noms uniques | Normalisation NFC, rejet doublons, ordre lexicographique | `normalizeFiles`; tests Vitest |
| Manifeste JSON | Index, nom, taille, digest, feuille, batch, racine, taille et date | bouton d’export dans `src/main.tsx` |
| Explication des limites | Distinction intégrité / vérité et réseau local | README et panneau « Ce que cela prouve » |
