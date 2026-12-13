// Frappe 16: keep users inside the MIS menu (13-Dec-2026).
// The opening page of version 16 (/desk, reached by the logo or the home button) shows only a
// "Framework" icon because our app has no icon there. Users have no work on that page, so from
// there we send each user to the landing page: My Cockpit, or Chennai Janadhikara for the
// Foundation team; a user without that page gets the first page of their own MIS menu.
// A System Manager who needs that page opens /desk#apps.
// To switch off: remove this file's line from app_include_js in hooks.py.
(function () {
	if (window.__cm_stay_in_mis) return;
	window.__cm_stay_in_mis = 1;

	function first_mis_page() {
		var boot = frappe.boot || {};
		var sidebars = boot.module_sidebars;
		if (!sidebars || !frappe.router || !frappe.router.slug) return null; // not version 16
		// Our main menu first. The "home" menu Frappe works out can be the Framework one (Build)
		// for users with few forms (seen for HR, RCC, creche coordinator, viewer, guest on 13-Dec).
		var sb = sidebars["Frappe Changemakers"] || sidebars[boot.home_shell];
		if (!sb || !sb.items) return null;
		// Pages of the menu, with the pages kept inside the open/close groups.
		var pages = [];
		var seen = {};
		function take(i) {
			if (i && i.type === "Link" && i.link_type === "Workspace" && i.link_to && !i.hidden && !seen[i.link_to]) {
				seen[i.link_to] = 1;
				pages.push(i);
			}
		}
		sb.items.forEach(function (i) {
			take(i);
			(i.nested_items || []).forEach(take);
		});
		// Landing page: Foundation team -> Chennai Janadhikara; all other users -> My Cockpit.
		// A user who does not have that page in the menu gets the first page of the menu.
		var user = ((frappe.session && frappe.session.user) || "").toLowerCase();
		var wanted = /@azimpremjifoundation\.org$/.test(user) ? "Chennai Janadhikara" : "My Cockpit";
		var item = pages.filter(function (i) { return i.link_to === wanted; })[0] || pages[0];
		if (!item) return null;
		return [frappe.router.slug(sb.module || sb.name), frappe.router.slug(item.link_to)];
	}

	function on_opening_page() {
		var path = location.pathname.replace(/\/+$/, "");
		return path === "/desk" || path === "/desk/desktop";
	}

	function check() {
		try {
			if (!on_opening_page()) return;
			if (location.hash === "#apps" && (frappe.user_roles || []).indexOf("System Manager") !== -1) return;
			var target = first_mis_page();
			if (target) frappe.set_route(target[0], target[1]);
		} catch (e) {
			// never stop the desk for this
		}
	}

	function start() {
		if (frappe.router && frappe.router.on) frappe.router.on("change", check);
		check();
		setTimeout(check, 800);
	}

	if (window.frappe && frappe.after_ajax && window.$) {
		$(document).on("app_ready", start);
		$(function () {
			setTimeout(start, 300);
		});
	}
})();
