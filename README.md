# crenyaMCP for Frappe and ERPNext (frappe_mcp)

Version 0.13.0 · Frappe v15 and v16 · MIT

An [MCP](https://modelcontextprotocol.io) server for Frappe and ERPNext. Each person signs in with their own ERPNext login and works as themselves, so roles, user permissions and field permissions apply exactly as in the desk. The site's administrator decides what is allowed in **MCP Settings**.

Use it with the [crenyaMCP app](https://mcp.crenya.com/) (Mac, Windows, Linux, iPhone, Android) or any MCP client.

- **Every app, including your own:** a map of each installed app from the site itself, guides for Frappe's apps, and hooks for developers to add tools.
- **Read:** search, counts, totals by period and by line item, ERPNext reports, and business summaries.
- **Write (off by default):** drafts, submit, cancel, amend and form actions, with Drafts Only mode, amount limits, blocked DocTypes and an audit log.
- **Administration (off by default):** chosen roles can manage users, permissions, customisation and settings.

## Install

```bash
bench get-app https://github.com/crenya/frappe_mcp
bench --site <site> install-app frappe_mcp
```

On Frappe Cloud, add the app from this repository to your bench, deploy, then install it on the site.

The MCP endpoint is `https://<your-site>/api/method/frappe_mcp.api.mcp`, with OAuth sign-in.

## Documentation

Setup, MCP Settings, clients, security and troubleshooting: **https://mcp.crenya.com/docs/**

Privacy: https://mcp.crenya.com/privacy/ · Support: info@crenya.com

## License

MIT

## Tekma Sales Order MCP App (experimental)

This fork adds a read-only MCP UI resource and `tekma_sales_dashboard` launch tool.
Deploy on a staging bench first: replace/update the existing app checkout, run
`bench --site SITE migrate`, `bench build --app frappe_mcp`, and `bench restart`.
Keep the existing MCP endpoint, OAuth configuration and MCP Settings. Reconnect or
refresh tools in ChatGPT. A compatible host may expose the global/thread entrypoint;
otherwise invoke the launch tool once. No new OAuth scopes or write permission are needed.

The entrypoint currently defaults to a minimal diagnostic UI: **Tekma Connected**.
It uses the same resource URI, MIME type, CSP and permissions as the dashboard,
but makes no ERPNext data calls and loads no external assets. The heading confirms
HTML rendering; the status below it separately reports the MCP host handshake.
If ChatGPT still shows “Plugins unavailable”, check whether the server receives
`resources/read` and inspect its response before debugging dashboard queries.
Refresh/reconnect the ChatGPT plugin after deployment to avoid cached UI resources.
To restore the full dashboard, run `bench --site SITE set-config tekma_mcp_ui_minimal false --parse`
and restart the bench. Set it to `true --parse` to repeat the diagnostic.

Select one company (base currency), dates, include/exclude customers and optionally a
sales person. Apply/Refresh calls existing guarded MCP tools directly. Sales person
filter resolves parent orders through the existing child aggregate, and fails closed
when the configured row cap is reached; narrow the period. CSV exports the current
page only and requires host download support. Customer/master options are limited by
permissions and a 100-page safety cap. Existing masking remains in effect.

Validation: Python compilation and JavaScript syntax checks only. A running Frappe
site and compatible MCP host are required to verify OAuth, resource rendering,
entrypoint metadata, child aggregation, masked identifiers and download behavior.
Test with a restricted account before production; existing write tools are unchanged.
