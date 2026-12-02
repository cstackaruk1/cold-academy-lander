# Cold Academy landing page

A single static page: `index.html`, `favicon.svg`, icons and the photos in `img/`.
No build step on Cloudflare; it serves the files as they are.

## How changes flow

1. **Edit** the design on the Claude canvas "Cold Academy Site" (artboard *Shopfront — full page*).
   The canvas is the source of truth for copy and layout.
2. **Stage.** Ask Claude to "stage it". Claude rebuilds from the canvas with
   `NOINDEX=1 python3 tools/build.py <canvas file>` and pushes to the **`staging`** branch.
   Cloudflare Pages gives that branch its own preview address (hidden from search).
3. **Publish.** Ask Claude to "publish". Claude merges `staging` into **`main`**, rebuilds
   without `NOINDEX`, and pushes. Cloudflare deploys `main` to coldacademy.com in a minute or two.

## Notes

- `main` = live site. `staging` = preview only. Never edit `index.html` by hand; edit the canvas.
- New photos added on the canvas need saving into `img/` and adding to `IMG` in `tools/build.py`.
