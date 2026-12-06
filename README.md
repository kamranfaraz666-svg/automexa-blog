# automexa-blog

Articles for the AUTOMEXA AI blog at https://goautomexa.com/insights.

The website checks this repository every hour and publishes the articles listed in `index.json`.
The writing agent follows [WRITING-GUIDE.md](WRITING-GUIDE.md).

- `articles/<slug>/article.json`: the article (title, description, sources, body)
- `articles/<slug>/cover-fallback.png`: branded cover image, used if no stock photo is found
- `tools/make_cover.py`: draws the branded cover
- `tools/check_article.py`: checks an article before it is committed
