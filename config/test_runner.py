from unittest.mock import patch

from django.test.runner import DiscoverRunner


def _blocked_external_http(*args, **kwargs):
    raise AssertionError(
        "An unmocked external HTTP request was blocked by the deterministic test runner."
    )


class NoExternalNetworkDiscoverRunner(DiscoverRunner):
    """Run Django tests without permitting accidental outbound HTTP requests."""

    def setup_test_environment(self, **kwargs):
        super().setup_test_environment(**kwargs)
        self._network_patchers = [
            patch("httpx.Client.send", side_effect=_blocked_external_http),
            patch("httpx.AsyncClient.send", side_effect=_blocked_external_http),
        ]
        for patcher in self._network_patchers:
            patcher.start()

    def teardown_test_environment(self, **kwargs):
        for patcher in reversed(getattr(self, "_network_patchers", [])):
            patcher.stop()
        super().teardown_test_environment(**kwargs)
