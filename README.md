# Els diners de casa

Pàgina per repartir el sou entre comptes, prorratejar les despeses anuals, seguir els préstecs de familiars i veure el total estalviat.

- `index.html`: tota la pàgina (HTML, CSS i JavaScript, sense dependències).
- `manifest.webmanifest` i `icons/`: nom i icona quan es desa la pàgina a la pantalla d'inici del mòbil. Les icones es generen amb `python3 eines/icona.py icons` (el cercle verd del favicon) i es serveixen sense contrasenya.
- `server.py`: servidor petit en Python, només amb la biblioteca estàndard. Serveix la pàgina, demana usuari i contrasenya (HTTP Basic Auth) i desa l'estat a `$DATA_DIR/state.json`.

## Provar-la en local

```console
$ APP_USER=prova APP_PASSWORD=prova DATA_DIR=./dades PORT=18080 python3 server.py
```

I obrir `http://localhost:18080` (usuari `prova`, contrasenya `prova`). La carpeta `dades/` no entra al repositori.

## Usuari i contrasenya

No es creen des de la pàgina: el servidor els llegeix de les variables `APP_USER` i `APP_PASSWORD` quan arrenca (si en falta alguna, no arrenca). Per canviar-los, canvia les variables i reinicia el servidor.

- Hi ha un sol usuari: qui hi entri veu i edita les mateixes dades.
- No escriguis la contrasenya en un fitxer que pugi al repositori: passa-la amb un fitxer `.env` (com a sota), un Secret de Kubernetes o similar.
- La contrasenya viatja en cada petició (HTTP Basic Auth): si la pàgina és accessible fora de casa, posa-la darrere d'HTTPS.

## Amb Docker Compose

```console
$ cp .env.example .env      # i posa-hi l'usuari i la contrasenya
$ docker compose up -d
```

I obrir `http://localhost:8080`. Les dades es desen al volum `dades`. Per canviar l'usuari o la contrasenya: edita `.env` i fes `docker compose up -d` un altre cop.

## Variables

| Variable | Per defecte | Què és |
|---|---|---|
| `APP_USER`, `APP_PASSWORD` | (cal posar-les) | Usuari i contrasenya de la pàgina |
| `DATA_DIR` | `/data` | On es desa `state.json` |
| `PORT` | `8080` | Port on escolta |
| `UPDATE_CHECK` | `1` | Amb `0`, no mira mai si hi ha una versió nova |
| `UPDATE_REPO` | `gerardag/diners` | Repositori de GitHub on mira les versions noves |

## Avís de versió nova

La imatge porta la seva versió (`APP_VERSION`, la posa l'Action en construir-la). El servidor mira a GitHub, com a molt cada 6 hores, quina és l'última release, i la pàgina mostra la versió a baix de tot i un avís a dalt quan n'hi ha una de més nova, amb l'enllaç a les notes. L'avís es pot amagar fins que surti la següent. En local (versió `dev`) no mira res.

## Treure una versió

1. Canvis a `main`.
2. Etiqueta i pujar-la:
   ```console
   $ git tag v0.2.0 && git push origin v0.2.0
   ```
3. La GitHub Action [`release.yml`](.github/workflows/release.yml) construeix la imatge, la publica a `ghcr.io/gerardag/diners:0.2.0` i crea la release a GitHub amb els missatges dels commits des de la versió anterior com a notes.

## On corre

Al clúster de casa, només accessible des de la xarxa de casa. El desplegament és en un altre repositori (privat): per posar una versió nova en marxa, s'hi canvia l'etiqueta de la imatge i s'aplica. Les dades del servidor entren a la còpia de seguretat diària.
