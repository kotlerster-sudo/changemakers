app_name = "changemakers"
app_title = "Azim Premji Foundation"  # was "Frappe Changemakers" (sidebar/header rename, 2026-06-25; revert: restore this string)
app_publisher = "Arunodhaya"
app_description = "Empowering the people that do good."
app_email = "co5cwrparunodhaya@gmail.com"
app_license = "AGPL"
app_version = "0.0.1"  # Hardcoded for Frappe Cloud compatibility
required_frappe_version = ">=15.0.0 <16.0.0"

# Azim Premji Foundation branding — replaces the default Frappe diamond in the
# v16 desk sidebar app header / app switcher with the Foundation logo.
app_logo_url = "/files/foundation-logo.png"

# Runs after every bench migrate — ensures WRP report roles survive module sync resets
# Frappe 16 corrections applied from this app (see changemakers/v16_fixes.py). Remove both lines to switch them off.
before_request = ["changemakers.v16_fixes.before_request"]
before_job = ["changemakers.v16_fixes.before_job"]

scheduler_events = {
    "daily": [
        "changemakers.scheduled_tasks.enrol_new_oap_eligibles",
    ],
}

after_migrate = [
    "changemakers.patches.set_wrp_report_roles_v2.execute",
    "changemakers.patches.seed_cmchis_entitlement.execute",
    "changemakers.patches.seed_oap_entitlement.execute",
    "changemakers.patches.add_oap_ineligible_statuses.execute",
    "changemakers.patches.add_closed_final_status.execute",
    "changemakers.patches.seed_entitlement_role_config.execute",
    "changemakers.patches.setup_entitlement_dashboards.execute",
]

fixtures = [
    "Custom HTML Block",
    "Case Type",
    "State",
    "Payment Type",
    {"dt": "Client Script", "filters": {"name": "Action: Create User Profile"}},
    {
        "dt": "Role",
        "filters": {
            "role_name": (
                "in",
                [
                    "Social Worker",
                    "Shelter Team Member",
                    "Healthcare Team Member",
                    "Food Team Member",
                    "SMT(NGO)-Field Co-ordinator",
                    "Medical Co-ordinator",
                    "Program Manager",
                    "Partner SMT",
                    "Data MIS/Documentation (Admin)",
                ],
            )
        },
    },
    {
        "dt": "Report",
        "filters": {
            "name": (
                "in",
                [
                    "CO CMCHIS Performance",
                    "CMCHIS Pipeline Dashboard",
                    "CO Daily Coverage",
                    "CMCHIS Delay Analysis",
                    "WRP Status Transitions",
                ],
            )
        },
    },
]

# Includes in <head>
# ------------------
app_include_js = [
    "/assets/changemakers/js/changemakers.js?v=6",
    # DPDP export control (3-Sep-2026): notice + one-line reason before any export; remove this line to revert
    "/assets/changemakers/js/dpdp_export.js?v=1",
    # Cockpit arriving banner + sidebar countdown (28-Sep-2026, stops itself 12 h after Wed 30-Sep 09:30); remove this line to revert
    "/assets/changemakers/js/cockpit_arriving.js?v=3",
    # Frappe 16: from the opening page (/desk, only a "Framework" icon) send users to their first MIS page (13-Dec-2026); remove this line to revert
    "/assets/changemakers/js/v16_stay_in_mis.js?v=4",
    # Frappe 16: drop the empty value that version 15 left in saved list filters (14-Dec-2026); remove this line to revert
    "/assets/changemakers/js/v16_saved_filters.js?v=2",
]

# APF Operational Programs sidebar theme — desk sidebar restyle (2026-06-25).
# Reversible: delete this line and redeploy to fully revert the look.
app_include_css = "/assets/changemakers/css/apf_sidebar.css?v=7"

