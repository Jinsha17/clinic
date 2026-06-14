app_name = "clinic_scheduler"
app_title = "Clinic Schedular"
app_publisher = "Jinsha"
app_description = "bench new-app Clinic Appointment Scheduling system"
app_email = "jinsha@example.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "clinic_scheduler",
# 		"logo": "/assets/clinic_scheduler/logo.png",
# 		"title": "Clinic Schedular",
# 		"route": "/clinic_scheduler",
# 		"has_permission": "clinic_scheduler.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/clinic_scheduler/css/clinic_scheduler.css"
# app_include_js = "/assets/clinic_scheduler/js/clinic_scheduler.js"

# include js, css files in header of web template
# web_include_css = "/assets/clinic_scheduler/css/clinic_scheduler.css"
# web_include_js = "/assets/clinic_scheduler/js/clinic_scheduler.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "clinic_scheduler/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "clinic_scheduler/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "clinic_scheduler.utils.jinja_methods",
# 	"filters": "clinic_scheduler.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "clinic_scheduler.install.before_install"
# after_install = "clinic_scheduler.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "clinic_scheduler.uninstall.before_uninstall"
# after_uninstall = "clinic_scheduler.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "clinic_scheduler.utils.before_app_install"
# after_app_install = "clinic_scheduler.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "clinic_scheduler.utils.before_app_uninstall"
# after_app_uninstall = "clinic_scheduler.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "clinic_scheduler.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"clinic_scheduler.tasks.all"
# 	],
# 	"daily": [
# 		"clinic_scheduler.tasks.daily"
# 	],
# 	"hourly": [
# 		"clinic_scheduler.tasks.hourly"
# 	],
# 	"weekly": [
# 		"clinic_scheduler.tasks.weekly"
# 	],
# 	"monthly": [
# 		"clinic_scheduler.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "clinic_scheduler.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "clinic_scheduler.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "clinic_scheduler.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["clinic_scheduler.utils.before_request"]
# after_request = ["clinic_scheduler.utils.after_request"]

# Job Events
# ----------
# before_job = ["clinic_scheduler.utils.before_job"]
# after_job = ["clinic_scheduler.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"clinic_scheduler.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

