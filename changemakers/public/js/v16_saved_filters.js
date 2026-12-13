// Frappe 16: saved list filters that came from version 15 (14-Dec-2026).
// Version 15 saved an "in" / "not in" filter with an empty value at the end of the list,
// e.g. ["Yes", "Yes - Partially", null]. Version 16.65 shows a red message for it
// ('"" is not a valid settlement selection status') every time the list opens.
// Here the empty values are dropped when a user's saved settings are read. The list result
// does not change. When the list saves the settings again, the cleaned filter is what is kept.
// To switch off: remove this file's line from app_include_js in hooks.py.
(function () {
	if (window.__cm_saved_filters) return;
	window.__cm_saved_filters = 1;

	function clean_filters(filters) {
		if (!Array.isArray(filters)) return;
		filters.forEach(function (f) {
			if (!Array.isArray(f)) return;
			for (var i = 0; i < f.length; i++) {
				if (Array.isArray(f[i])) {
					f[i] = f[i].filter(function (v) {
						return v !== null && v !== undefined;
					});
				}
			}
		});
	}

	function clean(settings) {
		try {
			if (!settings || typeof settings !== "object") return;
			if (Array.isArray(settings.filters)) clean_filters(settings.filters);
			// one block per view: List, Report, Kanban, ...
			Object.keys(settings).forEach(function (view) {
				var s = settings[view];
				if (s && typeof s === "object" && Array.isArray(s.filters)) clean_filters(s.filters);
			});
		} catch (e) {
			// never stop the page for this
		}
	}

	function start() {
		if (!window.frappe || !frappe.get_user_settings || frappe.get_user_settings.__cm) return;
		var original = frappe.get_user_settings;
		var wrapped = function (doctype, key) {
			try {
				clean((frappe.model.user_settings || {})[doctype]);
			} catch (e) {}
			return original.apply(this, arguments);
		};
		wrapped.__cm = 1;
		frappe.get_user_settings = wrapped;
	}

	start();
	if (window.$) {
		$(document).on("app_ready", start);
		$(function () {
			setTimeout(start, 300);
		});
	}
})();
