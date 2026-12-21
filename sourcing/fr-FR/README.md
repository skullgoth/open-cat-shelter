# France — liste d'achats locale (fr-FR)

Correspondance entre la [liste générique](../../prototype/p1/shopping-list.md) du prototype P1 et des produits vendus en France. Détail ligne par ligne, avec enseigne, référence et lien : [c1-r2-p1.xlsx](c1-r2-p1.xlsx) (Excel), version imprimable [c1-r2-p1.pdf](c1-r2-p1.pdf). Monnaie : EUR.

**État au 21/12/2026 :** 21 articles sur 31 ont un produit identifié. Leroy Merlin d'abord ; quand Leroy Merlin ne l'a pas, une autre enseigne est indiquée (Brico Dépôt, Castorama, Bricomarché, Mr Bricolage, fournisseur pro). Les 10 restants sont des articles courants (peinture, papier abrasif, dalles, paille, vis des pièces imprimées optionnelles, filament…) ou introuvables en grande surface (grenouillère inox).

**Prix et stock non vérifiés.** Les sites refusent les accès automatisés : les références viennent des adresses des fiches produit (chez Leroy Merlin, le nombre à la fin de l'adresse est la référence ; ailleurs c'est souvent l'EAN). Vérifier en magasin ou dans l'appli, puis passer la ligne en `verified` avec le prix et la date.

## Sections standard utilisées (révision r2)

Le design utilise les sections qu'on trouve partout en France :

| Article | Standard France |
| --- | --- |
| Tasseau de cadre | raboté 44 × 44 mm, 2,40 m |
| Tasseau de cales du toit | raboté 27 × 44 mm, 2,40 m |
| Contreplaqué extérieur | 15 mm (peau extérieure) et 10 mm (peau intérieure, toit) |
| Isolant | XPS 40 mm, 125 × 60 cm (dans le cadre de 44 mm : 4 mm de lame d'air fermée, voulu) |
| Pieds | poteau 70 × 70 mm classe 4 |
| Visserie | inox A2, 4 × 30 / 5 × 50 / 6 × 100 |

## Bon à savoir

- Leroy Merlin fait la **découpe sur mesure** du contreplaqué. Apporter [cut-plan.pdf](../../prototype/p1/cut-plan.pdf) : deux plaques de 15 mm et deux de 10 mm. Les découpes biaises et les ouvertures restent à faire chez soi.
- Tasseaux : vérifier au mètre, 43 à 45 mm. Prendre des tasseaux droits et secs.
- Ne pas confondre la **colle D3** (résiste à l'humidité) et la **colle PU / D4** (extérieur) : prendre PU ou D4.

## Vocabulaire magasin

| Clé | Demander |
| --- | --- |
| PLY15 / PLY10 | Contreplaqué extérieur (CTBX) ou okoumé extérieur / nautique, 15 mm / 10 mm |
| BAT44 / BAT27 | Tasseau raboté 44 × 44 / 27 × 44 |
| POST70 | Poteau 70 × 70 autoclave classe 4 |
| XPS40 | Polystyrène extrudé (XPS) 40 mm |
| SCR… | Vis bois inox tête fraisée |
| HINGE | Paumelle inox (charnière à broche, le couvercle se dégage) |
| LATCH | Grenouillère inox |
| EYE / CHAIN / QLINK | Piton à visser inox / chaîne inox / maillon rapide inox |
| BRACKET | Équerre inox |
| GASKET | Joint EPDM adhésif profil P |
| PVCSTRIP | Lanière PVC souple transparente 200 × 2 mm |
| LINER | Plaque PVC expansé ou PP alvéolaire 3–5 mm |
| GLUE | Colle bois PU extérieur (D4) |

## Contribuer

Meilleure référence, prix vérifié, enseigne plus pratique ? Modifier la ligne du fichier Excel (date `checked_on` du jour), lancer `python3 sourcing/check_sourcing.py` et proposer une pull request. Règles : [sourcing/README.md](../README.md).
