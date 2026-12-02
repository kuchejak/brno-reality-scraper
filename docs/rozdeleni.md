# Repozitáře a jejich přístupy

Veřejný [brno-reality-scraper](https://github.com/kuchejak/brno-reality-scraper) obsahuje kód, testy a GitHub Actions, které sbírají a zpracovávají inzeráty. Soukromý [brno-reality-data](https://github.com/kuchejak/brno-reality-data) drží data, protokoly běhů, reporty a zálohy.

Workflow v repozitáři s kódem naklonuje větev `main` datového repozitáře do `store/` a použije ji pro čtení a zápis. Veřejná část SSH klíče je v soukromém repozitáři jako deploy key s právem zápisu. Soukromá část je v repozitáři s kódem uložená v Actions secretu `DATA_REPO_KEY`. Workflow **Verify data repository access** ověřuje čtení i zápis nanečisto.

Týdenní záloha běží v soukromém repozitáři, aby se i vydání obsahující archiv vytvořilo jako soukromé. Při změně `deploy/backup.yml` aktualizuj nasazenou kopii v jeho `.github/workflows/`.

Cloudflare Worker používá samostatný GitHub token s oprávněním spouštět Actions. Postup je v [README](../README.md#plánovač-v-cloudflare).
