# Grok Release Notes

Draft Markdown release notes from Git commit subjects using Python 3 and the Grok API.

## Usage

Set `XAI_API_KEY` in your shell. Run this command from the tool's checkout with the path to your project. [Grok API Console](https://console.x.ai/)

```sh
git -C /path/to/project log -10 --format=%s | python3 release_notes.py
```

Grok receives the commit subjects you pipe in. The draft prints to standard output for review. Use `--model` to choose a different Grok model.

If Python reports a certificate error on macOS, replace the right side of the pipe with `SSL_CERT_FILE=/etc/ssl/cert.pem python3 release_notes.py`.

[MIT License](LICENSE)
