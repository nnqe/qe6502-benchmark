# Publish the benchmark documentation with GitHub Pages

The website is built from the root `README.md`,
`qe6502-benchmark_test_methodology.md`, interrupt adapter notes and the original
`results/` files. Edit these source documents to update tables; do not edit the
generated `_site/` directory. Website-specific introductory text is in
`site/index.md`, presentation in `site/style.css`, and page selection in
`site/build.py`.

## Enable publication

1. Commit and push the README, `.gitignore`, `site/` and
   `.github/workflows/pages.yml` changes to this repository.
2. In **Settings → Pages → Build and deployment → Source**, select
   **GitHub Actions** (not “Deploy from a branch”).
3. In **Actions**, select **Build and deploy benchmark documentation** and
   **Run workflow** on `main` if the initial push ran before Pages was enabled.
4. Check that the build and deploy jobs succeed. The deploy job reports the
   published URL, normally `https://nnqe.github.io/qe6502-benchmark/`.
5. Set **About → Website** on the repository to the published URL.

Main-branch pushes rebuild and publish the site. Pull requests build and
validate the site without deploying. The workflow does not compile or execute
CPU benchmarks. A successful website build means the documentation and local
links are valid; it does not validate benchmark conclusions.

The Actions build gets the canonical site URL from `actions/configure-pages`,
including a configured custom domain. If the domain changes, update the public
website links in `README.md` too. Keep GitHub's default Pages domain unless you
have configured and verified a custom domain.

## Local preview

Use Python 3.10 or later (CI uses Python 3.12):

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r site/requirements.txt
python site/build.py
python -m http.server 8000 --directory _site
```

Open `http://localhost:8000/`. For a custom production domain, build with:

```sh
python site/build.py --base-url https://your-benchmark-domain.example/
```

The builder checks generated local links and fragments, one top-level heading
per page, duplicate IDs and sitemap destinations. It fails if the README
headings used to select result sections disappear. When restructuring the
report, update the selection headings in `site/build.py`.

## Search discovery after deployment

- Add a Google Search Console **URL-prefix property** for the complete published
  site URL, including `/qe6502-benchmark/` for the default project URL.
- Verify ownership using Google's HTML verification file: place the exact file
  Google supplies in `site/verification/`, commit it and redeploy. The builder
  copies `google*.html` verification files to the website root. Do not edit the
  file's contents. Keep it published after verification.
- Submit `https://nnqe.github.io/qe6502-benchmark/sitemap.xml`, or the equivalent
  URL on your custom domain, and inspect/request indexing for the main pages.
- Link to the website from the main `qe6502` project and relevant public project
  documentation. Use stable result releases when sharing findings.

All report tables are in static HTML, without requiring JavaScript. Each page
has a title, description and canonical URL. Sitemap dates are intentionally
omitted: a website rebuild is not a new benchmark measurement.

A project repository cannot set the origin-wide `robots.txt` for
`nnqe.github.io` by adding one under `/qe6502-benchmark/`. This site does not
need such a file to be crawlable. Search indexing and AI citations are not
guaranteed by publishing or by submitting a sitemap.

## Provenance and maintenance

The footer links to the build's repository commit. Raw results are copied
unchanged and listed on `results.html`; README source-file links point to the
same repository snapshot where applicable. Keep actual run dates, core and
corpus versions, build flags and adapter limitations with future result sets.
Do not treat the website source commit as the date the tests were run.

The original report's AI-generated authorship disclosure is retained. The
website adds navigation and metadata without asserting human review or
changing benchmark measurements.
