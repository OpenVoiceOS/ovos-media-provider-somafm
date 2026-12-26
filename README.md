# ovos-media-provider-somafm

<!-- agent-hint
covers: what the plugin does, install, configuration, one Python example
source: ovos_media_provider_somafm/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) media provider plugin searches the radio channels of [SomaFM](https://somafm.com).
The OCP pipeline loads the plugin and calls its `search()` method for a play request.
The plugin replaces the skill [`ovos-skill-somafm`](https://github.com/OpenVoiceOS/ovos-skill-somafm).

## Install

Run this command in the Python environment that runs OpenVoiceOS:

```bash
uv pip install --prerelease=allow "ovos-ocp-pipeline-plugin>=1.6.0a1" ovos-media-provider-somafm
```

The `--prerelease=allow` flag is necessary because this plugin has only prereleases.
The stable releases of the OCP pipeline, up to 1.1.18, do not load media providers.
The install line sets 1.6.0a1 as the minimum version of the pipeline.
From that version, a radio request without a channel name, such as "play the radio", can play a channel of this plugin.

Then restart OpenVoiceOS.
The plugin downloads the channel list from `api.somafm.com` for each radio, music or news search.
It also downloads the list for each search without a media type.
The device needs an internet connection.

## Configuration

The plugin needs no configuration.
To change a value, put it in `mycroft.conf`:

```json
{
  "media_providers": {
    "somafm": {
      "max_results": 5
    }
  }
}
```

| Key | Default | Read by | Effect |
|---|---|---|---|
| `max_results` | `10` | plugin | The maximum number of channels that one search returns. Set 1 or more. |
| `enabled` | not set | plugin loader | The value `false` stops the load of this plugin. |

The OCP pipeline also accepts a `media_providers` block under `intents.ovos-ocp-pipeline-plugin`.
When that block exists, the pipeline does not read the top-level block.

## Use from Python

```python
from mediavocab import MediaType, Signals
from ovos_media_provider_somafm import SomaFMMediaProvider

provider = SomaFMMediaProvider({"max_results": 3})
query = Signals(title="groove salad on soma fm", medium=MediaType.RADIO)

for release in provider.search(query):
    print(release.work.title, release.codec, release.bitrate, release.uri)
```

The output depends on the channel list that SomaFM serves.

## Documentation

| Page | What you get there |
|---|---|
| [What a search returns](docs/search.md) | The requests that the plugin answers, the channels that it returns and their scores |
| [Use from Python](docs/python.md) | The class, the arguments of `search()` and the fields of a result |
| [OVOS technical manual: Music and Radio](https://openvoiceos.github.io/beta-technical-manual/skill-examples-media/) | Media providers for radio, news and local files |

## Credits

SomaFM makes the channels and the streams.
The plugin reads them with the [`radiosoma`](https://github.com/TigreGotico/radiosoma) client and returns [`mediavocab`](https://github.com/TigreGotico/mediavocab) objects.
The `MediaProvider` base class comes from [`ovos-plugin-manager`](https://github.com/OpenVoiceOS/ovos-plugin-manager).

## License

Apache-2.0. See [LICENSE](LICENSE).
