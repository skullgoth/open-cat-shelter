# France — liste d'achats locale (fr-FR)

Correspondance entre la [liste générique](../../prototype/p1/shopping-list.md) du prototype P1 et des produits vendus en France. Détail ligne par ligne, avec références et liens : [c1-r1-p1.csv](c1-r1-p1.csv). Monnaie : EUR.

**État au 21/12/2026 :** 16 lignes sur 28 ont un produit identifié. Les références Leroy Merlin viennent de l'adresse des fiches produit (le nombre à la fin est la référence). Le site Leroy Merlin refuse les accès automatisés : **aucun prix ni stock n'a été vérifié** (statut `listed`). Il faut contrôler en magasin ou dans l'appli, puis passer la ligne en `verified` avec le prix et la date.

## Points durs en France

1. **Tasseaux 40 × 40.** Leroy Merlin vend du 38 × 38 brut et du 44 × 44 raboté, pas de 40 × 40. Or l'épaisseur du tasseau fixe l'épaisseur de l'isolant. Il existe du 40 × 40 ailleurs (ex. Mr Bricolage, « latte 40 × 40 sapin traité »). Toujours mesurer : il faut entre 39 et 41 mm.
2. **Contreplaqué 9 mm.** Leroy Merlin, en ligne, propose 10 mm. Un millimètre de plus change les cotes (le plancher ne rentre plus). Prendre du 9 mm marine/extérieur ailleurs, ou régénérer le CAD.
3. **XPS 40 mm.** Pas trouvé en ligne chez Leroy Merlin. Castorama et Brico Dépôt vendent du Soprema 125 × 60 × 40, mais à bords feuillurés : prendre les 3 panneaux.
4. **Lanières PVC.** Rarement en grande surface de bricolage : fournisseurs pro, au mètre.

## Bon à savoir

- Leroy Merlin fait la **découpe sur mesure** du contreplaqué (okoumé nautique 15 mm, réf. 62021414). Apporter [cut-plan.pdf](../../prototype/p1/cut-plan.pdf) ou la liste des pièces P01–P60 avec leurs cotes : les découpes biaises et les ouvertures restent à faire chez soi.
- Visserie : tout en **inox** (A2 ou A4). Les remplacements proposés (Spax 4,5 × 40, Standers 6 × 100…) restent dans les plages acceptées par la liste générique.
- Ne pas confondre la **colle D3** (résiste à l'humidité) et la **colle PU / D4** (extérieur) : prendre D4 ou PU.

## Vocabulaire magasin

| Clé | Demander |
| --- | --- |
| PLY15 / PLY9 | Contreplaqué extérieur (CTBX) ou marine, 15 mm / 9 mm |
| BAT40 / BAT25 | Tasseau (ou latte) 40 × 40 / 25 × 40 |
| POST70 | Poteau 70 × 70 autoclave classe 4 |
| XPS40 | Polystyrène extrudé (XPS) 40 mm, bords droits |
| SCR… | Vis bois inox tête fraisée |
| HINGE | Charnière inox |
| LATCH | Grenouillère inox |
| EYE / CHAIN / QLINK | Piton à visser inox / chaîne inox 3 mm / maillon rapide inox |
| BRACKET | Équerre inox |
| GASKET | Joint EPDM adhésif profil P |
| PVCSTRIP | Lanière PVC souple transparente 200 × 2 mm |
| LINER | Plaque PP alvéolaire ou PVC expansé 3–5 mm |
| GLUE | Colle bois PU extérieur (D4) |

## Contribuer

Vous avez trouvé une meilleure référence, un prix, une enseigne plus pratique ? Modifiez la ligne du CSV (date `checked_on` du jour), lancez `python3 sourcing/check_sourcing.py` et proposez une pull request. Règles : [sourcing/README.md](../README.md).
