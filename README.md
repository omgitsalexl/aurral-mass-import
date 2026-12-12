# Aurral Mass Import
I'm sure I am not the only one who has become tired of manually approving imports in Aurral due to a slight mismatch in the Artist name or something similar. Especially so with some one-off LoFi or Trip-hop songs and artists.

Enter Aurral Mass Import. Something you probably should definitely not use. Will it hurt your computer? No. Leak credentials? I really hope not. But it's probably just ***really really*** bad practice to import every blocked job without looking at it first.

Use at your own risk, I am hardly responsible for cluttered libraries after using this script.

# Requirements
* Python (*Written in 3.15, but should work in others*)
* UV

# Usage
```bash
export SERVER="https://music.myserver.com"
export KEY="super-secure-key"
# .env FILES ALSO SUPPORTED
uv sync
uv run aurral-mass-import
```

# LICENSE
Released under the WTFPL+ license. See the LICENSE file.