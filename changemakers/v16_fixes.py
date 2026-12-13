"""Small corrections for Frappe version 16, applied from our app.

1. Sort text and table names with two spaces (13-Dec-2026)
   Frappe 16.65 `frappe.database.query.Engine._validate_order_by` splits each sort
   declaration into words and joins them back with ONE space. A table name that has
   two spaces in a row, such as `tabStreet List  - WRP`, loses a space, and the
   street picker (search_link / validate_link) and the list sort fail with
   "DocType Street List - WRP not found".

   The correction below wraps that function. A sort text WITHOUT such a name goes to
   the Frappe function untouched. Only a sort text that has a backtick name with two
   or more spaces in a row is handled here, taking the direction (asc / desc) from the
   end of the declaration without re-joining the words.

   To remove: delete the `before_request` and `before_job` lines for this module in
   hooks.py (or delete this file with them). Remove it once Frappe corrects the function.
"""

import re

import frappe

_DOUBLE_SPACE_IN_BACKTICKS = re.compile(r"`[^`]*\s{2,}[^`]*`")
_DIRECTIONS = {"asc", "desc"}
_MARK = "_changemakers_two_space_fix"


def _patched_validate_order_by(original):
	def _validate_order_by(self, order_by):
		if not isinstance(order_by, str) or not _DOUBLE_SPACE_IN_BACKTICKS.search(order_by):
			return original(self, order_by)
		if not hasattr(self, "_validate_and_parse_field_for_clause"):
			return original(self, order_by)

		from pypika import Order

		compat = bool(getattr(self, "db_query_compat", False))
		parsed_order_fields = []
		for declaration in order_by.split(","):
			_order_by = declaration.strip()
			if not _order_by:
				continue
			direction = None
			field_name = _order_by
			parts = _order_by.rsplit(None, 1)
			if len(parts) == 2 and parts[1].lower() in _DIRECTIONS:
				field_name = parts[0].rstrip()
				direction = parts[1].lower()

			if compat:
				order_direction = Order.desc if direction == "desc" else Order.asc
			else:
				order_direction = Order.asc if direction == "asc" else Order.desc

			parsed_field = self._validate_and_parse_field_for_clause(field_name, "Order By")
			parsed_order_fields.append((parsed_field, order_direction))
		return parsed_order_fields

	setattr(_validate_order_by, _MARK, True)
	return _validate_order_by


def apply():
	"""Put the correction in place once per process. Never raises."""
	try:
		from frappe.database import query

		engine = getattr(query, "Engine", None)
		current = getattr(engine, "_validate_order_by", None)
		if engine is None or current is None or getattr(current, _MARK, False):
			return
		engine._validate_order_by = _patched_validate_order_by(current)
	except Exception:
		# Frappe 15 has no such function; any other surprise must not stop a request.
		pass


def before_request(*args, **kwargs):
	apply()


def before_job(*args, **kwargs):
	apply()


apply()
