# Template — copy to add your country

1. Copy this folder to `sourcing/<language>-<COUNTRY>/` (e.g. `es-ES`, `nl-BE`).
2. Fill `c1-r1.1-p1.xlsx` (Excel, LibreOffice Calc or Google Sheets, keep the .xlsx format): one line per key of the [generic list](../../prototype/p1/shopping-list.xlsx). Pick products inside each key's **accepts** range. Use `missing` when you have not found one yet: a partial list is welcome.
3. Replace this README with one in your language: stores, what to ask for, what is hard to find, tips (e.g. which store cuts plywood).
4. Run `python3 sourcing/check_sourcing.py` and open a pull request.

Column meanings, status values, currency and unit rules: [sourcing/README.md](../README.md).
