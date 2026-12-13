
import sys
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch, Mock
from types import SimpleNamespace

# ==========================================
# PROJECT IMPORTS
# ==========================================

import tools.weather as weather_module
import tools.gemini as gemini_module
import tools.location as location_module

import database.memory as sqlite_memory
import database.supabase_memory as supabase_memory

import agent
import web.app as flask_module


# ==========================================
# OFFLINE TESTS
# ==========================================

class OfflineTests(unittest.TestCase):

    # --------------------------------------
    # 1. Weather tool registration
    # --------------------------------------

    def test_weather_tool_registration(self):

        self.assertIsNotNone(agent.llm_with_tools)

        self.assertIn(
            "get_weather_tool",
            agent.tool_map
        )

        self.assertIn(
            "get_forecast_tool",
            agent.tool_map
        )

    # --------------------------------------
    # 2. Forecast input validation
    # --------------------------------------

    def test_weather_forecast_validation(self):

        with patch.object(
            weather_module,
            "API_KEY",
            "test-key"
        ):

            with self.assertRaises(ValueError):
                weather_module.get_forecast("Pune", 0)

            with self.assertRaises(ValueError):
                weather_module.get_forecast("Pune", 6)

    # --------------------------------------
    # 3. SQLite memory
    # --------------------------------------

    def test_sqlite_memory(self):

        with tempfile.TemporaryDirectory() as temp_dir:

            test_db = Path(temp_dir) / "test_memory.db"

            with patch.object(
                sqlite_memory,
                "DB_PATH",
                test_db
            ):

                sqlite_memory.create_tables()

                conversation_id = (
                    sqlite_memory.create_conversation()
                )

                sqlite_memory.save_message(
                    conversation_id,
                    "user",
                    "Test weather message"
                )

                sqlite_memory.save_message(
                    conversation_id,
                    "assistant",
                    "Test weather response"
                )

                history = (
                    sqlite_memory.get_conversation_history(
                        conversation_id
                    )
                )

                self.assertEqual(len(history), 2)
                self.assertEqual(history[0][0], "user")
                self.assertEqual(history[1][0], "assistant")

                conversations = (
                    sqlite_memory.get_all_conversations()
                )

                self.assertEqual(len(conversations), 1)

    # --------------------------------------
    # 4. Agent normal response
    # --------------------------------------

    def test_agent_normal_response(self):

        fake_response = SimpleNamespace(
            tool_calls=[],
            content="Agent test successful"
        )

        fake_llm = Mock()
        fake_llm.invoke.return_value = fake_response

        with patch.object(
            agent,
            "get_user_location",
            return_value={"city": "Pune"}
        ), patch.object(
            agent,
            "get_memory_history",
            return_value=[]
        ), patch.object(
            agent,
            "save_memory_message"
        ) as save_mock, patch.object(
            agent,
            "llm_with_tools",
            fake_llm
        ):

            answer = agent.run_weather_agent(
                "Hello",
                999,
                memory_backend="sqlite"
            )

            self.assertEqual(
                answer,
                "Agent test successful"
            )

            self.assertEqual(
                save_mock.call_count,
                2
            )

    # --------------------------------------
    # 5. Agent tool execution
    # --------------------------------------

    def test_agent_tool_execution(self):

        tool_response = SimpleNamespace(
            tool_calls=[
                {
                    "name": "get_weather_tool",
                    "args": {"city": "Pune"},
                    "id": "test-tool-1"
                }
            ],
            content=""
        )

        final_response = SimpleNamespace(
            tool_calls=[],
            content="Weather tool execution successful"
        )

        fake_llm = Mock()

        fake_llm.invoke.side_effect = [
            tool_response,
            final_response
        ]

        fake_tool = Mock()

        fake_tool.invoke.return_value = {
            "city": "Pune",
            "temperature": 27,
            "humidity": 40,
            "description": "clear sky"
        }

        with patch.object(
            agent,
            "get_user_location",
            return_value={"city": "Pune"}
        ), patch.object(
            agent,
            "get_memory_history",
            return_value=[]
        ), patch.object(
            agent,
            "save_memory_message"
        ), patch.object(
            agent,
            "llm_with_tools",
            fake_llm
        ), patch.dict(
            agent.tool_map,
            {"get_weather_tool": fake_tool}
        ):

            answer = agent.run_weather_agent(
                "Weather in Pune",
                999,
                memory_backend="sqlite"
            )

            self.assertEqual(
                answer,
                "Weather tool execution successful"
            )

            fake_tool.invoke.assert_called_once_with(
                {"city": "Pune"}
            )

            self.assertEqual(
                fake_llm.invoke.call_count,
                2
            )

    # --------------------------------------
    # 6. Agent location failure
    # --------------------------------------

    def test_agent_location_failure(self):

        fake_response = SimpleNamespace(
            tool_calls=[],
            content="Please provide your city."
        )

        fake_llm = Mock()
        fake_llm.invoke.return_value = fake_response

        with patch.object(
            agent,
            "get_user_location",
            side_effect=RuntimeError("Location unavailable")
        ), patch.object(
            agent,
            "get_memory_history",
            return_value=[]
        ), patch.object(
            agent,
            "save_memory_message"
        ), patch.object(
            agent,
            "llm_with_tools",
            fake_llm
        ):

            answer = agent.run_weather_agent(
                "Weather near me",
                999,
                memory_backend="sqlite"
            )

            self.assertIsNotNone(answer)

    # --------------------------------------
    # 7. Flask health
    # --------------------------------------

    def test_flask_health(self):

        client = flask_module.app.test_client()

        response = client.get("/api/health")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.json["status"],
            "success"
        )

    # --------------------------------------
    # 8. Flask homepage
    # --------------------------------------

    def test_flask_homepage(self):

        client = flask_module.app.test_client()

        response = client.get("/")

        self.assertEqual(response.status_code, 200)

    # --------------------------------------
    # 9. Flask input validation
    # --------------------------------------

    def test_flask_invalid_inputs(self):

        client = flask_module.app.test_client()

        cases = [
            ({"message": ""}, 400),
            ({"message": 123}, 400),
            (
                {
                    "message": "Hello",
                    "conversation_id": "abc"
                },
                400
            ),
            (
                {
                    "message": "Hello",
                    "conversation_id": True
                },
                400
            ),
            (
                {
                    "message": "Hello",
                    "conversation_id": -1
                },
                400
            )
        ]

        for payload, expected_status in cases:

            response = client.post(
                "/api/chat",
                json=payload
            )

            self.assertEqual(
                response.status_code,
                expected_status
            )

    # --------------------------------------
    # 10. Flask chat
    # --------------------------------------

    def test_flask_chat_mocked(self):

        client = flask_module.app.test_client()

        with patch.object(
            flask_module,
            "create_cloud_conversation",
            return_value=999
        ), patch.object(
            flask_module,
            "run_weather_agent",
            return_value="Mocked weather response"
        ):

            response = client.post(
                "/api/chat",
                json={
                    "message": "Weather in Pune"
                }
            )

            self.assertEqual(
                response.status_code,
                200
            )

            self.assertEqual(
                response.json["conversation_id"],
                999
            )

            self.assertEqual(
                response.json["answer"],
                "Mocked weather response"
            )

    # --------------------------------------
    # 11. Flask conversation list
    # --------------------------------------

    def test_flask_conversation_list_mocked(self):

        client = flask_module.app.test_client()

        with patch.object(
            flask_module,
            "get_all_cloud_conversations",
            return_value=[
                {
                    "id": 1,
                    "created_at": "2026-12-13"
                }
            ]
        ):

            response = client.get(
                "/api/conversations"
            )

            self.assertEqual(
                response.status_code,
                200
            )

            self.assertEqual(
                len(response.json["conversations"]),
                1
            )

    # --------------------------------------
    # 12. Flask conversation history
    # --------------------------------------

    def test_flask_history_mocked(self):

        client = flask_module.app.test_client()

        with patch.object(
            flask_module,
            "get_cloud_conversation_history",
            return_value=[
                {
                    "role": "user",
                    "content": "Hello",
                    "created_at": "2026-12-13"
                }
            ]
        ):

            response = client.get(
                "/api/conversations/1"
            )

            self.assertEqual(
                response.status_code,
                200
            )

            self.assertEqual(
                len(response.json["messages"]),
                1
            )


