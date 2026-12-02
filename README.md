# Brněnské realitní inzeráty

Scraper sleduje prodej a pronájem bytů na území statutárního města Brna. Z Bezrealitky a Sreality sbírá také nabídky domů. Historie nabídek, cen a stažení inzerátů se zapisuje do soukromého repozitáře [brno-reality-data](https://github.com/kuchejak/brno-reality-data). Součástí sběru je týdenní report, HTML přehled a týdenní záloha.

Brněnská verze vychází z [pražského scraperu](https://github.com/ZMAN-91/prague-reality-scraper). Ve dne běží Sreality, Bezrealitky a Reality.iDNES.cz. Pro `www.sreality.cz` je v denním workflow nastavená výjimka z kontroly `robots.txt`. Pro kontrolu souřadnic slouží [mapová vrstva hranice Brna](https://gis.brno.cz/ags2/rest/services/PUBLIC/webles_C131/MapServer/8) od statutárního města Brna s využitím dat RÚIAN (ČÚZK).

## Provoz

- [GitHub Actions](https://github.com/kuchejak/brno-reality-scraper/actions) provádí sběr, zpracování a zápis přes `DATA_REPO_KEY`. Workflow **Verify data repository access** ověřuje čtení i možnost zápisu.
- Ve dne se sběr pokouší projít přibližně každé tři hodiny. Noční průchod navíc připraví CSV exporty. Report a záloha běží v pondělí s úterním opakováním při chybě. Adresní index RÚIAN se obnovuje začátkem měsíce.
- Automatické spuštění přes GitHub cron řídí proměnná `BRNO_AUTOMATION_ENABLED=true`. Pro ruční spuštění použij **Run workflow** na záložce Actions.
- Týdenní záloha běží v soukromém repozitáři. Při změně [zdrojového workflow](deploy/backup.yml) aktualizuj jeho kopii v `.github/workflows/backup.yml` v datovém repozitáři.

## Plánovač v Cloudflare

[Worker](cloudflare/worker.mjs) každých 15 minut zavolá odpovídající GitHub workflow podle českého místního času. Scraper stále uplatňuje své rozestupy mezi běhy. Crony GitHub Actions slouží jako záloha.

1. Vytvoř [fine-grained token na GitHubu](https://github.com/settings/personal-access-tokens/new) pro účet `kuchejak`. Vyber jen `brno-reality-scraper` a `brno-reality-data` a nastav oprávnění **Actions → Read and write**.
2. Přihlas se do potřebného účtu Cloudflare přes `npx wrangler login`. V adresáři `cloudflare/` nasaď Worker příkazem `npx wrangler deploy`. Příkazem `npx wrangler secret put GITHUB_DISPATCH_TOKEN` vlož GitHub token do Workeru.
3. Ověř v **Workers & Pages**, že Worker má Cron Trigger `*/15 * * * *`. V protokolu Workeru hledej úspěšný dispatch a v GitHub Actions běh s událostí `workflow_dispatch`.

[Cloudflare Cron Triggers](https://developers.cloudflare.com/workers/configuration/cron-triggers/) · [Oprávnění pro GitHub workflow dispatch](https://docs.github.com/en/rest/actions/workflows#create-a-workflow-dispatch-event)

## Lokální ověření

Použij Python 3.12. Testy parserů a ukládání běží bez přístupu k portálům.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
python -m pytest -q
```
