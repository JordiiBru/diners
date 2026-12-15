# diners

App "Els diners de casa". Mira el README per a l'estructura i com treure versions.

## Com treballar-hi

- Tot en català: textos de la pàgina, commits (a `main`, sense co-autor) i respostes.
- Cada canvi d'interfície es prova primer en local (`server.py` al port 18080 amb `prova`/`prova` i dades d'exemple en una carpeta temporal) i es dona l'adreça per mirar-ho. Res es desplega sense l'OK de l'usuari ("amunt").
- No hi ha navegador per fer captures: digues que no ho has pogut veure.
- Les dades reals (el `state.json` del servidor) són financeres: no les llegeixis si no cal.

## Preferències de l'usuari

- Imports sense espai: `300€`, no `300 €` (funció `eur`).
- Al mòbil, res de files de camps en línia: llistes, i cada element s'edita en una finestra amb etiquetes (com subscripcions, despeses anuals i altres despeses).
- Tipografia: només Inter, amb una escala on cada mida té un rol (comentari al principi de l'estil). Mode fosc en grisos neutres, no blavosos.
- Textos en prosa millor que taules quan n'hi ha poc.
- "Préstecs de familiars" (no "retorns"), "aportacions puntuals".
- Totes les dades es guarden en un sol JSON; `norm()` ha d'acceptar dades antigues sense perdre res.

## Desplegar

1. Etiqueta `vX.Y.Z` i push: l'Action publica `ghcr.io/gerardag/diners:X.Y.Z` (privada).
2. Posar la versió nova en marxa es fa des del repositori d'infraestructura (sessió `homelab`), que aquesta sessió no toca: demana a l'usuari que hi canviï l'etiqueta de la imatge i ho apliqui.
