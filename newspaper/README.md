# The Vishal Times

The profile README is generated. Do not edit `../README.md` or `img/` by hand.

| To change | Edit |
| --- | --- |
| Text, links, numbers, projects, socials | `content.py` |
| Layout of a section | `build.py` |
| Charts in "Impact of work done by Vishal" | `figures.py` |
| Portrait and its labels' positions | `portrait.py` |
| Colours, fonts, shared styles | `engine.py` |
| Project logos and cards, badges | `assets/` (`.webp`) |
| Masthead font (Old London, by Dieter Steffmann) | `assets/OldLondon.ttf` |

Then, from the repository root:

```sh
python3 newspaper/build.py          # needs network and Google Chrome
```

`.github/workflows/live-stats.yml` runs `build.py --live` every 6 hours to redraw
the footer profile views and the contributions graph, and commits the result. Pull before you edit.
