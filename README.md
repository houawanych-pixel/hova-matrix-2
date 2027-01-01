# Hova Matrix 2

The Hova Matrix Tower, a 3D walk-through (`tower/`, built from the hova-matrix-tower repo), and Homelancer Tabletop, the board game and the solo campaign. Live at https://houawanych-pixel.github.io/hova-matrix-2/

One of the Hova Matrix sites. Each GitHub Pages site may hold about 1 GB, so the games are spread over them: hova-matrix, hova-matrix-2, hova-matrix-3, hova-matrix-4. gametapgo.com is the front door: its list opens the games from here.

- Add a game: put it in its own folder, give it a card in `index.html`, then add it to `GAMES` in the gametapgo repo.
- Keep the folder of a site under about 900 MB (`du -sh --exclude=.git .`).
- `aurora/`: the shared helper, the same file on every Matrix site (v2.0 here, the newest). Her brain only answers sites on its list, and houawanych-pixel.github.io is on it. Do not give this site its own domain without adding that to the list.
- GitHub Pages serves the `main` branch. No build step.
