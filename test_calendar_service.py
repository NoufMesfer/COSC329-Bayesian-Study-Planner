import unittest
from datetime import datetime
from unittest.mock import patch, MagicMock
from zoneinfo import ZoneInfo

from calendar_service import (
    schedule_study_session,
    create_calendar_event
)


class TestCalendarService(unittest.TestCase):

    def setUp(self):
        self.start_time = datetime(
            2026, 12, 1, 14, 0,
            tzinfo=ZoneInfo("America/Vancouver")
        )

    @patch("calendar_service.create_calendar_event")
    def test_intense_study_duration(self, mock_create):
        schedule_study_session(
            "Intense Study", self.start_time
        )

        self.assertEqual(
            mock_create.call_args.kwargs["duration_minutes"],
            180
        )

    @patch("calendar_service.create_calendar_event")
    def test_light_review_duration(self, mock_create):
        schedule_study_session(
            "Light Review", self.start_time
        )

        self.assertEqual(
            mock_create.call_args.kwargs["duration_minutes"],
            60
        )

    @patch("calendar_service.create_calendar_event")
    def test_rest_duration(self, mock_create):
        schedule_study_session(
            "Rest", self.start_time
        )

        self.assertEqual(
            mock_create.call_args.kwargs["duration_minutes"],
            30
        )

    @patch("calendar_service.create_calendar_event")
    def test_study_event_title(self, mock_create):
        schedule_study_session(
            "Light Review",
            self.start_time,
            concept="SQL Queries"
        )

        self.assertEqual(
            mock_create.call_args.kwargs["summary"],
            "Light Review - SQL Queries"
        )

    @patch("calendar_service.create_calendar_event")
    def test_rest_event_title(self, mock_create):
        schedule_study_session(
            "Rest", self.start_time
        )

        self.assertEqual(
            mock_create.call_args.kwargs["summary"],
            "Study Break"
        )

    def test_invalid_action(self):
        with self.assertRaises(ValueError):
            schedule_study_session(
                "Unknown Action", self.start_time
            )

    @patch("calendar_service.authenticate_google")
    def test_create_event(self, mock_authenticate):
        mock_service = MagicMock()
        mock_authenticate.return_value = mock_service

        mock_service.events.return_value.insert.return_value.execute.return_value = {
            "summary": "Light Review - SQL Queries",
            "htmlLink": "https://calendar.google.com/test"
        }

        result = create_calendar_event(
        summary="Light Review - SQL Queries",
        start_time=self.start_time,
        duration_minutes=60,
        timezone="America/Vancouver"
        )

        self.assertEqual(
            result["summary"],
            "Light Review - SQL Queries"
        )

        event_body = mock_service.events.return_value.insert.call_args.kwargs["body"]

        self.assertEqual(
            event_body["start"]["dateTime"],
            self.start_time.isoformat()
        )

        self.assertEqual(
            event_body["end"]["dateTime"],
            "2026-12-01T15:00:00-07:00"
        )

        mock_service.events.return_value.insert.assert_called_once()

    def test_invalid_duration(self):
        with self.assertRaises(ValueError):
            create_calendar_event(
                "Test Event",
                self.start_time,
                -10
            )


if __name__ == "__main__":
    unittest.main()
