"""Standalone regression coverage for the observed Groq 429 (no API key)."""
import unittest
from types import SimpleNamespace as NS

from api_budget import (
    BudgetClient, SessionGate, RateLimited, GenerationStopped,
    budget_for, is_error_echo, rate_message,
)


class Provider429(Exception):
    status_code = 429

    def __init__(self, delay=None):
        self.response = NS(headers={} if delay is None else {"Retry-After": str(delay)})


class FakeClock:
    def __init__(self):
        self.now = 0

    def __call__(self):
        return self.now

    def wait(self, seconds):
        self.now += seconds


class FakeProvider:
    def __init__(self, *replies):
        self.replies = list(replies)
        self.requests = []
        self.chat = NS(completions=NS(create=self.create))

    def create(self, **kwargs):
        self.requests.append(kwargs)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply


class RetryTests(unittest.TestCase):
    def make_client(self, *replies, stop=lambda: False, wait=None):
        clock = FakeClock()
        fake = FakeProvider(*replies)
        phases = []
        client = BudgetClient(fake, SessionGate(clock), "test-slot", budget_for(),
                              stop=stop, wait=wait or clock.wait, phase=phases.append)
        return client, fake, clock, phases

    def test_twenty_second_retry_resumes_same_call(self):
        client, fake, clock, phases = self.make_client(Provider429(20), "success")
        inputs = {"model": "openai/gpt-oss-120b", "stream": True,
                  "messages": [{"role": "user", "content": "question"}]}
        self.assertEqual(client.create(**inputs), "success")
        self.assertEqual(len(fake.requests), 2)
        self.assertEqual(fake.requests[0], fake.requests[1])
        self.assertGreaterEqual(clock.now, 20)
        self.assertLess(clock.now, 21)
        self.assertIn("retrying once in 20s", phases[0])

    def test_retry_used_once_across_generation_and_review(self):
        client, fake, clock, _ = self.make_client("draft", Provider429(20), "review", Provider429(5))
        self.assertEqual(client.create(model="test", stream=True), "draft")
        self.assertEqual(client.create(model="test", stream=False), "review")
        with self.assertRaises(RateLimited):
            client.create(model="test", stream=False)
        self.assertEqual(len(fake.requests), 4)

    def test_exact_boundary(self):
        client, fake, clock, _ = self.make_client(Provider429(30), "ok")
        self.assertEqual(client.create(model="test"), "ok")
        self.assertEqual(len(fake.requests), 2)
        self.assertGreaterEqual(clock.now, 30)

    def test_long_or_unknown_limit_does_not_retry(self):
        for delay in (31, 90, 86400, None):
            with self.subTest(delay=delay):
                client, fake, clock, _ = self.make_client(Provider429(delay))
                with self.assertRaises(RateLimited):
                    client.create(model="test")
                with self.assertRaises(RateLimited):
                    client.create(model="test")
                self.assertEqual(len(fake.requests), 1)
                self.assertEqual(clock.now, 0)

    def test_stop_during_wait(self):
        stopped = [False]
        def cancel(_):
            stopped[0] = True
        client, fake, _, _ = self.make_client(Provider429(20), stop=lambda: stopped[0], wait=cancel)
        with self.assertRaises(GenerationStopped):
            client.create(model="test")
        self.assertEqual(len(fake.requests), 1)

    def test_no_retry_after_stream_begins(self):
        def stream():
            yield "first"
            raise Provider429(20)
        client, fake, _, _ = self.make_client(stream())
        result = client.create(model="test", stream=True)
        self.assertEqual(next(result), "first")
        with self.assertRaises(Provider429):
            next(result)
        self.assertEqual(len(fake.requests), 1)

    def test_pasted_real_error_is_not_a_legal_question(self):
        self.assertTrue(is_error_echo(rate_message(Provider429(20))))
        self.assertTrue(is_error_echo(rate_message(Provider429(90))))
        self.assertTrue(is_error_echo(rate_message(Provider429())))
        self.assertTrue(is_error_echo(rate_message(RateLimited(15, False))))
        self.assertFalse(is_error_echo("What does a Groq API rate limit mean?"))


if __name__ == "__main__":
    unittest.main()
