# staffy-shirt

## Printful product sync

The GitHub Actions workflow syncs Printful store products daily and can also be
run manually from the Actions tab. Add a repository Actions secret named
`PRINTFUL_API` containing a Printful private token with read access to sync
products. The workflow saves the product list to `data/products.json` and
commits changes to the branch where it runs.

Run the same sync locally with:

```sh
python3 scripts/sync_printful_products.py
```

The script reads `PRINTFUL_API` from the process environment first, then from
the repository's ignored `.env` file.

Hugo templates and shortcodes can read the list through `.Site.Data.products`
to render products on Markdown pages.