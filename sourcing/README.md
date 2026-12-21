# Sourcing — local shopping lists by country and language

The design and its [generic shopping list](../prototype/p1/shopping-list.xlsx) are written once, in English and millimetres. This folder maps that list to **real products in real stores**, one folder per country and language, filled in by the people who build there.

| Folder | Country | Language | Currency | Status |
| --- | --- | --- | --- | --- |
| [fr-FR](fr-FR/README.md) | France | Français | EUR | started (Leroy Merlin + alternatives) |
| [_template](_template/README.md) | copy this to add yours | | | |

Wanted next: es-ES, fr-BE, nl-BE, de-DE, it-IT, en-GB… Open a pull request with a new folder.

## How it works

1. Every line of the generic list has a **key** (`PLY15`, `BAT44`, `SCR6x100`…) and an **accepts** column: the range of products that still work without changing the design.
2. A local folder has one Excel workbook per build: `c1-r1.1-p1.xlsx`, plus a printable `c1-r1.1-p1.pdf` made from it = concept C1, CAD revision r1.1, prototype build pack P1. It lists, for each key, a local product that falls inside the accepts range.
3. The folder's README is written in the local language: what to ask for in store, what is hard to find, tips.
4. [check_sourcing.py](check_sourcing.py) checks every local workbook against the generic list.

## Folder names

`language-COUNTRY` ([BCP 47](https://www.rfc-editor.org/info/bcp47)): ISO 639-1 language, lower case, then ISO 3166-1 country, upper case. A country with several languages gets several folders (`fr-BE`, `nl-BE`), because product names and stores differ by language.

## Columns of a local workbook

| Column | Content |
| --- | --- |
| `key` | Key from the generic list. Every key appears once. |
| `qty` | How many packs/pieces to buy for this build, after pack sizes |
| `store` | Store or chain name |
| `product` | Product name as written in the store, local language |
| `store_ref` | The store's own reference or the EAN barcode |
| `url` | Product page, plain link (no affiliate or tracking parameters) |
| `pack` | What one unit contains (e.g. `200 pcs`, `2.4 m`, `1 sheet`) |
| `unit_price` | Price of one pack, decimal point, no currency symbol. Empty if unknown |
| `currency` | ISO 4217 code: `EUR`, `GBP`, `CHF`, `USD`… |
| `checked_on` | Date the line was checked, `YYYY-MM-DD` |
| `status` | `verified`, `listed`, `substitute` or `missing` (below) |
| `notes` | Local language. Anything a builder must know |

Status:

- `verified`: seen in store or on the store site, price and stock checked on `checked_on`.
- `listed`: product exists (reference found), price or stock not checked.
- `substitute`: differs from the generic item but stays inside its accepts range. Say how in `notes`.
- `missing`: no local product found yet. `product` gives the local name to ask for.

## Units and currency

- The design stays metric. A product sold in other units is fine if its **actual** size is inside the accepts range: write the actual size in `notes`.
- A product outside the range (thicker plywood, 38 mm battens…) needs the CAD regenerated with that thickness first. Do not round a cut list. Imperial-only markets need the separate variant described in [requirements DOC-02](../docs/requirements.md).
- Prices are indicative and dated. Totals are not stored: they go out of date. Never convert currencies in the file.

## Rules

- No personal data, no affiliate links, no store-specific promotions.
- One line per key. Use the store where most people in the country will find it; when that store does not have the item, put another store's product, name and link. Alternatives go in `notes` with their reference.
- Re-check `checked_on` when you edit a line.
- Run the check before a pull request:

```sh
python3 sourcing/check_sourcing.py
```