# ==========================================
# LIVE API TESTS
# ==========================================

class LiveTests(unittest.TestCase):

    # --------------------------------------
    # 13. Current weather API
    # --------------------------------------

    def test_current_weather_api(self):

        result = weather_module.get_weather("Pune")

        self.assertIn("city", result)
        self.assertIn("temperature", result)
        self.assertIn("humidity", result)
        self.assertIn("description", result)

        print("\nLIVE WEATHER:", result)

    # --------------------------------------
    # 14. Forecast API
    # --------------------------------------

    def test_forecast_api(self):

        result = weather_module.get_forecast(
            "Pune",
            1
        )

        self.assertIn("city", result)
        self.assertIn("forecast", result)

        self.assertGreater(
            len(result["forecast"]),
            0
        )

        print(
            "\nLIVE FORECAST ENTRIES:",
            len(result["forecast"])
        )

    # --------------------------------------
    # 15. Location API
    # --------------------------------------

    def test_location_api(self):

        result = location_module.get_user_location()

        self.assertIn("city", result)

        self.assertTrue(result["city"])

        print("\nLIVE LOCATION:", result)

    # --------------------------------------
    # 16. Gemini API
    # --------------------------------------

    def test_gemini_api(self):

        response = gemini_module.llm.invoke(
            "Reply with exactly: Gemini live test successful"
        )

        self.assertTrue(response.content)

        print(
            "\nLIVE GEMINI:",
            response.content
        )

    # --------------------------------------
    # 17. Supabase read-only
    # --------------------------------------

    def test_supabase_read_only(self):

        conversations = (
            supabase_memory.get_all_cloud_conversations()
        )

        self.assertIsInstance(
            conversations,
            list
        )

        print(
            "\nSUPABASE CONVERSATIONS FOUND:",
            len(conversations)
        )

        if conversations:

            conversation_id = conversations[0]["id"]

            history = (
                supabase_memory.get_cloud_conversation_history(
                    conversation_id
                )
            )

            self.assertIsInstance(
                history,
                list
            )

            print(
                "SUPABASE HISTORY ENTRIES:",
                len(history)
            )


