# Rack Kufi

A heavy square Kufi for Arabic, with a Latin of the same build. Free for any use under the SIL Open Font License.

![Rack Kufi in Arabic and Latin](docs/specimen.png)

Every stroke is two cells of one grid and every gap is two cells, the way servers sit in a rack. Square Kufi is the old lettering of brick walls, so the idea is not new; what is new here is that it works as a font you type with. Letters join in all four forms, and corners are rounded where a stroke bends.

**[Try it in your browser](https://arabyhost.com/en/tools/kufi-text/)** or download the [latest release](https://github.com/arabyhost/rack-kufi/releases/latest).

## Inside

- Arabic letters with their joined forms, lam-alef, tatweel, and the extra letters پ چ ژ ڤ ک گ
- Vowel marks, shadda and superscript alef, placed by the font
- Western and Eastern Arabic digits, Arabic comma, semicolon and question mark
- Latin for Western Europe (Latin-1 and Windows 1252), fractions and superscripts
- Kerning for the Latin

## Using it

It is a headline face: logos, titles, posters, dashboards with large numbers. Below about 20 pixels use another font for the text.

On a web page:

```css
@font-face {
  font-family: "Rack Kufi";
  src: url("RackKufi-Regular.woff2") format("woff2");
  font-display: swap;
}
h1 { font-family: "Rack Kufi", sans-serif; letter-spacing: 0; }
```

Keep `letter-spacing` at 0 for Arabic: any other value pulls the joined letters apart.

## Building

The letters are plain text files in `src/`, so a change to a letter is a change to a line of text.

```bash
pip install fonttools brotli uharfbuzz
python3 src/build.py            # writes fonts/RackKufi-Regular.ttf and .woff2
python3 tests/check.py fonts/RackKufi-Regular.ttf
```

## Licence

SIL Open Font License 1.1, see [OFL.txt](OFL.txt). You may use it in anything, sell what you make with it, and change it.

Made by [ArabyHost](https://arabyhost.com/en/), web hosting and domains for Egypt and the Arab world. A letter is missing or looks wrong? Open an issue or write to support@arabyhost.com.
