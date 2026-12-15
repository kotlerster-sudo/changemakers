// Frappe 16: saved list filters that came from version 15 (14-Dec-2026).
// Version 15 saved an "in" / "not in" filter with an empty value at the end of the list,
// e.g. ["Yes", "Yes - Partially", null]. Version 16.65 shows a red message for it
// ('"" is not a valid settlement selection status') every time the list opens.
// Here the empty values are dropped when a user's saved settings are read. The list result
// does not change. When the list saves the settings again, the cleaned filter is what is kept.
// 15-Dec-2026: saved chart filters are cleaned the same way (see below).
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

	// 15-Dec-2026: the same empty value in saved CHART filters.
	// (a) a user's own chart settings (Dashboard Settings > chart_config), read by workspace
	//     pages and dashboards through frappe.dashboard_utils.get_dashboard_settings;
	// (b) the filter saved on the chart itself, read through get_all_filters.
	// Both are cleaned as they are read. Nothing is written back by this code.
	function clean_chart_config(settings) {
		try {
			if (!settings || !settings.chart_config) return settings;
			var config = JSON.parse(settings.chart_config);
			if (!config || typeof config !== "object") return settings;
			Object.keys(config).forEach(function (chart) {
				var c = config[chart];
				if (!c || typeof c !== "object" || !c.filters) return;
				if (typeof c.filters === "string") {
					try {
						var parsed = JSON.parse(c.filters);
						if (Array.isArray(parsed)) {
							clean_filters(parsed);
							c.filters = JSON.stringify(parsed);
						}
					} catch (e) {}
				} else {
					clean_filters(c.filters);
				}
			});
			settings.chart_config = JSON.stringify(config);
		} catch (e) {
			// never stop the page for this
		}
		return settings;
	}

	function start_charts() {
		var du = window.frappe && frappe.dashboard_utils;
		if (!du) return;
		if (du.get_dashboard_settings && !du.get_dashboard_settings.__cm) {
			var original_settings = du.get_dashboard_settings;
			var wrapped_settings = function () {
				var result = original_settings.apply(this, arguments);
				return result && result.then ? result.then(clean_chart_config) : result;
			};
			wrapped_settings.__cm = 1;
			du.get_dashboard_settings = wrapped_settings;
		}
		if (du.get_all_filters && !du.get_all_filters.__cm) {
			var original_all = du.get_all_filters;
			var wrapped_all = function () {
				var filters = original_all.apply(this, arguments);
				try {
					clean_filters(filters);
				} catch (e) {}
				return filters;
			};
			wrapped_all.__cm = 1;
			du.get_all_filters = wrapped_all;
		}
	}

	var start_lists = start;
	start = function () {
		start_lists();
		start_charts();
	};

	start();
	if (window.$) {
		$(document).on("app_ready", start);
		$(function () {
			setTimeout(start, 300);
		});
	}
})();
