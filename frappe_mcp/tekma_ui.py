"""Read-only MCP App resource. All data calls use the existing guarded tool registry."""
from pathlib import Path

import frappe

from frappe_mcp.guards import ToolError, check_doctype

URI = 'ui://tekma/sales-order.html'
MIME = 'text/html;profile=mcp-app'
TOOL = 'tekma_sales_dashboard'


def allowed():
    try:
        check_doctype('Sales Order')
        return True
    except ToolError:
        return False


def launch():
    check_doctype('Sales Order')
    return {'message': 'Open Tekma Sales Order dashboard.'}


def resource():
    return {'uri': URI, 'name': 'Tekma Sales Order', 'mimeType': MIME}


def read_resource():
    check_doctype('Sales Order')
    # Keep the same entrypoint and URI to isolate rendering from dashboard logic.
    filename = 'tekma_connected.html' if frappe.conf.get('tekma_mcp_ui_minimal', True) else 'tekma_sales.html'
    return {'uri': URI, 'mimeType': MIME, 'text': Path(__file__).with_name('public').joinpath(filename).read_text(encoding='utf-8'), '_meta': {'ui': {'csp': {'connectDomains': [], 'resourceDomains': []}}}}


def tool_meta():
    return {'ui': {'resourceUri': URI, 'visibility': ['model', 'app']}, 'openai/ui': {'entrypoints': [{'type': 'global'}, {'type': 'thread'}]}}


def sales_person_orders(*, sales_person, filters):
    """Resolve permitted parent IDs through the existing guarded child aggregate."""
    from frappe_mcp.tools import aggregate

    if not sales_person or not isinstance(filters, list):
        raise ToolError('Sales person and filter list required')
    result = aggregate(
        doctype='Sales Order', child='sales_team', group_by='parent.name',
        metrics=[{'function': 'count', 'field': 'name'}],
        filters=[*filters, ['Sales Team', 'sales_person', '=', sales_person]],
        limit=500,
    )
    return {'names': [r['name'] for r in result['rows']], 'truncated': len(result['rows']) >= result['limit']}