# Generic Entitlement API — whitelisted for Flutter
override_whitelisted_methods = {
    # DPDP export control (3-Sep-2026): every export must carry a reason; System Managers exempt
    "frappe.desk.reportview.export_query":                    "changemakers.dpdp_export.reportview_export_query",
    "frappe.desk.query_report.export_query":                  "changemakers.dpdp_export.query_report_export_query",
    "frappe.core.doctype.data_export.exporter.export_data":   "changemakers.dpdp_export.data_export_export_data",
    "changemakers.entitlement_api.get_co_schemes":            "changemakers.entitlement_api.get_co_schemes",
    "changemakers.entitlement_api.get_entitlement_config":   "changemakers.entitlement_api.get_entitlement_config",
    "changemakers.entitlement_api.get_daily_workplan_v2":    "changemakers.entitlement_api.get_daily_workplan_v2",
    "changemakers.entitlement_api.save_beneficiary_status":  "changemakers.entitlement_api.save_beneficiary_status",
    "changemakers.entitlement_api.get_co_performance_v2":      "changemakers.entitlement_api.get_co_performance_v2",
    "changemakers.entitlement_api.get_beneficiary_detail":    "changemakers.entitlement_api.get_beneficiary_detail",
    "changemakers.entitlement_api.get_entitlement_history":   "changemakers.entitlement_api.get_entitlement_history",
    "changemakers.entitlement_api.update_beneficiary_profile":   "changemakers.entitlement_api.update_beneficiary_profile",
    "changemakers.entitlement_api.get_beneficiary_attachments":  "changemakers.entitlement_api.get_beneficiary_attachments",
    "changemakers.entitlement_api.delete_beneficiary_attachment": "changemakers.entitlement_api.delete_beneficiary_attachment",
    "changemakers.dashboard_api.get_dashboard_overview":      "changemakers.dashboard_api.get_dashboard_overview",
    "changemakers.dashboard_api.get_drilldown":              "changemakers.dashboard_api.get_drilldown",
    "changemakers.generic_dashboard_api.resolve_user_access":        "changemakers.generic_dashboard_api.resolve_user_access",
    "changemakers.generic_dashboard_api.get_dashboard_schemes":      "changemakers.generic_dashboard_api.get_dashboard_schemes",
    "changemakers.generic_dashboard_api.get_programme_overview":     "changemakers.generic_dashboard_api.get_programme_overview",
    "changemakers.generic_dashboard_api.get_co_performance_table":   "changemakers.generic_dashboard_api.get_co_performance_table",
    "changemakers.generic_dashboard_api.get_sankey_data":            "changemakers.generic_dashboard_api.get_sankey_data",
    "changemakers.generic_dashboard_api.get_ac_review_queue":        "changemakers.generic_dashboard_api.get_ac_review_queue",
    "changemakers.generic_dashboard_api.update_ac_review":           "changemakers.generic_dashboard_api.update_ac_review",
    "changemakers.generic_dashboard_api.get_update_rate_by_co":      "changemakers.generic_dashboard_api.get_update_rate_by_co",
    "changemakers.generic_dashboard_api.get_bucket_drilldown":        "changemakers.generic_dashboard_api.get_bucket_drilldown",
    "changemakers.pm_dashboard_api.get_overview":            "changemakers.pm_dashboard_api.get_overview",
    "changemakers.pm_dashboard_api.get_entitlements_view":   "changemakers.pm_dashboard_api.get_entitlements_view",
    "changemakers.pm_dashboard_api.get_elderly_view":        "changemakers.pm_dashboard_api.get_elderly_view",
    "changemakers.pm_dashboard_api.get_performance_view":    "changemakers.pm_dashboard_api.get_performance_view",
    "changemakers.pm_dashboard_api.get_blockers_view":       "changemakers.pm_dashboard_api.get_blockers_view",
    "changemakers.pm_dashboard_api.get_drilldown_unified":   "changemakers.pm_dashboard_api.get_drilldown_unified",
    "changemakers.pm_dashboard_api.save_blocker_note":       "changemakers.pm_dashboard_api.save_blocker_note",
    "changemakers.pm_dashboard_api.get_filter_meta":         "changemakers.pm_dashboard_api.get_filter_meta",
}

website_route_rules = [
    {"from_route": "/c/<path:app_path>", "to_route": "c"},
]

# Installation
# ------------
after_install = "changemakers.install.after_install"

# Document Events
# ---------------
doc_events = {
    "User": {
        "after_insert": "changemakers.frappe_changemakers.doctype.changemakers_user_profile.changemakers_user_profile.create_user_profile",
        "on_trash": [
            "changemakers.frappe_changemakers.doctype.changemakers_user_profile.changemakers_user_profile.delete_user_profile",
        ],
    },
    "Individual Profile-WRP": {
        "before_save": "changemakers.wrp_status_logger.log_individual_status_change",
    },
    "Household Profile-WRP": {
        "before_save": "changemakers.wrp_status_logger.log_hh_status_change",
    },
}