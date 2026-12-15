"""Owner alerts must be correctly targeted and safe to retry without duplicate mail."""
import unittest
from unittest.mock import patch

from inko import humanize
from inko.envelope import InkoError


class OwnerNotificationsTest(unittest.TestCase):
    def setUp(self):
        access = patch("edsl.coop.Coop.get_humanize_email_access", return_value=True)
        self.access = access.start()
        self.addCleanup(access.stop)
        handler = patch("edsl.coop.HumanSurveyNotificationHandler")
        self.handler_class = handler.start()
        self.addCleanup(handler.stop)
        self.handler = self.handler_class.return_value
        self.callback = {"callback_uuid": "alert", "name": humanize.OWNER_ALERT_NAME,
                         "callback_type": humanize.OWNER_ALERT_EVENT, "is_active": True}

    def test_creates_owner_alert_for_every_submission_with_handoff_message(self):
        self.handler.list_callbacks.return_value = {"callbacks": [], "total_pages": 1}
        self.handler.create_callback.return_value = self.callback
        self.assertEqual(humanize.enable_owner_notifications("survey"),
                         {"status": "enabled", "callback_uuid": "alert"})
        kwargs = self.handler.create_callback.call_args.kwargs
        self.assertEqual(kwargs["callback_type"], "human_survey.response_submitted")
        self.assertNotIn("max_fires", kwargs)
        route, = kwargs["routes"]
        self.assertEqual((route.channel, route.subtype), ("email", "owner"))
        self.assertIn("I've uploaded my pages. Please process them.", route.delivery_template.html)

    def test_resume_finds_later_page_and_does_not_duplicate_alert(self):
        self.handler.list_callbacks.side_effect = [
            {"callbacks": [], "total_pages": 2},
            {"callbacks": [self.callback], "total_pages": 2}]
        humanize.enable_owner_notifications("survey")
        self.assertEqual(self.handler.list_callbacks.call_count, 2)
        self.handler.create_callback.assert_not_called()
        self.handler.activate_callback.assert_not_called()

    def test_reactivates_existing_callback_and_requires_confirmation(self):
        self.handler.list_callbacks.return_value = {
            "callbacks": [dict(self.callback, is_active=False)], "total_pages": 1}
        self.handler.activate_callback.return_value = {"is_active": True}
        humanize.enable_owner_notifications("survey")
        self.handler.activate_callback.assert_called_once_with("alert")
        self.handler.create_callback.assert_not_called()
        self.handler.activate_callback.return_value = {"is_active": False}
        with self.assertRaises(InkoError):
            humanize.enable_owner_notifications("survey")

    def test_unapproved_account_does_not_create_callback(self):
        self.access.return_value = False
        with self.assertRaises(InkoError) as caught:
            humanize.enable_owner_notifications("survey")
        self.assertEqual(caught.exception.code, "EMAIL_NOT_APPROVED")
        self.handler_class.assert_not_called()
