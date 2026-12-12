# GitHub Pages deployment

1. Merge this PR into main.
2. Repository Settings → Pages → Build and deployment → Deploy from a branch.
3. Select main and /docs, Save.
4. Check the deployment status and the site URL shown by GitHub.
5. Expected project site: https://chenyaqiang1123.github.io/esi-evolution/ ; Chinese page: zh-CN.html.

No build service, external script, tracking, or credentials are required. Both language pages are plain HTML/CSS. The research links point to the archived v0.2.1 source and Paper 001 working manuscript on main, so the site does not imply that the manuscript has been accepted or published. After manuscript approval, replace the review link with the published version and its independent DOI.

Local preview: from repository root, run python3 -m http.server 8000 --directory docs, then open http://localhost:8000/ . The website source is not yet deployed or live merely because this PR exists.

Official guide: https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