# ==========================================
# TEST RUNNER
# ==========================================

if __name__ == "__main__":

    run_live = "--live" in sys.argv

    suite = unittest.TestSuite()

    loader = unittest.TestLoader()

    suite.addTests(
        loader.loadTestsFromTestCase(OfflineTests)
    )

    if run_live:

        suite.addTests(
            loader.loadTestsFromTestCase(LiveTests)
        )

    print("\n====================================")
    print("       WEATHER AI TEST SUITE")
    print("====================================")

    print("Offline tests: ENABLED")

    print(
        "Live API tests:",
        "ENABLED" if run_live else "DISABLED"
    )

    runner = unittest.TextTestRunner(
        verbosity=2
    )

    result = runner.run(suite)

    passed = (
        result.testsRun
        - len(result.failures)
        - len(result.errors)
    )

    print("\n====================================")
    print("             TEST REPORT")
    print("====================================")

    print("Total tests:", result.testsRun)
    print("Passed:", passed)
    print("Failed:", len(result.failures))
    print("Errors:", len(result.errors))

    if result.wasSuccessful():

        print("\nRESULT: ALL SELECTED TESTS PASSED")

    else:

        print("\nRESULT: SOME TESTS FAILED")

    print("====================================")

    sys.exit(
        0 if result.wasSuccessful() else 1
    )
