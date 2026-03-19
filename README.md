# Snake

Snake is a compact grid-based reference game built with the Mini Arcade game
scaffold plus the core grid helpers.

## Controls

- `WASD` or arrow keys: move
- `Esc`: pause
- `Enter` or `Space`: restart after game over

## Notes

- Uses the standard `menu -> play -> pause` scaffold flow
- Uses `GridLayout` for board rendering
- Uses `CadenceSystem` for fixed-step snake movement
- Uses `GridCellSpawnSystem` for food spawning into free cells
