# staffy-shirt

## Printful product sync

The GitHub Actions workflow syncs Printful store products daily and can also be
run manually from the Actions tab. Add a repository Actions secret named
`PRINTFUL_API` containing a Printful private token with read access to sync
products. The workflow saves the product list to `data/products.json` and
commits changes to the branch where it runs.

Hugo templates and shortcodes can read the list through `.Site.Data.products`
to render products on Markdown pages.