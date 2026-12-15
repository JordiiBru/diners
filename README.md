# Els diners de casa

Pàgina per repartir el sou entre comptes, prorratejar les despeses anuals, seguir els préstecs de familiars i veure el total estalviat.

- `index.html`: tota la pàgina (HTML, CSS i JavaScript, sense dependències).
- `server.py`: servidor petit en Python, només amb la biblioteca estàndard. Serveix la pàgina, demana usuari i contrasenya (HTTP Basic Auth) i desa l'estat a `$DATA_DIR/state.json`.

## Provar-la en local

```console
$ APP_USER=prova APP_PASSWORD=prova DATA_DIR=./dades PORT=18080 python3 server.py
```

I obrir `http://localhost:18080` (usuari `prova`, contrasenya `prova`). La carpeta `dades/` no entra al repositori.

## Variables

| Variable | Per defecte | Què és |
|---|---|---|
| `APP_USER`, `APP_PASSWORD` | (cal posar-les) | Usuari i contrasenya de la pàgina |
| `DATA_DIR` | `/data` | On es desa `state.json` |
| `PORT` | `8080` | Port on escolta |

## Treure una versió

1. Canvis a `main`.
2. Etiqueta i pujar-la:
   ```console
   $ git tag v0.2.0 && git push origin v0.2.0
   ```
3. La GitHub Action [`release.yml`](.github/workflows/release.yml) construeix la imatge i la publica a `ghcr.io/gerardag/diners:0.2.0`.

## On corre

Al clúster de casa, només accessible des de la xarxa de casa. El desplegament és en un altre repositori (privat): per posar una versió nova en marxa, s'hi canvia l'etiqueta de la imatge i s'aplica. Les dades del servidor entren a la còpia de seguretat diària.
