# Algorithme déterministe de Merkle

## Entrées et ordre

Les octets du fichier sont lus dans le navigateur. Les noms sont normalisés Unicode NFC ; deux noms normalisés identiques sont refusés. L’ordre lexicographique croissant des noms détermine indices, feuilles et chemins de preuve. Taille et date de création sont des métadonnées du manifeste, pas des entrées cryptographiques.

## Hachages

SHA-256 produit 32 octets. `fileDigest = SHA-256(fileBytes)`. `leafHash = SHA-256(0x00 || fileDigest)`. `nodeHash = SHA-256(0x01 || leftHash || rightHash)`. Les concaténations utilisent les octets bruts, non les caractères hexadécimaux. L’interface encode les valeurs en hexadécimal minuscule.

Les préfixes différents séparent les domaines feuille et nœud : une suite d’octets utilisée comme digest de fichier ne peut être confondue par construction avec une représentation de nœud interne.

## Construction (RFC 9162-style)

Pour une feuille, la racine est sa feuille hachée. Pour `n > 1`, soit `k` la plus grande puissance de deux strictement inférieure à `n`. La racine est `H(0x01 || MTH(feuilles[0:k]) || MTH(feuilles[k:n]))`. Il n’y a pas de duplication pour les tailles impaires. Exemple `n=3`: sous-arbre gauche à deux feuilles et sous-arbre droit à une feuille.

## Preuve et vérification

La preuve récursive descend vers l’indice cible ; à chaque retour elle ajoute la racine du sous-arbre frère et sa position gauche/droite. Son ordre est feuille-vers-racine. Le vérificateur contrôle taille et indice, exige le nombre de frères correspondant aux découpes, recalcule le digest puis la feuille préfixée, applique chaque frère avec le préfixe interne et compare le résultat à une racine lue du contrat. Pour un arbre à un fichier, le chemin est vide et la racine est la feuille elle-même.

Les tailles non puissances de deux suivent la même découpe récursive ; il ne faut ni compléter le dernier niveau par duplication, ni adopter une convention implicite de nœud impair.
