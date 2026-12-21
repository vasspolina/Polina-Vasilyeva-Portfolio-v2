# Polina Vasilyeva, portfolio

Static site. Open `index.html` through any web server, or push the folder to GitHub Pages / Netlify as is.

- `content.json`: every project (name, tags, year, description, slides and captions), pulled from the current portfolio.
- `build.py`: writes all pages and copies the images. Rebuild after editing `content.json`:

      python3 build.py --src path/to/Polina-Vasilyeva-Portfolio

  `PICK` in build.py sets which slide is each project's card image; `HERO` and `SELECTED` set the home page.
- `css/site.css`, `js/site.js`: styles and behaviour (Work menu, hero slideshow, filters, click-through deck).
