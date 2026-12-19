# How this is maintained

Two repositories, one plain text file in each. No scheduled jobs, no tokens.

| Repository | Edit this | Then run |
| --- | --- | --- |
| `khavishauckaloo` (this one) | `links.ini` | `python3 scripts/update_readme.py` |
| `khavishauckaloo.github.io` | `links.ini` | `python3 build.py && cp -r out/. .` |

Commit and push afterwards. That is the whole system.

The exact commands, ready to copy, are in [UPDATE.txt](UPDATE.txt).

## Adding a project to the website

No commit to the website repository is needed.

**1. Make the repository public.**

**2. Give it the GitHub topic `portfolio`.**
Repository home page → the gear beside *About* → *Topics*. This is what the
Projects page looks for; without it the project never appears.

**3. Add an icon at `.github/icon.png`.**
A square PNG, 512×512. It shows at 40px on the projects grid and 56px on the
project page, so keep the artwork simple.

```bash
gh api -X PUT repos/khavishauckaloo/REPO/contents/.github/icon.png -f message="Add repo icon" -f content="$(base64 -w0 path/to/icon.png)"
```

Paste that as a **single line**. Multi-line pastes with trailing backslashes can
strand zsh at a continuation prompt with no output at all.

**4. Optional — `.github/screenshot.png`.**
Same command, different filename. It appears as a figure on the project page.
If the file is absent the figure hides itself, so there is nothing to clean up.

The Projects page reads the GitHub API in the browser, so the card appears on
the next page load.

## Giving a project its own page

Steps 1–4 produce a **card linking to GitHub**. A project with a full page,
write-up and tech chips is curated by hand: add an entry to `PROJECTS` in
`build.py`, rebuild, push.

## What is generated

In this README, anything between a pair of markers is written by
`scripts/update_readme.py` from `links.ini`:

`SOCIAL` · `LATEST_REPO` · `REPOS` · `MUSIC`

Edit those by hand and the next run overwrites them. Change `links.ini` instead.

On the website, every `.html` file is build output from `build.py`. Same rule:
edit `build.py` or `links.ini`, never the HTML.

## Icon fallback order

Each project icon resolves in this order, so a missing file never breaks a page:

1. `.github/icon.png` in the project's own repository
2. `assets/shots/<name>.png` in the website repository
3. the built-in line glyph

## License

I've released the **code** here under the [MIT License](LICENSE): `scripts/`
and anything generated from `links.ini`. Use it, change it, build on it. Just
keep the `LICENSE` file in any copy, and I'd love a link back if you do.

It does **not** cover my personal content, which I'm not licensing for reuse:
the GIFs in `assets/` (several have my name rendered into them), my written
words, and my name and likeness. If you reuse this, generate your own GIFs with
`scripts/make_gifs.py` and put your own words in `links.ini`.
