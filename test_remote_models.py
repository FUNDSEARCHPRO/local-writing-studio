import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

os.environ.setdefault("LOCALAPPDATA", tempfile.gettempdir())
sys.path.insert(0, str(Path(__file__).resolve().parent))

import localai


class RemoteModelTests(unittest.TestCase):
    def test_invalid_stream_json_clears_live_status(self):
        client = localai.Local("synthetic")
        updates = []
        client.on_live = updates.append
        stream = iter([
            b'{"message":{"content":"Blue "}}',
            b'{"message":{"content":"kite"}}',
            b'{"message":',
        ])

        with mock.patch.object(localai.time, "monotonic", side_effect=[10, 11]):
            with self.assertRaisesRegex(RuntimeError, "Invalid response from local model"):
                client.stream_reply(stream)

        self.assertEqual(updates, [(2, 2.0), None])

    def test_installed_filters_embedding_models_and_cloud_tags(self):
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch.dict(os.environ, {"OLLAMA_MODELS": tmp}),
            mock.patch.object(localai, "MODELS", ["fallback-model:latest"]),
        ):
            library = Path(tmp) / "manifests" / "registry.ollama.ai" / "library"
            for model, tag in (
                ("fixture-text", "latest"),
                ("fixture-embed", "latest"),
                ("fixture-text", "cloud"),
                ("fixture-text", "preview-CLOUD"),
            ):
                manifest = library / model / tag
                manifest.parent.mkdir(parents=True, exist_ok=True)
                manifest.write_text("{}", encoding="utf-8")

            self.assertEqual(localai.installed(), ["fixture-text:latest"])

    def test_start_rejects_remote_models_without_followup_requests(self):
        for remote_field in ("remote_host", "remote_model"):
            with self.subTest(remote_field=remote_field):
                process = mock.Mock()
                process.poll.return_value = None
                tags = [{"name": "cloud-model", remote_field: "remote"}]
                with (
                    mock.patch.object(localai.subprocess, "CREATE_NO_WINDOW", 0, create=True),
                    mock.patch.object(localai.subprocess, "Popen", return_value=process) as popen,
                    mock.patch.object(localai.Local, "call", return_value={"models": tags}) as call,
                ):
                    with self.assertRaisesRegex(ValueError, "unavailable locally"):
                        localai.Local("cloud-model").start()

                    popen.assert_called_once()
                    self.assertEqual([call_arg.args[0] for call_arg in call.call_args_list], ["tags"])

    def test_switch_to_current_model_skips_api_calls(self):
        model = "local-model"
        process = mock.Mock()
        process.poll.return_value = None
        with (
            mock.patch.object(localai, "MODELS", [model]),
            mock.patch.object(localai.Local, "call") as call,
        ):
            local = localai.Local(model)
            local.p = process

            local.switch(model)

            call.assert_not_called()
            self.assertEqual(local.model, model)

    def test_switch_rejects_remote_models_before_show_or_unload(self):
        process = mock.Mock()
        process.poll.return_value = None
        with (
            mock.patch.object(localai, "MODELS", ["local-model", "cloud-model"]),
            mock.patch.object(
                localai.Local,
                "call",
                return_value={"models": [{"name": "cloud-model", "remote_model": "remote"}]},
            ) as call,
        ):
            local = localai.Local("local-model")
            local.p = process
            with self.assertRaisesRegex(ValueError, "Missing local model"):
                local.switch("cloud-model")

            self.assertEqual([call_arg.args[0] for call_arg in call.call_args_list], ["tags"])


if __name__ == "__main__":
    unittest.main()